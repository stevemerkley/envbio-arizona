#!/usr/bin/env python3
"""Arizona Edition look: post-render pass over the HTML that Quarto writes.

Run automatically by Quarto (see `post-render` in _quarto.yml). It does not change
any .qmd source; it only reshapes the rendered pages so that styles.css and
arizona.scss can give them the look of the Chapter 8 sample:

  * chapter opener photo + title  ->  full-width "hero" with the title over the photo
  * colour key under the hero
  * "8.1 Food Security" headings   ->  section number in the accent colour
  * image + italic caption pairs   ->  <figure> with "Figure N." in bold and the
                                      "(credit: ...)" moved to its own small line
  * callout titles                 ->  small uppercase tag + title
  * sidebar chapter list           ->  number column + short title
  * review questions               ->  space between questions, indented smaller choices
  * light/dark toggle              ->  first visit follows the system setting

Each page is marked when done, so running the script twice changes nothing.
"""
import glob, os, re, sys
from bs4 import BeautifulSoup, NavigableString
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import edition as _edition

OUT = os.environ.get('QUARTO_PROJECT_OUTPUT_DIR', '_book')
MARK = 'az-styled'
E = _edition.load('.')
BANNER = E['banner']

def edition():
    """'Fall 2026' from the book subtitle in _quarto.yml."""
    try:
        y = open('_quarto.yml', encoding='utf-8').read()
        m = re.search(r'^\s*subtitle:\s*"?([^"\n]+)"?', y, re.M)
        return m.group(1).strip() if m else ''
    except OSError:
        return ''

ED = edition()
CH_RE = re.compile(r'^Chapter\s+(\d+):\s*(.+)$')


def split_caption(soup, em):
    """Return (figure_label, caption_nodes_html, credit_html) for an <em> caption."""
    html = em.decode_contents().strip()
    credit = ''
    i = html.rfind('(credit')
    if i == -1:
        i = html.rfind('(Credit')
    if i != -1 and html.endswith(')'):
        credit = html[i + 1:-1].strip()
        credit = re.sub(r'^[Cc]redit:\s*', '', credit)
        credit = credit[0].upper() + credit[1:] if credit else credit
        html = html[:i].rstrip()
    label = ''
    m = re.match(r'^(Figure\s+\d+[a-z]?\.)\s*', html)
    if m:
        label = m.group(1)
        html = html[m.end():]
    return label, html, credit


def is_img_para(p):
    if p is None or p.name != 'p':
        return False
    kids = [k for k in p.contents if not (isinstance(k, NavigableString) and not k.strip())]
    return len(kids) == 1 and getattr(kids[0], 'name', None) == 'img'


def caption_em(p):
    if p is None or p.name != 'p':
        return None
    kids = [k for k in p.contents if not (isinstance(k, NavigableString) and not k.strip())]
    if len(kids) == 1 and getattr(kids[0], 'name', None) == 'em':
        return kids[0]
    return None


def next_tag(el):
    n = el.next_sibling
    while n is not None and isinstance(n, NavigableString) and not n.strip():
        n = n.next_sibling
    return n


def build_figure(soup, img_p, cap_p, cls='fig'):
    img = img_p.find('img')
    fig = soup.new_tag('figure', attrs={'class': cls})
    wrap = soup.new_tag('div', attrs={'class': 'imgs'})
    wrap.append(img.extract())
    fig.append(wrap)
    if cap_p is not None:
        em = caption_em(cap_p)
        label, body, credit = split_caption(soup, em)
        fc = soup.new_tag('figcaption')
        frag = ''
        if label:
            frag += f'<b>{label}</b> '
        frag += body
        if credit:
            frag += f'<span class="credit">{credit}</span>'
        for node in list(BeautifulSoup(frag, 'html.parser').contents):
            fc.append(node)
        fig.append(fc)
        cap_p.decompose()
    img_p.replace_with(fig)
    return fig


def style_page(path):
    s = open(path, encoding='utf-8').read()
    if MARK in s:
        return False
    soup = BeautifulSoup(s, 'html.parser')
    body = soup.body
    if body is None:
        return False
    main = soup.find('main', id='quarto-document-content')

    # ---- sidebar: brand + numbered chapter list ----
    st = soup.select_one('.sidebar-title a')
    if st and E['edition'] in st.get_text():
        st.clear()
        b = soup.new_tag('span', attrs={'class': 'bk'}); b.string = 'Environmental Biology'
        e = soup.new_tag('span', attrs={'class': 'ed'}); e.string = E['edition']
        st.append(b); st.append(soup.new_tag('br')); st.append(e)
        # link to the PDF edition (built by _scripts/build_pdf.py)
        dl = BeautifulSoup(f'<div class="az-pdf"><a href="{E["pdf"]}" download>'
                           '<i class="bi bi-file-earmark-pdf"></i> Download the PDF</a></div>', 'html.parser')
        st.parent.insert_after(dl)
    for span in soup.select('#quarto-sidebar span.chapter-title, #quarto-sidebar span.menu-text'):
        m = CH_RE.match(span.get_text().strip())
        if m:
            span.clear()
            cn = soup.new_tag('span', attrs={'class': 'cn'}); cn.string = m.group(1)
            span.append(cn); span.append(m.group(2))

    if main is not None:
        # ---- chapter hero ----
        h1 = main.select_one('header#title-block-header h1.title')
        title_text = h1.get_text().strip() if h1 else ''
        m = CH_RE.match(title_text)
        header = main.select_one('header#title-block-header')
        if m and header is not None:
            first = next_tag(header)
            if is_img_para(first):
                cap = next_tag(first)
                img = first.find('img')
                hero = soup.new_tag('figure', attrs={'class': 'hero'})
                hero.append(img.extract())
                ttl = soup.new_tag('div', attrs={'class': 'ttl'})
                kick = soup.new_tag('div', attrs={'class': 'kick'}); kick.string = f'Chapter {m.group(1)}'
                newh1 = soup.new_tag('h1', attrs={'class': 'title'}); newh1.string = m.group(2)
                ttl.append(kick); ttl.append(newh1)
                hero.append(ttl)
                first.decompose()
                header.clear()
                header['class'] = header.get('class', []) + ['az-hero-header']
                header.append(hero)
                em = caption_em(cap)
                if em is not None:
                    label, body_html, credit = split_caption(soup, em)
                    hc = soup.new_tag('p', attrs={'class': 'hero-cap'})
                    frag = body_html + (f'<span class="credit">{credit}</span>' if credit else '')
                    for node in list(BeautifulSoup(frag, 'html.parser').contents):
                        hc.append(node)
                    cap.replace_with(hc)
                    anchor = hc
                else:
                    anchor = header
                key = BeautifulSoup(
                    f'<div class="az-intro"><span><b>{E["edition"]}</b> of Matthew R. Fisher’s '
                    '<i>Environmental Biology</i> (CC BY 4.0)</span>'
                    f'<span class="key"><i class="k-upd"></i>Updated{(" for " + ED) if ED else ""}</span>'
                    f'<span class="key"><i class="k-az"></i>{E["label"]}</span></div>',
                    'html.parser')
                anchor.insert_after(key)
            elif h1 is not None:
                # chapter without an opener photo: keep the title, add the kicker
                h1.clear()
                kick = soup.new_tag('div', attrs={'class': 'kick'}); kick.string = f'Chapter {m.group(1)}'
                h1.insert_before(kick)
                h1.string = m.group(2)

        # ---- book front page (index.html): banner hero ----
        if os.path.basename(path) == 'index.html' and header is not None and not m:
            tb = header.select_one('h1.title')
            if tb is not None and BANNER and os.path.exists(os.path.join(OUT, BANNER)):
                hero = BeautifulSoup(
                    f'<figure class="hero book-hero"><img src="{BANNER}" alt="{E["banner_alt"]}">'
                    f'<div class="ttl"><div class="kick">{E["edition"]}' + (f' · {ED}' if ED else '') + '</div>'
                    '<h1 class="title">Environmental Biology</h1></div></figure>'
                    f'<p class="hero-cap">{E["banner_caption"]}'
                    f'<span class="credit">{E["banner_credit"]}</span></p>', 'html.parser')
                sub = header.select_one('.subtitle')
                if sub is not None:
                    sub.decompose()
                tb.replace_with(hero)

        # ---- section numbers ----
        for h2 in main.find_all('h2'):
            first_txt = h2.contents[0] if h2.contents else None
            if isinstance(first_txt, NavigableString):
                mm = re.match(r'^(\d+\.\d+)\s+(.*)$', str(first_txt), re.S)
                if mm:
                    sp = soup.new_tag('span', attrs={'class': 'secnum'}); sp.string = mm.group(1)
                    first_txt.replace_with(mm.group(2))
                    h2.insert(0, sp); h2.insert(1, ' ')
                    h2['class'] = h2.get('class', []) + ['sec']

        # ---- figures ----
        for p in list(main.find_all('p')):
            if p.parent is None or not is_img_para(p):
                continue
            nxt = next_tag(p)
            cap = nxt if caption_em(nxt) is not None else None
            build_figure(soup, p, cap)

        # ---- review questions: question paragraphs and their A–E choices ----
        Q_RE = re.compile(r'^\s*\d+\.\s')
        O_RE = re.compile(r'^\s*[A-E]\.\s')
        paras = main.find_all('p')
        for p in paras:
            if not O_RE.match(p.get_text()):
                continue
            prev = p.find_previous_sibling()
            if prev is None or prev.name != 'p':
                continue
            if 'rq-opt' in prev.get('class', []) or Q_RE.match(prev.get_text()):
                p['class'] = p.get('class', []) + ['rq-opt']
                if Q_RE.match(prev.get_text()) and 'rq' not in prev.get('class', []):
                    prev['class'] = prev.get('class', []) + ['rq']

        # ---- callouts ----
        for c in main.select('div.callout'):
            tc = c.select_one('.callout-title-container')
            if tc is None:
                continue
            t = tc.get_text(' ', strip=True)
            is_az = 'callout-tip' in c.get('class', [])
            is_upd = 'callout-note' in c.get('class', [])
            tag, title = None, t
            mm = re.match(r'^(Update|' + re.escape(E['label']) + r')\s*:\s*(.+)$', t)
            if mm:
                tag = f'Updated · {ED}' if (mm.group(1) == 'Update' and ED) else ('Updated' if mm.group(1) == 'Update' else E['label'])
                title = mm.group(2)
            elif t in ('Update', E['label']):
                tag, title = (f'Updated · {ED}' if t == 'Update' and ED else t), ''
            elif is_az:
                tag = E['edition']
            elif is_upd:
                tag = 'Note'
            if tag:
                tc.clear()
                ct = soup.new_tag('div', attrs={'class': 'ctag'}); ct.string = tag
                tc.append(ct)
                if title:
                    h = soup.new_tag('div', attrs={'class': 'ctitle'}); h.string = title
                    tc.append(h)
            c['class'] = c.get('class', []) + (['az'] if is_az else ['upd'] if is_upd else [])

    # Accessibility: Quarto's collapsible callouts (answer keys) toggle on a <div>
    # that only responds to the mouse. Make each one a focusable button that
    # opens with Enter or Space, and keep aria-expanded in step.
    toggles = soup.select('div.callout-header[data-bs-toggle="collapse"]')
    for t in toggles:
        t['role'] = 'button'
        t['tabindex'] = '0'
        # the visible title names the button; Quarto's generic "Toggle callout" would hide it
        if t.get_text(strip=True) and t.has_attr('aria-label'):
            del t['aria-label']
    if toggles:
        js = soup.new_tag('script')
        js.string = ("document.querySelectorAll('div.callout-header[role=\"button\"]').forEach(function(h){"
                     "h.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();h.click();}});"
                     "var t=document.querySelector(h.getAttribute('data-bs-target'));"
                     "if(t){t.addEventListener('shown.bs.collapse',function(){h.setAttribute('aria-expanded','true');});"
                     "t.addEventListener('hidden.bs.collapse',function(){h.setAttribute('aria-expanded','false');});}});")
        body.append(js)

    # Accessibility: a "Skip to main content" link, the first stop for keyboard users,
    # so they don't have to tab through the whole sidebar on every page.
    main = soup.find('main', id='quarto-document-content')
    if main is not None and not soup.select_one('a.az-skip'):
        main['tabindex'] = '-1'
        skip = soup.new_tag('a', href='#quarto-document-content')
        skip['class'] = ['az-skip']
        skip.string = 'Skip to main content'
        body.insert(0, skip)

    body['class'] = body.get('class', []) + [MARK]
    out = str(soup)
    # light/dark toggle: on a first visit, follow the reader's system setting
    out = out.replace('const darkModeDefault = false;',
                      "const darkModeDefault = !!(window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);")
    open(path, 'w', encoding='utf-8').write(out)
    return True


if __name__ == '__main__':
    files = sys.argv[1:] or sorted(glob.glob(os.path.join(OUT, '*.html')))
    done = [f for f in files if style_page(f)]
    print(f'postrender: styled {len(done)} of {len(files)} pages')
