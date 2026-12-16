#!/usr/bin/env bash
# Copia a skill-maker de ~/skills e a pesquisa que a originou para este repositório.
# Uso: ./sincronizar.sh   (depois: git add -A && git commit && git push)
set -euo pipefail
cd "$(dirname "$0")"
SRC="$HOME/skills"
TITULO="Criação avançada de skills para Claude"

mkdir -p _lab
rsync -a --delete "$SRC/skill-maker/" skill-maker/
rsync -a --delete --exclude versoes/ --exclude __pycache__/ "$SRC/_lab/skill-maker/" _lab/skill-maker/
mkdir -p pesquisa/notas
rsync -a --delete "$HOME/research_notes/$TITULO/" "pesquisa/notas/$TITULO/"
cp "$HOME/reports/$TITULO.md" pesquisa/

# Caminhos absolutos da máquina viram caminhos relativos ao repositório.
find skill-maker _lab pesquisa -type f \( -name '*.md' -o -name '*.py' -o -name '*.json' \) -print0 |
  xargs -0 sed -i -E \
    -e "s#$HOME/research_notes/#pesquisa/notas/#g" \
    -e "s#$HOME/reports/#pesquisa/#g" \
    -e "s#$HOME/skills/#./#g" \
    -e "s#$HOME/#~/#g"
echo "Sincronizado."
