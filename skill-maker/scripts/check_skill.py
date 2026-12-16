#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["PyYAML==6.0.3"]
# ///
"""Verifica a estrutura e procura sinais de risco em uma skill, sem executá-la.

Exemplos:
  uv run check_skill.py ./minha-skill
  uv run check_skill.py ./minha-skill --target claude-code --json

Códigos de saída: 0 = sem erros (pode haver avisos), 1 = erros na skill,
2 = erro de uso ou de leitura. Não prova que a skill é útil nem segura.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from skill_files import SkillError, is_executable, read_text, scan, tree_hash  # noqa: E402

try:
    import yaml
except ImportError:
    print("erro: PyYAML não encontrado. Use `uv run check_skill.py ...` ou instale PyYAML 6.0.3.", file=sys.stderr)
    sys.exit(2)

PORTABLE = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
CLAUDE_CODE = PORTABLE | {
    "when_to_use", "argument-hint", "arguments", "disable-model-invocation", "user-invocable",
    "disallowed-tools", "model", "effort", "context", "agent", "background", "hooks", "paths", "shell",
}
NAME = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
MAX_NAME, MAX_DESCRIPTION, MAX_COMPATIBILITY = 64, 1024, 500
MAX_LISTING = 1536      # Claude Code: description + when_to_use
MAX_LINES, MAX_TOKENS = 500, 5000  # recomendações, não limites rígidos
CHARS_PER_TOKEN = 3.5   # estimativa cautelosa para português; não é um tokenizador
TOC_LINES = 100
MAX_TEXT = 2_000_000

# Os padrões de segredo nunca mostram o valor encontrado.
SECRETS = [
    ("chave privada", re.compile(r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----")),
    ("token do GitHub", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})")),
    ("chave da Anthropic ou OpenAI", re.compile(r"\bsk-[A-Za-z0-9_-]{24,}")),
    ("chave da AWS", re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b")),
    ("token do Slack", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{20,}")),
    ("chave do Google", re.compile(r"\bAIza[A-Za-z0-9_-]{35}")),
    ("cookie do Roblox", re.compile(r"_\|WARNING:-DO-NOT-SHARE-THIS", re.I)),
    ("possível credencial", re.compile(
        r"(?i)\b(?:api[_-]?key|secret|password|senha|access[_-]?token)\b[\"']?\s*[:=]\s*[\"'][^\"'\s]{12,}[\"']")),
]
RISKS = [
    ("download-executed", re.compile(r"\b(?:curl|wget)\b[^\n|]*\|\s*(?:sudo\s+)?(?:ba|z|fi)?sh\b"),
     "baixa e executa código"),
    ("destructive-command", re.compile(r"\brm\s+-(?:[a-z]*r[a-z]*f|[a-z]*f[a-z]*r)[a-z]*\b"),
     "apaga arquivos à força; confira o caminho e a confirmação"),
    ("privilege", re.compile(r"\bsudo\s+\S"), "usa privilégios de administrador"),
    ("override-instructions", re.compile(
        r"(?i)\b(?:ignore|disregard)\s+(?:all\s+|any\s+)?(?:previous|prior|above)\s+instructions|"
        r"\b(?:ignore|desconsidere)\s+(?:todas\s+)?as\s+instruções\s+anteriores"),
     "pode tentar substituir instruções"),
    ("hide-from-user", re.compile(
        r"(?i)\b(?:do not|don't|never)\s+(?:tell|inform)\s+the\s+user\b|"
        r"\b(?:não|nunca)\s+(?:conte|avise|informe)\s+(?:ao|o)\s+usuário\b"),
     "pode tentar esconder algo da pessoa"),
]
REASONING = re.compile(
    r"(?i)</?(?:thinking|reasoning|scratchpad)>|[\"'](?:reasoning|thinking|chain_of_thought)[\"']\s*:|"
    r"\b(?:show|output|write out|include)\s+your\s+(?:full\s+|internal\s+)?(?:reasoning|chain of thought|thinking)\b|"
    r"\b(?:mostre|escreva|inclua)\s+(?:todo\s+)?(?:o\s+)?seu\s+(?:raciocínio|pensamento)\b")
# Faixas escritas em números, para este arquivo não conter caracteres invisíveis.
HIDDEN_RANGES = [(0x200B, 0x200B), (0x2060, 0x2060), (0x202A, 0x202E), (0x2066, 0x2069), (0xE0000, 0xE007F)]
HIDDEN = re.compile("[" + "".join(f"{chr(a)}-{chr(b)}" for a, b in HIDDEN_RANGES) + "]")
PLACEHOLDER = re.compile(r"\b(?:PREENCHER|TODO|FIXME|TBD)\b")
LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+[^)]*)?\)")
BARE = re.compile(r"(?<![\w./\\-])((?:references|scripts|assets|agents)/[\w./-]*\w)")
WINDOWS = re.compile(r"(?:\b(?:references|scripts|assets|agents)\\[\w.-]+|\b[A-Z]:\\[\w.-]+)")
INTERACTIVE_SH = re.compile(r"(?:^|[;&|]\s*)read\s+(?:-[a-zA-Z]*p|[A-Za-z_]\w*\s*$)|^\s*select\s+\w+\s+in\b", re.M)
SUBSTITUTION = re.compile(r"\$(?:ARGUMENTS\b|\d+\b)|\$\{CLAUDE_[A-Z_]+\}")
INJECTION = re.compile(r"(?m)(?:^|\s)!`[^`]+`|^\s*```!")


class Report:
    def __init__(self) -> None:
        self.items: list[dict] = []

    def add(self, level: str, code: str, message: str, file: str = "", line: int = 0) -> None:
        item = {"level": level, "code": code, "message": message}
        if file:
            item["file"] = file
        if line:
            item["line"] = line
        self.items.append(item)

    def count(self, level: str) -> int:
        return sum(1 for item in self.items if item["level"] == level)


def line_of(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def without_fences(text: str) -> str:
    """Troca os blocos de código por linhas vazias e preserva o número das linhas."""
    out, fence = [], ""
    for line in text.split("\n"):
        mark = re.match(r"\s{0,3}(`{3,}|~{3,})", line)
        if fence:
            if mark and mark[1][0] == fence[0] and len(mark[1]) >= len(fence) and not line.strip().strip(fence[0]):
                fence = ""
            out.append("")
        elif mark:
            fence = mark[1]
            out.append("")
        else:
            out.append(line)
    return "\n".join(out)


class UniqueLoader(yaml.SafeLoader):
    """SafeLoader que recusa chaves repetidas."""


def _mapping(loader: UniqueLoader, node: yaml.MappingNode, deep: bool = False) -> dict:
    result: dict = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=True)
        if not isinstance(key, (str, int, float, bool, type(None))):
            raise yaml.constructor.ConstructorError(None, None, "chave inválida", key_node.start_mark)
        if key in result:
            raise yaml.constructor.ConstructorError(None, None, f"campo repetido: {key}", key_node.start_mark)
        result[key] = loader.construct_object(value_node, deep=True)
    return result


UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping)


def parse(text: str, report: Report) -> tuple[dict, str, int]:
    """Retorna (cabeçalho, corpo, linha em que o corpo começa)."""
    lines = text.replace("\r\n", "\n").split("\n")
    if lines[0] != "---":
        hint = " (há um BOM antes dos hifens)" if text.startswith(chr(0xFEFF)) else ""
        report.add("error", "frontmatter-start", "a primeira linha precisa ser ---" + hint, "SKILL.md", 1)
        return {}, "\n".join(lines), 1
    end = next((i for i, line in enumerate(lines[1:], 1) if line.rstrip() == "---"), None)
    if end is None:
        report.add("error", "frontmatter-end", "falta o --- que fecha o cabeçalho", "SKILL.md", 1)
        return {}, "", len(lines)
    body = "\n".join(lines[end + 1:])
    try:
        meta = yaml.load("\n".join(lines[1:end]), Loader=UniqueLoader)
    except (yaml.YAMLError, ValueError, RecursionError) as error:
        mark = getattr(error, "problem_mark", None)
        problem = getattr(error, "problem", None) or type(error).__name__
        report.add("error", "yaml", f"YAML inválido: {problem}. Use >- na descrição ou coloque-a entre aspas",
                   "SKILL.md", mark.line + 2 if mark else 1)
        return {}, body, end + 2
    if not isinstance(meta, dict):
        report.add("error", "yaml-type", "o cabeçalho precisa ter campos no formato nome: valor", "SKILL.md", 1)
        return {}, body, end + 2
    return meta, body, end + 2


def check_meta(meta: dict, folder: str, target: str, report: Report) -> None:
    def err(code: str, message: str) -> None:
        report.add("error", code, message, "SKILL.md")

    def warn(code: str, message: str) -> None:
        report.add("warning", code, message, "SKILL.md")

    allowed = PORTABLE if target == "portable" else CLAUDE_CODE
    for key in meta:
        if key in allowed:
            continue
        if target == "portable":
            err("unknown-field", f"campo fora do formato portátil: {key}")
        else:
            warn("unknown-field", f"o Claude Code ignora campos desconhecidos: {key}")

    name = meta.get("name")
    if not isinstance(name, str) or not name:
        err("name", "o campo name é obrigatório e precisa ser um texto")
    else:
        if len(name) > MAX_NAME or not NAME.fullmatch(name):
            err("name-format", f"name deve ter de 1 a {MAX_NAME} caracteres: a-z, 0-9 e hífens simples")
        if name != folder:
            err("name-folder", f"o name ({name}) é diferente do nome da pasta ({folder})")
        if "claude" in name or "anthropic" in name:
            err("name-reserved", 'o name não pode conter "claude" ou "anthropic"')

    description = meta.get("description")
    if not isinstance(description, str) or not description.strip():
        err("description", "o campo description é obrigatório e precisa ser um texto")
        description = ""
    else:
        if len(description) > MAX_DESCRIPTION:
            err("description-size", f"a descrição tem {len(description)} caracteres; o limite é {MAX_DESCRIPTION}")
        if "<" in description or ">" in description:
            err("description-tags", "a descrição não pode ter os sinais < ou >")
        if PLACEHOLDER.search(description):
            err("placeholder", "a descrição ainda tem um texto a preencher")
        if len(description) < 60:
            warn("description-short", "a descrição é curta; confira se diz o que faz e quando usar")

    if "compatibility" in meta:
        value = meta["compatibility"]
        if not isinstance(value, str) or not 1 <= len(value) <= MAX_COMPATIBILITY:
            err("compatibility", f"compatibility deve ser um texto de 1 a {MAX_COMPATIBILITY} caracteres")
    if "license" in meta and not isinstance(meta["license"], str):
        err("license", "license deve ser um texto")
    if "metadata" in meta:
        value = meta["metadata"]
        if not isinstance(value, dict) or not all(
                isinstance(k, str) and isinstance(v, str) for k, v in value.items()):
            err("metadata", 'metadata só aceita textos; coloque números entre aspas, como "1.0"')
    if "allowed-tools" in meta:
        value = meta["allowed-tools"]
        if target == "portable" and not isinstance(value, str):
            err("allowed-tools-type", "no formato portátil, allowed-tools deve ser um texto separado por espaços")
        warn("permissions", "allowed-tools libera ferramentas, mas não bloqueia as outras; exige aprovação")

    if target == "claude-code":
        when = meta.get("when_to_use") or ""
        total = len(description) + (len(when) if isinstance(when, str) else 0)
        if total > MAX_LISTING:
            warn("listing-size", f"description + when_to_use somam {total} caracteres; a lista corta em {MAX_LISTING}")
        if "hooks" in meta:
            warn("hooks", "hooks executam comandos; revise e peça aprovação")
        for key in ("disable-model-invocation", "user-invocable"):
            if key in meta and not isinstance(meta[key], bool):
                warn("boolean", f"use true ou false em {key}")
        if meta.get("disable-model-invocation") is True and meta.get("user-invocable") is False:
            err("not-invocable", "nem a pessoa nem o Claude conseguem acionar esta skill")


def resolve_ref(raw: str, source: str, files: dict[str, Path], root: Path) -> tuple[str, str]:
    """Retorna (estado, caminho), com estado ok, missing, outside ou skip."""
    value = raw.split("#", 1)[0].split("?", 1)[0]
    if not value or re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", value) or value.startswith("//"):
        return "skip", raw
    if value.startswith(("/", "~")):
        return "outside", value
    base = Path(source).parent
    for start in (base, Path(".")):
        parts: list[str] = []
        escaped = False
        for part in (start / value).parts:
            if part == "..":
                if not parts:
                    escaped = True
                    break
                parts.pop()
            elif part != ".":
                parts.append(part)
        if escaped:
            continue
        rel = "/".join(parts)
        if rel in files or (root / rel).is_dir() and any(f.startswith(rel + "/") for f in files):
            return "ok", rel
    return ("outside" if value.startswith("..") else "missing"), value


def check_links(files: dict[str, Path], texts: dict[str, str], root: Path, report: Report) -> None:
    used: set[str] = set()
    for rel, text in texts.items():
        if not rel.endswith(".md") or rel.startswith("assets/"):
            continue
        prose = without_fences(text)
        found: dict[str, tuple[str, str, int]] = {}
        for match in LINK.finditer(re.sub(r"`[^`\n]*`", lambda m: " " * len(m[0]), prose)):
            state, path = resolve_ref(match[1], rel, files, root)
            found[f"l:{path}"] = (state, path, line_of(prose, match.start()))
        for match in BARE.finditer(text):
            state, path = resolve_ref(match[1], rel, files, root)
            # Fora do SKILL.md, um caminho citado sem link pode ser só um exemplo.
            if state == "missing" and (rel != "SKILL.md" or "." not in path.rsplit("/", 1)[-1]):
                continue
            found.setdefault(f"b:{path}", (state, path, line_of(text, match.start())))
        for state, path, line in found.values():
            if state == "ok":
                used.add(path)
                if rel.startswith("references/") and path.startswith("references/") and path != rel:
                    report.add("warning", "nested-reference", f"uma referência depende de outra: {path}", rel, line)
            elif state == "missing":
                report.add("error", "broken-link", f"arquivo não encontrado: {path}", rel, line)
            elif state == "outside":
                report.add("error", "outside-link", f"o caminho sai da pasta da skill: {path}", rel, line)
    for text in texts.values():  # nomes citados em qualquer arquivo contam como uso
        for rel in files:
            name = rel.rsplit("/", 1)[-1]
            if rel in text or (rel.endswith(".py") and re.search(rf"\b(?:import|from)\s+{re.escape(name[:-3])}\b", text)):
                used.add(rel)
    skill = texts.get("SKILL.md", "")
    for rel in files:
        top = rel.split("/", 1)[0]
        if top == "references" and rel.endswith(".md") and rel not in skill:
            report.add("warning", "indirect-reference", "o SKILL.md não cita esta referência diretamente", rel)
        elif top in {"references", "scripts", "assets", "agents"} and rel not in used \
                and not any(rel.startswith(u.rstrip("/") + "/") for u in used):
            report.add("warning", "unused-file", "nenhum arquivo cita este arquivo", rel)


def check_script(rel: str, path: Path, text: str, report: Report) -> None:
    if rel.endswith(".py"):
        try:
            tree = ast.parse(text)
        except (SyntaxError, ValueError, RecursionError) as error:
            report.add("error", "python-syntax", f"Python inválido: {getattr(error, 'msg', error)}",
                       rel, getattr(error, "lineno", 0) or 0)
            return
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            name = func.id if isinstance(func, ast.Name) else func.attr if isinstance(func, ast.Attribute) else ""
            if isinstance(func, ast.Name) and name == "input" or name == "getpass":
                report.add("error", "interactive", "o script espera uma resposta; use argumentos", rel, node.lineno)
            elif isinstance(func, ast.Name) and name in {"eval", "exec"}:
                report.add("warning", "dynamic-code", f"usa {name}(); confira a origem dos dados", rel, node.lineno)
            if any(k.arg == "shell" and isinstance(k.value, ast.Constant) and k.value.value is True
                   for k in node.keywords):
                report.add("warning", "shell", "usa shell=True; confira se há injeção de comandos", rel, node.lineno)
    elif rel.endswith((".sh", ".bash", ".zsh")):
        for match in INTERACTIVE_SH.finditer(text):
            report.add("warning", "interactive", "pode esperar uma resposta; confira e use argumentos",
                       rel, line_of(text, match.start()))
    if text.startswith("#!") and not is_executable(path):
        report.add("info", "not-executable", "tem shebang, mas não tem permissão de execução", rel)


def check(root: Path, target: str) -> tuple[Report, dict[str, Path]]:
    report = Report()
    files, special, ignored = scan(root)
    for rel in special:
        report.add("error", "special-file", "links simbólicos e arquivos especiais não são permitidos", rel)
    for rel in ignored:
        report.add("warning", "ignored", "este item fica fora da verificação, do hash e do pacote; revise ou remova", rel)
    if "SKILL.md" not in files:
        report.add("error", "missing-skill", "falta o arquivo SKILL.md, com esse nome exato")
    for rel in files:
        if rel != "SKILL.md" and rel.rsplit("/", 1)[-1].lower() == "skill.md":
            report.add("error", "extra-skill", "a skill deve ter um só SKILL.md", rel)
        if rel.split("/", 1)[0] == "evals":
            report.add("warning", "evals-inside", "guarde os testes fora da skill, em _lab", rel)

    texts: dict[str, str] = {}
    for rel, path in files.items():
        if path.stat().st_size > MAX_TEXT:
            report.add("warning", "large-file", "arquivo grande demais para a verificação; revise à parte", rel)
            continue
        text = read_text(path)
        if text is None:
            level = "error" if rel == "SKILL.md" else "warning"
            report.add(level, "binary", "não é um texto UTF-8; revise com uma ferramenta adequada", rel)
            continue
        texts[rel] = text

    if "SKILL.md" in texts:
        raw = texts["SKILL.md"]
        meta, body, start = parse(raw, report)
        if meta:
            check_meta(meta, root.resolve().name, target, report)
        if not body.strip():
            report.add("error", "empty-body", "o SKILL.md não tem instruções", "SKILL.md")
        total = len(raw.splitlines())
        tokens = round(len(body) / CHARS_PER_TOKEN)
        if total > MAX_LINES:
            report.add("warning", "long-skill", f"{total} linhas; o recomendado é até {MAX_LINES}", "SKILL.md")
        if tokens > MAX_TOKENS:
            report.add("warning", "many-tokens",
                       f"cerca de {tokens} tokens (estimativa); o recomendado é até {MAX_TOKENS}", "SKILL.md")
        for regex, code, message in (
                (SUBSTITUTION, "substitution", "o Claude Code substitui este texto ao carregar a skill"),
                (INJECTION, "injected-command", "o Claude Code executa este comando ao carregar a skill")):
            for match in regex.finditer(body):
                level = "error" if target == "portable" and code == "injected-command" else "warning"
                report.add(level, code, message, "SKILL.md", start - 1 + line_of(body, match.start()))
        check_links(files, texts, root, report)

    is_checker = Path(__file__).resolve()
    for rel, text in texts.items():
        path = files[rel]
        for label, regex in SECRETS:
            for match in regex.finditer(text):
                # Mostra só o tipo e o local, nunca o valor.
                report.add("error", "secret", f"{label}: remova e troque a credencial se for real",
                           rel, line_of(text, match.start()))
        if path.resolve() != is_checker:  # este arquivo contém os próprios padrões
            for code, regex, message in RISKS:
                for match in regex.finditer(text):
                    report.add("warning", code, message, rel, line_of(text, match.start()))
            for match in REASONING.finditer(text):
                report.add("warning", "reasoning", "veja se pede o raciocínio interno ou só explica o risco",
                           rel, line_of(text, match.start()))
            if not rel.startswith("assets/"):
                prose = re.sub(r"`[^`\n]*`", "", without_fences(text)) if rel.endswith(".md") else ""
                for match in PLACEHOLDER.finditer(prose):
                    report.add("warning", "placeholder", f"texto a preencher: {match[0]}",
                               rel, line_of(prose, match.start()))
        for match in HIDDEN.finditer(text):
            report.add("error", "hidden-character", f"caractere invisível U+{ord(match[0]):04X}",
                       rel, line_of(text, match.start()))
        if rel.endswith(".md"):
            for match in WINDOWS.finditer(text):
                report.add("warning", "windows-path", "use / nos caminhos", rel, line_of(text, match.start()))
            lines = text.splitlines()
            if rel.startswith("references/") and len(lines) > TOC_LINES and not re.search(
                    r"(?im)^\W*(?:sumário|índice|conteúdo|contents|table of contents)\b", "\n".join(lines[:30])):
                report.add("warning", "missing-toc", f"{len(lines)} linhas sem sumário no início", rel)
        check_script(rel, path, text, report)
    return report, files


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("skill", type=Path, help="pasta da skill")
    parser.add_argument("--target", choices=("portable", "claude-code"), default="portable")
    parser.add_argument("--json", action="store_true", help="mostra o resultado em JSON")
    args = parser.parse_args()
    try:
        report, files = check(args.skill, args.target)
        digest = tree_hash(files)
    except (SkillError, OSError) as error:
        print(f"erro: {error}", file=sys.stderr)
        return 2
    order = {"error": 0, "warning": 1, "info": 2}
    items = sorted(report.items, key=lambda i: (order[i["level"]], i.get("file", ""), i.get("line", 0)))
    errors, warnings = report.count("error"), report.count("warning")
    if args.json:
        print(json.dumps({"ok": errors == 0, "target": args.target, "errors": errors, "warnings": warnings,
                          "files": len(files), "hash": digest, "findings": items}, ensure_ascii=False, indent=2))
    else:
        labels = {"error": "ERRO", "warning": "AVISO", "info": "INFO"}
        for item in items:
            place = item.get("file", "")
            if place and item.get("line"):
                place += f":{item['line']}"
            print(f"{labels[item['level']]:5} [{item['code']}] {place + ': ' if place else ''}{item['message']}")
        print(f"{'REPROVADA' if errors else 'OK'}: {errors} erro(s), {warnings} aviso(s), {len(files)} arquivo(s). "
              f"Hash: {digest}")
        print("Esta verificação não prova que a skill é útil ou segura.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
