# Environmental Biology: Arizona Edition

A localized, annually updated edition of Matthew R. Fisher's open textbook *Environmental Biology*,
edited by Steve Merkley for Bio 105 at Cochise College. Licensed CC BY-NC 4.0 (see LICENSE.md).

## Building the book

1. Install Quarto (https://quarto.org/docs/get-started/).
2. In this folder, run `quarto render` (web version in `_book/`) or `quarto preview` to view it while editing.
3. For a PDF, run `quarto install tinytex` once, then add a `pdf:` format to `_quarto.yml`. (Until then, the chapter PDFs in each Chapter folder serve as the print version.)

## Layout

- `index.qmd` – preface, license, how to read the boxes
- `ch01.qmd` … `ch11.qmd` – one file per chapter
- `changes.qmd` – appendix listing every change from Fisher's original
- `images/chNN/` – figures and photos, named with chapter, section, subject, source and license

Blue boxes (`callout-note`) are updates; green boxes (`callout-tip`) are Arizona connections.
Dashed "Figure to be placed" boxes mark figures still to be added from the image audit.
Notes for editors are kept as HTML comments (`<!-- … -->`) and do not appear in the book.
