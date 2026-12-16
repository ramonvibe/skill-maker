#!/usr/bin/env python3
"""Testa quais skills o Claude Code aciona, usando a lista real da pessoa.

Sem --run, só valida os casos e mostra o plano, sem usar nenhum modelo.

Exemplos:
  python3 run_triggers.py ./minha-skill casos.json --split train --output r.json
  python3 run_triggers.py ./minha-skill casos.json --split train --output r.json --run
  python3 run_triggers.py ./minha-skill casos.json --also ./outra-skill --output r.json

Formato dos casos: uma lista de {"id", "family", "split", "query", "expected"}.
"expected" traz os nomes exatos de todas as skills esperadas; [] significa nenhuma.

Cada execução usa uma pasta temporária e só as ferramentas Skill, Read, Glob e Grep.
MCP, hooks e comandos automáticos de skills ficam desativados, menos os que forem
impostos por uma política da organização. Isto não é um sandbox. Antes de testar
uma skill de terceiros, leia todos os arquivos dela.

Códigos de saída: 0 = plano válido ou teste concluído; 1 = houve erros ou execuções
incompletas; 2 = erro de uso. Acionar a skill errada é um resultado, não um erro.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from skill_files import SkillError, read_text, scan, tree_hash  # noqa: E402

TOOLS = "Skill,Read,Glob,Grep"
SETTINGS = json.dumps({"disableAllHooks": True, "disableSkillShellExecution": True})
SPLITS = ("train", "validation", "test")
MAX_CONSECUTIVE_ERRORS = 3  # evita gastar mais se o ambiente estiver com problema
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def header_field(path: Path, field: str) -> str:
    text = read_text(path) or ""
    match = re.match(r"---\r?\n(.*?)\r?\n---(?:\r?\n|$)", text, re.S)
    if not match:
        return ""
    value = re.search(rf"^{re.escape(field)}:[ \t]*([^\r\n#]+)", match[1], re.M)
    return value[1].strip().strip("\"'") if value else ""


def load_skill(root: Path) -> tuple[str, dict[str, Path]]:
    files, special, _ = scan(root)
    if special:
        raise SkillError(f"a skill tem links simbólicos ou arquivos especiais: {', '.join(special)}")
    if "SKILL.md" not in files:
        raise SkillError(f"SKILL.md não encontrado em {root}")
    name = header_field(files["SKILL.md"], "name")
    if not NAME.fullmatch(name) or name != root.resolve().name:
        raise SkillError(f"o name do SKILL.md precisa ser válido e igual ao nome da pasta: {root}")
    return name, files


def find_conflicts(names: set[str]) -> list[str]:
    """Procura skills que teriam prioridade sobre as cópias testadas."""
    config = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    found = []
    for folder in (config / "skills", Path("/etc/claude-code/.claude/skills"),
                   Path("/Library/Application Support/ClaudeCode/.claude/skills")):
        if not folder.is_dir():
            continue
        for child in folder.iterdir():
            skill = child / "SKILL.md"
            if child.name != "synced" and skill.is_file() and (
                    child.name in names or header_field(skill, "name") in names):
                found.append(str(child))
    return sorted(found)


def load_cases(path: Path, split: str) -> list[dict]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as error:
        raise SkillError(f"JSON inválido em {path}: {error}") from error
    if not isinstance(data, list) or not data:
        raise SkillError("o arquivo de casos precisa ter uma lista com pelo menos um caso")
    ids: set[str] = set()
    families: dict[str, str] = {}
    for number, case in enumerate(data, 1):
        if not isinstance(case, dict):
            raise SkillError(f"caso {number}: use um objeto JSON")
        for key in ("id", "family", "split", "query"):
            if not isinstance(case.get(key), str) or not case[key].strip():
                raise SkillError(f"caso {number}: {key} precisa ser um texto preenchido")
        expected = case.get("expected")
        if not isinstance(expected, list) or not all(isinstance(x, str) and x for x in expected):
            raise SkillError(f"caso {case['id']}: expected precisa ser uma lista de nomes, ou []")
        if case["split"] not in SPLITS:
            raise SkillError(f"caso {case['id']}: split deve ser {', '.join(SPLITS)}")
        if case["query"].lstrip().startswith("/"):
            raise SkillError(f"caso {case['id']}: não comece com /, porque isso chama uma skill diretamente")
        if case["id"] in ids:
            raise SkillError(f"id repetido: {case['id']}")
        ids.add(case["id"])
        if families.setdefault(case["family"], case["split"]) != case["split"]:
            raise SkillError(f"a família {case['family']} aparece em mais de um split")
    chosen = [case for case in data if case["split"] == split]
    if not chosen:
        raise SkillError(f"nenhum caso no split {split}")
    return chosen


def copy_skill(files: dict[str, Path], target: Path) -> None:
    for rel, source in files.items():
        if rel.split("/", 1)[0] == "evals":  # nunca mostrar as respostas ao agente
            continue
        destination = target / rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)


def build_command(args: argparse.Namespace) -> list[str]:
    command = [args.claude, "-p", "--output-format", "stream-json", "--verbose",
               "--tools", TOOLS, "--allowedTools", "Skill", "--strict-mcp-config",
               "--no-session-persistence", "--permission-mode", "dontAsk",
               "--settings", SETTINGS, "--max-budget-usd", str(args.max_budget_usd)]
    if args.model:
        command += ["--model", args.model]
    if args.effort:
        command += ["--effort", args.effort]
    return command


def parse_stream(output: str) -> dict:
    """Extrai a sequência completa de skills, e não só a primeira ferramenta."""
    result: dict = {"listed": None, "model": None, "claude_version": None, "skills": [], "tools": [],
                    "result": None, "invalid_lines": 0}
    seen: set[str] = set()
    for line in output.splitlines():
        if not line.strip():
            continue
        try:
            event = json.loads(line)
        except ValueError:
            result["invalid_lines"] += 1
            continue
        if not isinstance(event, dict):
            result["invalid_lines"] += 1
            continue
        if event.get("type") == "system" and event.get("subtype") == "init":
            names: list[str] = []
            for key in ("skills", "slash_commands"):
                for item in event.get(key) or []:
                    name = item.get("name") if isinstance(item, dict) else item
                    if isinstance(name, str):
                        names.append(name.lstrip("/"))
            result.update(listed=sorted(set(names)), model=event.get("model"),
                          claude_version=event.get("claude_code_version"))
        elif event.get("type") == "assistant" and not event.get("parent_tool_use_id"):
            content = (event.get("message") or {}).get("content")
            for block in content if isinstance(content, list) else []:
                if not isinstance(block, dict) or block.get("type") != "tool_use":
                    continue
                call_id = block.get("id")
                if call_id and call_id in seen:  # mensagens parciais podem repetir a chamada
                    continue
                if call_id:
                    seen.add(call_id)
                result["tools"].append(block.get("name"))
                if block.get("name") == "Skill":
                    data = block.get("input") if isinstance(block.get("input"), dict) else {}
                    name = data.get("skill") or data.get("command") or ""
                    result["skills"].append(str(name).strip().lstrip("/").split(" ")[0])
        elif event.get("type") == "result":
            result["result"] = event
    return result


def classify(case: dict, candidate: str, parsed: dict, returncode: int | None,
             timed_out: bool, stderr: str) -> dict:
    """Separa resultado de erro técnico. Um erro nunca conta como acerto."""
    final = parsed["result"] or {}
    listed = set(parsed["listed"] or [])
    missing = sorted(({candidate} | set(case["expected"])) - listed)
    error = None
    if timed_out:
        error = "tempo esgotado"
    elif final.get("is_error") or final.get("subtype") not in (None, "success"):
        error = f"o Claude Code terminou com erro: {final.get('subtype') or final.get('result')}"
    elif returncode:
        error = f"o Claude Code saiu com o código {returncode}: {stderr.strip()[-300:]}"
    elif parsed["listed"] is None or not final:
        error = "a saída está incompleta; confira se a versão do Claude Code mudou o formato"
    elif missing:
        error = f"skills ausentes da lista: {', '.join(missing)}"
    called = list(dict.fromkeys(parsed["skills"]))
    row = {"case": case["id"], "family": case["family"], "expected": case["expected"],
           "skills": parsed["skills"], "tools": parsed["tools"], "status": "error" if error else "ok",
           "error": error, "candidate_ok": None, "exact": None, "model": parsed["model"],
           "claude_version": parsed["claude_version"], "cost_usd": final.get("total_cost_usd"),
           "turns": final.get("num_turns"), "invalid_lines": parsed["invalid_lines"]}
    if not error:
        row["candidate_ok"] = (candidate in called) == (candidate in case["expected"])
        row["exact"] = set(called) == set(case["expected"])
    return row


def run_case(args: argparse.Namespace, case: dict, candidate: str, skills: dict[str, dict[str, Path]]) -> dict:
    env = {key: value for key, value in os.environ.items() if key != "CLAUDECODE"}
    started = time.monotonic()
    timed_out = False
    with tempfile.TemporaryDirectory(prefix="skill-trigger-") as temp:
        for name, files in skills.items():
            copy_skill(files, Path(temp) / ".claude" / "skills" / name)
        process = subprocess.Popen(build_command(args), cwd=temp, env=env, stdin=subprocess.PIPE,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                   encoding="utf-8", errors="replace", start_new_session=True)
        try:
            out, err = process.communicate(case["query"], timeout=args.timeout)
        except subprocess.TimeoutExpired:
            timed_out = True
            kill_group(process)
            out, err = process.communicate()
        except BaseException:  # inclui Ctrl+C: não deixa o processo rodando
            kill_group(process)
            process.wait()
            raise
    row = classify(case, candidate, parse_stream(out), process.returncode, timed_out, err)
    row["seconds"] = round(time.monotonic() - started, 2)
    return row


def kill_group(process: subprocess.Popen) -> None:
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def summarize(rows: list[dict], candidate: str) -> dict:
    ok = [row for row in rows if row["status"] == "ok"]
    should = [row for row in ok if candidate in row["expected"]]
    should_not = [row for row in ok if candidate not in row["expected"]]
    cases: dict[str, dict] = {}
    for row in rows:
        item = cases.setdefault(row["case"], {"ok": 0, "errors": 0, "candidate_ok": 0, "exact": 0, "skills": []})
        item["skills"].append(row["skills"])
        if row["status"] == "ok":
            item["ok"] += 1
            item["candidate_ok"] += row["candidate_ok"]
            item["exact"] += row["exact"]
        else:
            item["errors"] += 1
    return {"errors": len(rows) - len(ok),
            "triggered_when_expected": [sum(r["candidate_ok"] for r in should), len(should)],
            "not_triggered_when_not_expected": [sum(r["candidate_ok"] for r in should_not), len(should_not)],
            "exact_skill_set": [sum(r["exact"] for r in ok), len(ok)],
            "cost_usd_reported": round(sum(r["cost_usd"] or 0 for r in rows), 4),
            "runs_without_cost": sum(r["cost_usd"] is None for r in rows), "by_case": cases}


def save(path: Path, data: dict) -> None:
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temp, path)


def positive(kind):
    def convert(value: str):
        number = kind(value)
        if not 0 < number < float("inf"):
            raise argparse.ArgumentTypeError("use um número maior que zero")
        return number
    return convert


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("skill", type=Path, help="pasta da skill testada")
    parser.add_argument("cases", type=Path, help="arquivo JSON com os casos")
    parser.add_argument("--also", type=Path, action="append", default=[],
                        help="outra skill ainda não instalada que também deve aparecer; pode repetir")
    parser.add_argument("--split", choices=SPLITS, default="train")
    parser.add_argument("--runs", type=positive(int), default=1, help="execuções por caso (padrão: 1)")
    parser.add_argument("--model", help="modelo; sem isto, usa o padrão da pessoa")
    parser.add_argument("--effort", help="esforço; sem isto, usa o padrão da pessoa")
    parser.add_argument("--timeout", type=positive(int), default=180, help="segundos por execução (padrão: 180)")
    parser.add_argument("--max-budget-usd", type=positive(float), default=1.0,
                        help="limite por execução em valor de API; uma chamada pode passar um pouco (padrão: 1.0)")
    parser.add_argument("--output", type=Path, required=True, help="JSON a criar; não sobrescreve")
    parser.add_argument("--claude", default="claude", help="comando do Claude Code")
    parser.add_argument("--run", action="store_true", help="usa os modelos; exige autorização da pessoa")
    args = parser.parse_args()
    try:
        candidate, files = load_skill(args.skill)
        skills = {candidate: files}
        for path in args.also:
            name, extra = load_skill(path)
            if name in skills:
                raise SkillError(f"skill repetida: {name}")
            skills[name] = extra
        if header_field(files["SKILL.md"], "disable-model-invocation").lower() in {"true", "yes", "on", "1"}:
            raise SkillError("esta skill é só manual, então não há acionamento automático para testar")
        cases = load_cases(args.cases, args.split)
        conflicts = find_conflicts(set(skills))
        if conflicts:
            raise SkillError("estas skills instaladas teriam prioridade sobre as testadas: " + ", ".join(conflicts)
                             + ". Não as mude sem autorização; teste em um ambiente separado")
        if args.output.exists() or args.output.is_symlink():
            raise SkillError(f"o arquivo já existe e não será sobrescrito: {args.output}")
    except (SkillError, OSError) as error:
        print(f"erro: {error}", file=sys.stderr)
        return 2

    total = len(cases) * args.runs
    plan = {"candidate": candidate, "hash": tree_hash(files),
            "also": {name: tree_hash(f) for name, f in skills.items() if name != candidate},
            "cases_file": str(args.cases), "split": args.split, "cases": len(cases),
            "runs_per_case": args.runs, "total_runs": total, "model": args.model or "padrão da pessoa",
            "effort": args.effort or "padrão da pessoa", "tools": TOOLS, "timeout_seconds": args.timeout,
            "budget_per_run_usd": args.max_budget_usd,
            "budget_total_usd": round(total * args.max_budget_usd, 2), "output": str(args.output),
            "sent_to_model": "os pedidos, a lista de skills, o conteúdo das skills acionadas e as instruções e "
                             "configurações pessoais que o Claude Code carregar",
            "limits": "sem MCP (nem skills vindas dele) e sem as skills do projeto atual. A lista pode variar "
                      "entre versões. Não é um sandbox"}
    if not args.run:
        print(json.dumps({"mode": "plan", **plan}, ensure_ascii=False, indent=2))
        print("Nenhum modelo foi usado. Peça autorização antes de acrescentar --run.", file=sys.stderr)
        return 0
    if shutil.which(args.claude) is None:
        print(f"erro: comando não encontrado: {args.claude}", file=sys.stderr)
        return 2

    rows: list[dict] = []
    state = {"complete": False, "stopped": None, "plan": plan, "summary": {}, "runs": rows}
    try:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.touch(exist_ok=False)
        consecutive = 0
        for repeat in range(1, args.runs + 1):  # alterna os casos em vez de repetir o mesmo em sequência
            for case in cases:
                row = run_case(args, case, candidate, skills)
                row["repeat"] = repeat
                rows.append(row)
                state["summary"] = summarize(rows, candidate)
                save(args.output, state)
                print(f"[{len(rows)}/{total}] {case['id']}: "
                      f"{row['error'] or ', '.join(row['skills']) or 'nenhuma skill'}", file=sys.stderr)
                consecutive = consecutive + 1 if row["status"] == "error" else 0
                if consecutive >= MAX_CONSECUTIVE_ERRORS and len(rows) < total:
                    state["stopped"] = f"{consecutive} erros seguidos"
                    break
            if state["stopped"]:
                break
        state["complete"] = len(rows) == total
    except KeyboardInterrupt:
        state["stopped"] = "interrompido pela pessoa"
    except OSError as error:
        print(f"erro: {error}", file=sys.stderr)
        return 2
    save(args.output, state)
    print(json.dumps({"complete": state["complete"], "stopped": state["stopped"],
                      "summary": state["summary"], "output": str(args.output)}, ensure_ascii=False, indent=2))
    return 0 if state["complete"] and not state["summary"]["errors"] else 1


if __name__ == "__main__":
    sys.exit(main())
