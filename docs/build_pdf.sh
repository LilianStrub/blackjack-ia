#!/usr/bin/env bash
# Génère docs/documentation.pdf à partir de docs/documentation.md.
#
# Prérequis : pandoc + un moteur LaTeX Unicode (xelatex, fourni par MacTeX /
# TeX Live). Installation macOS : `brew install pandoc` puis MacTeX.
#
# Usage : bash docs/build_pdf.sh
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"

# On se place dans docs/ pour que les chemins relatifs de la source Markdown
# (l'image de la courbe d'apprentissage) se résolvent correctement quel que
# soit le répertoire courant de l'appelant.
cd "$DIR"

pandoc "documentation.md" -o "documentation.pdf" \
  --pdf-engine=xelatex \
  --toc --toc-depth=2 \
  -V geometry:margin=2.4cm \
  -V mainfont="Helvetica Neue" \
  -V monofont="Menlo" \
  -V lang=fr \
  -V colorlinks=true -V linkcolor=teal -V urlcolor=teal

echo "OK docs/documentation.pdf généré."
