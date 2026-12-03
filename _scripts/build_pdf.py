#!/usr/bin/env python3
"""Build the print/PDF edition from the rendered website.

Usage (after `quarto render --to html`):
    python3 _scripts/build_pdf.py

The PDF uses the same look as the website (fonts, colours, boxes, figures):
it stitches the rendered pages in _book/ into one print page, prints it with
Chromium (Playwright), adds a title page and a contents page with page numbers,
and writes _book/Environmental-Biology-Arizona-Edition.pdf.

Needs: Python 3, beautifulsoup4, playwright (with Chromium), pypdf.
Fonts: Literata and Archivo (SIL Open Font License) are bundled in _scripts/fonts.
"""
import os, re, sys, html
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edition as _edition

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, '_book')
E = _edition.load(ROOT)
PDF = os.path.join(OUT, E['pdf'])
PAGES = ['index.html'] + [f'ch{n:02d}.html' for n in range(1, 12)] + ['changes.html']
BANNER = E['banner']
PRINT_IMG = '_print_img'   # downsized copies for print, kept in _book/_print_img (not published)
MAX_PX = 1100              # about 170 dpi across a 6.5-inch text column


def print_copy(src):
    """Return the path of a downsized copy of an image for the PDF (made once, then reused)."""
    if not src.startswith('images/'):
        return src
    full = os.path.join(OUT, src)
    if not os.path.exists(full):
        return src
    base, ext = os.path.splitext(src[len('images/'):])
    ext = ext.lower()
    keep_png = False
    if ext == '.png':
        with Image.open(full) as probe:
            colors = probe.convert('RGB').getcolors(maxcolors=4096)
            keep_png = colors is not None          # few colours: a chart or diagram, keep it sharp
    out_rel = f'{PRINT_IMG}/{base}{".png" if keep_png else ".jpg"}'
    out = os.path.join(OUT, out_rel)
    if os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(full):
        return out_rel
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im = Image.open(full)
    im.thumbnail((MAX_PX, MAX_PX * 2))
    if out.endswith('.png'):
        im.save(out, optimize=True)
    else:
        im.convert('RGB').save(out, quality=70, optimize=True, progressive=True)
    return out_rel


def book_info():
    y = open(os.path.join(ROOT, '_quarto.yml'), encoding='utf-8').read()
    g = lambda k: (re.search(rf'^\s*(?:-\s*)?{k}:\s*"?([^"\n]+)"?', y, re.M) or [None, ''])[1].strip()
    return {'title': g('title'), 'subtitle': g('subtitle'), 'editor': g('name'),
            'affiliation': g('affiliation'), 'description': g('description')}


FONT_CSS = ''.join(
    f"@font-face{{font-family:'{fam}';font-style:{st};font-weight:100 900;"
    f"src:url('file://{HERE}/fonts/{fam.lower()}-{sub}-wght-{st}.woff2') format('woff2');unicode-range:{rng};}}\n"
    for fam in ('Literata', 'Archivo') for st in ('normal', 'italic')
    for sub, rng in (('latin', 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD'),
                     ('latin-ext', 'U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF')))

PRINT_CSS = """
@page { size: Letter; margin: 0.7in 0.9in 0.75in 0.9in; }
html, body { background: #fff !important; }
body { font-size: 11pt; line-height: 1.5; }
#quarto-header, #quarto-sidebar, #quarto-margin-sidebar, nav.page-navigation, footer, .quarto-search,
#quarto-back-to-top, .anchorjs-link, .quarto-color-scheme-toggle, .quarto-title-meta, .callout-btn-toggle,
.callout-toggle { display: none !important; }
#quarto-content, main.content { display: block !important; width: auto !important; max-width: none !important;
  margin: 0 !important; padding: 0 !important; grid-template-columns: none !important; }
.print-chapter { break-before: page; }
.print-chapter:first-of-type { break-before: auto; }
main h2, main h2.sec { font-size: 18pt; margin: 22pt 0 8pt; padding-top: 8pt; break-after: avoid; }
main h3 { font-size: 13pt; margin: 16pt 0 5pt; break-after: avoid; }
main h4 { font-size: 11pt; break-after: avoid; }
p { orphans: 3; widows: 3; }
figure.fig, figure.hero, table, tr, .callout-header { break-inside: avoid; }
figure.fig img { max-height: 4.6in !important; box-shadow: none; border: 1px solid #e3e7ea; }
main img.tall { max-height: 8in !important; }
figure.fig figcaption, main figcaption, p.hero-cap { font-size: 8.5pt; }
.credit { font-size: 7.5pt; }
figure.hero img { height: 3.3in !important; }
figure.hero h1.title { font-size: 30pt !important; }
.az-intro { font-size: 8.5pt; }
div.callout { font-size: 9.5pt; margin: 12pt 0; }
div.callout .callout-header { break-after: avoid; }
.callout-collapse, .callout-collapse.collapse { display: block !important; height: auto !important; }
a { color: inherit !important; text-decoration: none !important; }
main table { font-size: 8pt; }
.pmark { font-size: 2px; color: #fff; line-height: 2px; display: block; height: 2px; }
/* title page */
.title-page { break-after: page; text-align: left; }
.title-page figure.hero img { height: 4.2in !important; }
.title-page .tp-sub { font-family: var(--az-display); font-size: 16pt; color: var(--az-muted); margin: 18pt 0 4pt; }
.title-page .tp-desc { font-size: 11.5pt; margin: 6pt 0 28pt; max-width: 5.6in; }
.title-page .tp-ed { font-family: var(--az-display); font-size: 12pt; }
.title-page .tp-lic { font-family: var(--az-display); font-size: 8.5pt; color: var(--az-muted); margin-top: 1.4in; max-width: 6in; }
/* contents page */
.toc-page { break-after: page; }
.toc-page h2 { border-top: 3px solid var(--az-ink); }
.toc-page ol { list-style: none; padding: 0; margin: 12pt 0 0; font-family: var(--az-display); font-size: 11.5pt; }
.toc-page li { display: flex; align-items: baseline; gap: 8pt; padding: 5pt 0; border-bottom: 1px solid var(--az-rule); }
.toc-page li .n { width: 2.2em; color: var(--az-dusk); font-weight: 700; }
.toc-page li .t { flex: 1; }
.toc-page li .p { font-variant-numeric: tabular-nums; color: var(--az-muted); }
"""


def chapter_html(name):
    soup = BeautifulSoup(open(os.path.join(OUT, name), encoding='utf-8').read(), 'html.parser')
    main = soup.find('main', id='quarto-document-content')
    for sel in ('nav.page-navigation', '.quarto-title-meta', 'script'):
        for el in main.select(sel):
            el.decompose()
    title = ''
    h1 = main.select_one('h1.title')
    if h1:
        title = h1.get_text(' ', strip=True)
    kick = main.select_one('.kick')
    num = ''
    if kick:
        m = re.search(r'Chapter\s+(\d+)', kick.get_text())
        num = m.group(1) if m else ''
    for img in main.find_all('img'):
        img['src'] = print_copy(img.get('src', ''))
        img.attrs.pop('loading', None)
    return main.decode_contents(), title, num


def build_html(info, toc_pages=None):
    head_src = BeautifulSoup(open(os.path.join(OUT, 'ch01.html'), encoding='utf-8').read(), 'html.parser')
    links = []
    for l in head_src.head.find_all('link', rel=True):
        href = l.get('href', '')
        if 'stylesheet' in l['rel'] and 'dark' not in href and 'googleapis' not in href:
            links.append(f'<link rel="stylesheet" href="{href}">')
    parts, toc = [], []
    for i, name in enumerate(PAGES):
        body, title, num = chapter_html(name)
        if name == 'index.html':
            # drop the web hero and description on the preface; the title page replaces them
            bs = BeautifulSoup(body, 'html.parser')
            for el in bs.select('figure.book-hero, p.hero-cap, header#title-block-header'):
                el.decompose()
            body = str(bs)
            title, num = 'Preface', ''
        elif name == 'changes.html':
            num = 'App.'
        toc.append((num, title, f'PMARK{i:02d}'))
        parts.append(f'<section class="print-chapter"><span class="pmark">PMARK{i:02d}</span>{body}</section>')
    rows = ''.join(
        f'<li><span class="n">{html.escape(n)}</span><span class="t">{html.escape(t)}</span>'
        f'<span class="p">{(toc_pages or {}).get(m, "")}</span></li>' for n, t, m in toc)
    hero = (f'<figure class="hero book-hero"><img src="{print_copy(BANNER)}" alt="{html.escape(E["banner_alt"], quote=True)}">'
            f'<div class="ttl"><div class="kick">{html.escape(E["edition"])} · {html.escape(info["subtitle"])}</div>'
            f'<h1 class="title">Environmental Biology</h1></div></figure>'
            f'<p class="hero-cap">{E["banner_caption"]}<span class="credit">{E["banner_credit"]}</span></p>') if BANNER else (
            f'<div class="kick">{html.escape(E["edition"])} · {html.escape(info["subtitle"])}</div>'
            f'<h1 class="title">Environmental Biology</h1>')
    title_page = (
        f'<section class="title-page">{hero}'
        f'<div class="tp-sub">{E["lineage"]}</div>'
        f'<p class="tp-desc">{html.escape(info["description"])}</p>'
        f'<div class="tp-ed"><b>{html.escape(info["editor"])}</b><br>{html.escape(info["affiliation"])}</div>'
        f'<p class="tp-lic">Licensed under a Creative Commons Attribution-NonCommercial 4.0 International License (CC BY-NC 4.0). '
        f'{E["adapted_from"]} Images keep the licenses given in their credit lines. '
        f'The online edition, with the latest updates, is the version of record.</p></section>')
    toc_page = f'<section class="toc-page"><h2>Contents</h2><ol>{rows}</ol></section>'
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
            f'<base href="file://{OUT}/">' + ''.join(links) +
            f'<style>{FONT_CSS}{PRINT_CSS}</style></head>'
            '<body class="az-styled az-print"><div id="quarto-content"><main class="content" id="quarto-document-content">'
            + title_page + toc_page + ''.join(parts) + '</main></div></body></html>')


FOOTER = ('<div style="width:100%;font-family:Helvetica,Arial,sans-serif;font-size:7.5px;color:#5d6b75;'
          'padding:0 0.9in;display:flex;justify-content:space-between;">'
          f'<span>Environmental Biology: {html.escape(E["edition"])}</span><span class="pageNumber"></span></div>')


def render(pw_page, html_text, path):
    tmp = os.path.join(OUT, '_print.html')
    open(tmp, 'w', encoding='utf-8').write(html_text)
    pw_page.goto('file://' + tmp)
    pw_page.wait_for_load_state('networkidle')
    pw_page.evaluate('document.fonts.ready')
    pw_page.emulate_media(media='print')
    pw_page.pdf(path=path, format='Letter', print_background=True, outline=True, tagged=True,
                display_header_footer=True, header_template='<span></span>', footer_template=FOOTER,
                margin={'top': '0.7in', 'bottom': '0.75in', 'left': '0.9in', 'right': '0.9in'})
    os.remove(tmp)


def find_marks(path):
    marks = {}
    for i, pg in enumerate(PdfReader(path).pages):
        for m in re.findall(r'PMARK\d\d', pg.extract_text() or ''):
            marks.setdefault(m, i + 1)
    return marks


def main():
    info = book_info()
    tmp_pdf = PDF + '.tmp.pdf'
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(color_scheme='light')
        render(pg, build_html(info), tmp_pdf)              # pass 1: find where each part starts
        marks = find_marks(tmp_pdf)
        render(pg, build_html(info, {k: str(v) for k, v in marks.items()}), tmp_pdf)  # pass 2: contents page numbers
        again = find_marks(tmp_pdf)
        if again != marks:
            render(pg, build_html(info, {k: str(v) for k, v in again.items()}), tmp_pdf)
        b.close()
    w = PdfWriter(clone_from=tmp_pdf)
    w.add_metadata({'/Title': f'{info["title"]} ({info["subtitle"]})', '/Author': info['editor'],
                    '/Subject': info['description']})
    # Accessibility (PDF/UA): PDF viewers show the document title, not the file name
    w.create_viewer_preferences().display_doctitle = True
    w.write(PDF)
    os.remove(tmp_pdf)
    try:  # optional: smaller file with object streams (pip install pikepdf)
        import pikepdf
        with pikepdf.open(PDF, allow_overwriting_input=True) as pdf:
            pdf.save(PDF, object_stream_mode=pikepdf.ObjectStreamMode.generate,
                     compress_streams=True, recompress_flate=True)
    except ImportError:
        pass
    n = len(PdfReader(PDF).pages)
    print(f'build_pdf: wrote {os.path.relpath(PDF, ROOT)} ({n} pages, {os.path.getsize(PDF)/1e6:.1f} MB)')


if __name__ == '__main__':
    main()
