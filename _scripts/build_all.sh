#!/bin/sh
# Build the whole book: the website (with the Arizona Edition styling) and then the PDF.
#   sh _scripts/build_all.sh
set -e
cd "$(dirname "$0")/.."
quarto render --to html
python3 _scripts/build_pdf.py
