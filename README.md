# Environmental Biology: Arizona Edition

A localized, annually updated edition of Matthew R. Fisher's open textbook *Environmental Biology*,
edited by Steve Merkley for Bio 105 at Cochise College. Licensed CC BY-NC 4.0 (see LICENSE.md).

**Read the book:** https://stevemerkley.github.io/envbio-arizona/ (a PDF download is linked at the top of the sidebar).

## Suggesting a correction or update

Every page has a **"Suggest a correction or update"** link. It opens a GitHub issue where you can describe
what should change and give a source. The editor reviews suggestions before each yearly edition.

## Yearly updates

The book is checked and updated once a year (starting in mid-January). The whole process is in
[UPDATING.md](UPDATING.md); editorial rules are in [STYLE.md](STYLE.md); the scripts and the watchlist of
fast-changing facts are in `_updates/`.

## Regional editions

Instructors elsewhere can build their own regional edition at https://stevemerkley.github.io/envbio-arizona/builder/ ;
see [regional/README.md](regional/README.md).

## How the book is published

The website and the PDF are rebuilt automatically every time changes are pushed to the `main` branch
(see `.github/workflows/publish.yml`). The build takes about five minutes; progress shows in the **Actions** tab.

## Building the book on your own computer (optional)

1. Install Quarto 1.6 (https://quarto.org/docs/get-started/) and Python 3.
2. Install the Python packages: `pip install -r _scripts/requirements.txt`, then `python -m playwright install chromium`.
3. In this folder, run `sh _scripts/build_all.sh`. The website goes to `_book/` and the PDF to
   `_book/Environmental-Biology-Arizona-Edition.pdf`.

## Layout

- `index.qmd` – preface, license, how to read the boxes
- `ch01.qmd` … `ch11.qmd` – one file per chapter
- `changes.qmd` – appendix listing every change from Fisher's original
- `images/chNN/` – figures and photos, named with chapter, section, subject, source and license
- `arizona.scss`, `arizona-dark.scss`, `styles.css` – the book's look (light and dark themes)
- `_scripts/postrender.py` – adds the chapter openers, figure numbers, box labels and review-question layout after Quarto renders
- `_scripts/build_pdf.py` – makes the PDF from the rendered pages; `_scripts/fonts/` holds its fonts (SIL Open Font License)

Blue boxes (`callout-note`) are updates; green boxes (`callout-tip`) are Arizona connections.
