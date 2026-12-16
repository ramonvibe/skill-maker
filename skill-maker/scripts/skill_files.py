"""Funções compartilhadas: lista segura de arquivos e hash da skill."""
from __future__ import annotations

import hashlib
import os
import stat
from pathlib import Path

IGNORED_DIRS = {"__pycache__", ".git", "node_modules", ".venv"}
IGNORED_FILES = {".DS_Store"}


class SkillError(Exception):
    """Erro de uso ou de leitura que impede a análise."""


def scan(root: Path) -> tuple[dict[str, Path], list[str], list[str]]:
    """Retorna (arquivos comuns, itens não regulares, itens ignorados).

    Nunca segue links simbólicos. Os caminhos são relativos e usam '/'.
    """
    root = Path(root)
    if root.is_symlink():
        raise SkillError(f"a pasta da skill é um link simbólico: {root}. Informe o caminho real")
    if not root.is_dir():
        raise SkillError(f"pasta não encontrada: {root}")
    files: dict[str, Path] = {}
    special: list[str] = []
    ignored: list[str] = []

    def fail(error: OSError) -> None:
        raise SkillError(f"não foi possível ler {error.filename}: {error.strerror}")

    for current, dirs, names in os.walk(root, followlinks=False, onerror=fail):
        base = Path(current)
        kept = []
        for name in sorted(dirs):
            path = base / name
            rel = path.relative_to(root).as_posix()
            if path.is_symlink():
                special.append(rel)
            elif name in IGNORED_DIRS:
                ignored.append(rel + "/")
            else:
                kept.append(name)
        dirs[:] = kept
        for name in sorted(names):
            path = base / name
            rel = path.relative_to(root).as_posix()
            if not stat.S_ISREG(path.lstat().st_mode):
                special.append(rel)
            elif name in IGNORED_FILES or name.endswith(".pyc"):
                ignored.append(rel)
            else:
                files[rel] = path
    return dict(sorted(files.items())), sorted(special), sorted(ignored)


def file_hash(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def is_executable(path: Path) -> bool:
    return bool(path.stat().st_mode & 0o111)


def tree_hash(files: dict[str, Path]) -> str:
    """Hash de caminhos, conteúdo e permissão de execução."""
    digest = hashlib.sha256()
    for rel, path in sorted(files.items()):
        for part in (rel, "x" if is_executable(path) else "-", file_hash(path)):
            digest.update(part.encode("utf-8", "surrogateescape") + b"\0")
    return digest.hexdigest()


def read_text(path: Path) -> str | None:
    """Retorna o texto UTF-8 ou None se o arquivo for binário."""
    data = path.read_bytes()
    if b"\0" in data:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None
