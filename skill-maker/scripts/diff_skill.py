#!/usr/bin/env python3
"""Mostra o conteúdo ou as mudanças de uma skill e calcula o hash para aprovação.

Exemplos:
  python3 diff_skill.py ./minha-skill
  python3 diff_skill.py ./minha-skill --old ./_lab/minha-skill/versoes/v1
  python3 diff_skill.py ./minha-skill --old ./v1 --json

Só lê arquivos. O hash considera caminhos, conteúdo e permissão de execução.
Códigos de saída: 0 = comparação concluída, com ou sem mudanças; 2 = erro.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from skill_files import SkillError, file_hash, is_executable, read_text, scan, tree_hash  # noqa: E402

# Pistas para a revisão humana. A lista não é completa.
CAPABILITIES = {
    "rede": re.compile(
        r"https?://|\b(?:curl|wget)\b|\b(?:requests|urllib|httpx|aiohttp|socket)\b|\bfetch\(|\bHttpService\b", re.I),
    "comandos": re.compile(
        r"\bsubprocess\b|\bos\.system\b|\bos\.popen\b|\bchild_process\b|\beval\(|\bexec\(|!`|```!|\b(?:ba|z)sh\s+-c\b"),
    "escrita ou exclusão": re.compile(
        r"\brm\s+-|\bunlink\(|\brmtree\(|\bwrite_(?:text|bytes)\(|\bopen\([^)\n]*[\"'][wax]b?\+?[\"']|\bos\.replace\("),
    "dependências": re.compile(
        r"\b(?:uvx|npx|pipx)\b|\b(?:pip3?|npm|pnpm|yarn|cargo|brew|apt)\s+(?:install|add)\b|^#\s*dependencies\s*=", re.M),
    "permissões e hooks": re.compile(
        r"^(?:allowed-tools|disallowed-tools|hooks|disable-model-invocation|context|agent)\s*:|\bsudo\s|bypassPermissions", re.M),
    "credenciais": re.compile(
        r"\.env\b|\.ssh\b|\.aws\b|\bos\.environ\b|\bgetenv\(|\b[A-Z][A-Z0-9_]*(?:TOKEN|SECRET|API_KEY|PASSWORD)\b"),
}


def capabilities(files: dict[str, Path]) -> dict[str, dict[str, list[str]]]:
    """Retorna {capacidade: {arquivo: trechos encontrados}}."""
    found: dict[str, dict[str, list[str]]] = {key: {} for key in CAPABILITIES}
    for rel, path in files.items():
        text = read_text(path)
        if text is None:
            continue
        for key, regex in CAPABILITIES.items():
            hits = sorted({match[0].strip()[:40] for match in regex.finditer(text)})
            if hits:
                found[key][rel] = hits
    return found


def added(old: dict, new: dict) -> dict[str, dict[str, list[str]]]:
    result: dict[str, dict[str, list[str]]] = {}
    for key, files in new.items():
        for rel, hits in files.items():
            extra = [hit for hit in hits if hit not in old.get(key, {}).get(rel, [])]
            if extra:
                result.setdefault(key, {})[rel] = extra
    return result


def compare(old: dict[str, Path], new: dict[str, Path]) -> dict:
    changed, modes, diffs, removed = [], [], [], {}
    for rel in sorted(set(old) | set(new)):
        before, after = old.get(rel), new.get(rel)
        if before and after:
            if is_executable(before) != is_executable(after):
                modes.append({"file": rel, "executable": is_executable(after)})
            if file_hash(before) == file_hash(after):
                continue
            changed.append(rel)
        a = read_text(before) if before else ""
        b = read_text(after) if after else ""
        if a is None or b is None:
            diffs.append(f"--- {rel}: arquivo binário; revise à parte")
            continue
        lines = list(difflib.unified_diff(
            a.splitlines(), b.splitlines(),
            f"antes/{rel}" if before else "/dev/null", f"depois/{rel}" if after else "/dev/null", lineterm=""))
        diffs.extend(lines)
        gone = [line[1:].strip() for line in lines[2:] if line.startswith("-") and line[1:].strip()]
        kept = {line[1:].strip() for line in lines[2:] if line.startswith("+")}
        gone = [line for line in gone if line not in kept]  # ignora linhas apenas movidas no arquivo
        if gone:
            removed[rel] = gone
    return {"added_files": sorted(set(new) - set(old)), "removed_files": sorted(set(old) - set(new)),
            "changed_files": changed, "mode_changes": modes, "removed_lines": removed, "diff": "\n".join(diffs)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("skill", type=Path, help="pasta da skill nova")
    parser.add_argument("--old", type=Path, help="pasta da versão anterior")
    parser.add_argument("--json", action="store_true", help="mostra o resultado em JSON")
    args = parser.parse_args()
    try:
        new, special, ignored = scan(args.skill)
        result: dict = {"hash": tree_hash(new), "not_hashed": special + ignored}
        new_caps = capabilities(new)
        if args.old:
            old, old_special, old_ignored = scan(args.old)
            result.update({"old_hash": tree_hash(old), "old_not_hashed": old_special + old_ignored})
            result.update(compare(old, new))
            result["new_capabilities"] = added(capabilities(old), new_caps)
        else:
            result["files"] = [{"file": rel, "bytes": path.stat().st_size, "executable": is_executable(path),
                                "sha256": file_hash(path)} for rel, path in new.items()]
            result["capabilities"] = {key: files for key, files in new_caps.items() if files}
    except (SkillError, OSError) as error:
        print(f"erro: {error}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    print(f"HASH: {result['hash']}")
    if result["not_hashed"]:
        print("ATENÇÃO, fora do hash e da comparação:", ", ".join(result["not_hashed"]))
    if args.old:
        print(f"HASH ANTERIOR: {result['old_hash']}")
        if result["old_not_hashed"]:
            print("ATENÇÃO, fora do hash anterior:", ", ".join(result["old_not_hashed"]))
        for label, key in (("ADICIONADOS", "added_files"), ("REMOVIDOS", "removed_files"),
                           ("ALTERADOS", "changed_files")):
            print(f"{label}: {', '.join(result[key]) or 'nenhum'}")
        for item in result["mode_changes"]:
            print(f"PERMISSÃO: {item['file']} {'agora é' if item['executable'] else 'não é mais'} executável")
        print("\nNOVOS SINAIS DE CAPACIDADE (revise cada um):")
    else:
        print("\nARQUIVOS:")
        for item in result["files"]:
            print(f"  {item['bytes']:>8}  {'x' if item['executable'] else '-'}  {item['file']}")
        print("\nSINAIS DE CAPACIDADE (revise cada um):")
    caps = result["new_capabilities" if args.old else "capabilities"]
    for key, files in caps.items():
        for rel, hits in files.items():
            print(f"  {key}: {rel}: {', '.join(hits[:6])}{' ...' if len(hits) > 6 else ''}")
    if not caps:
        print("  nenhum encontrado; isso não garante que não existam")
    if args.old:
        print("\nLINHAS REMOVIDAS OU REESCRITAS (explique as importantes):")
        for rel, lines in result["removed_lines"].items():
            print(f"  {rel}: {len(lines)}")
            for line in lines:
                print(f"    - {line}")
        if not result["removed_lines"]:
            print("  nenhuma")
        print("\nDIFF COMPLETO:")
        print(result["diff"] or "(sem mudanças de texto)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
