#!/bin/sh
# Build the whole book: the website (with the Arizona Edition styling), the PDF,
# the regional-edition builder page, and every regional edition in regional/regions/.
#   sh _scripts/build_all.sh
set -e
cd "$(dirname "$0")/.."
quarto render --to html
python3 _scripts/build_pdf.py
python3 _scripts/make_slots.py
for f in regional/regions/*.json; do
  [ -e "$f" ] || continue
  python3 _scripts/build_region.py "$f"
done
python3 _scripts/regions_index.py
