#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["PyYAML==6.0.3"]
# ///
"""Cria um pacote .skill a partir da versão aprovada, sem instalar.

Exemplo:
  uv run package_skill.py ./minha-skill --output ./dist/minha-skill.skill \\
    --expect-hash HASH_APROVADO

O hash precisa ser o mesmo mostrado por diff_skill.py. O pacote é sempre feito no
formato portátil. O script não sobrescreve arquivos.
Códigos de saída: 0 = criado; 1 = reprovada ou hash diferente; 2 = erro.
"""
from __future__ import annotations

import argparse
import os
import sys
import tempfile
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_skill import check  # noqa: E402
from skill_files import SkillError, is_executable, scan, tree_hash  # noqa: E402

ZIP_DATE = (1980, 1, 1, 0, 0, 0)  # data fixa: a mesma versão gera sempre o mesmo pacote
MAX_BYTES = 30_000_000            # limite da Skills API, sem compressão


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("skill", type=Path, help="pasta da skill")
    parser.add_argument("--output", type=Path, required=True, help="arquivo .skill a criar, fora da pasta da skill")
    parser.add_argument("--expect-hash", required=True, help="hash completo aprovado")
    args = parser.parse_args()
    temp = None
    try:
        if args.output.suffix != ".skill":
            raise SkillError("o arquivo de saída precisa terminar em .skill")
        if args.output.exists() or args.output.is_symlink():
            raise SkillError(f"o arquivo já existe e não será sobrescrito: {args.output}")
        if args.output.resolve().is_relative_to(args.skill.resolve()):
            raise SkillError("salve o pacote fora da pasta da skill")
        report, _ = check(args.skill, "portable")
        if report.count("error"):
            print("REPROVADA: corrija os erros mostrados por check_skill.py", file=sys.stderr)
            return 1
        files, _, ignored = scan(args.skill)
        size = sum(path.stat().st_size for path in files.values())
        if size >= MAX_BYTES:
            print(f"REPROVADA: {size} bytes; a Skills API exige menos de {MAX_BYTES}", file=sys.stderr)
            return 1
        if tree_hash(files) != args.expect_hash:
            print(f"REPROVADA: o hash atual é {tree_hash(files)}, diferente do aprovado", file=sys.stderr)
            return 1
        args.output.parent.mkdir(parents=True, exist_ok=True)
        fd, temp = tempfile.mkstemp(dir=args.output.parent, suffix=".tmp")
        os.close(fd)
        folder = args.skill.resolve().name
        with zipfile.ZipFile(temp, "w", zipfile.ZIP_DEFLATED) as archive:
            for rel, path in files.items():
                info = zipfile.ZipInfo(f"{folder}/{rel}", ZIP_DATE)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.create_system = 3
                info.external_attr = (0o100755 if is_executable(path) else 0o100644) << 16
                archive.writestr(info, path.read_bytes())
        if tree_hash(scan(args.skill)[0]) != args.expect_hash:
            print("REPROVADA: a skill mudou durante o empacotamento", file=sys.stderr)
            return 1
        os.chmod(temp, 0o644)
        os.link(temp, args.output)  # falha se o destino tiver sido criado nesse meio-tempo
    except (SkillError, OSError) as error:
        print(f"erro: {error}", file=sys.stderr)
        return 2
    finally:
        if temp and os.path.exists(temp):
            os.unlink(temp)
    print(f"Criado: {args.output} ({len(files)} arquivos). Nada foi instalado.")
    if ignored:
        print("Fora do pacote:", ", ".join(ignored), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
