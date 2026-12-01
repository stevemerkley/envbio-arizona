"""Shared helpers for regional editions: find the regional "slots" in the book and replace them.

Slots in the .qmd source:
  - green boxes        ::: {.callout-tip slot="ch07-g03"}   (title line "## Arizona connection: …")
  - local summaries    ::: {.callout-tip slot="ch07-summary"}
  - Apply it locally   ::: {.callout-tip slot="ch07-apply"}
  - a local section    ## 7.6 Case Study: … {slot="ch07-s76"}   (up to the next numbered section)
  - local review questions, listed in regional/local_questions.json (chapter -> question numbers)
  - local notes        [Arizona sentence or paragraph]{slot="ch06-n01"}   (inside shared text or blue boxes)
  - photos             ![](images/…){fig-alt="…" slot="ch07-opener"}      (chapter openers, chNN-opener, and Arizona
                       photos in the shared text, chNN-pKK; the caption is the italic line after the image)
"""
import json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAPTERS = [f'ch{n:02d}' for n in range(1, 12)]
OPEN_RE = re.compile(r'^:::\s*\{\.callout-tip slot="([^"]+)"\}\s*$')
FENCE_OPEN = re.compile(r'^:::+\s*(\{|\w)')
FENCE_CLOSE = re.compile(r'^:::+\s*$')
NOTE_RE = re.compile(r'\[((?:[^\[\]]|\[[^\[\]]*\])*)\]\{slot="(ch\d\d-n\d\d)"\}')
PHOTO_RE = re.compile(r'^!\[[^\]]*\]\(([^)]+)\)\{([^}]*)\bslot="(ch\d\d-(?:opener|p\d\d))"\}\s*$')
Q_RE = re.compile(r'^(\d+)\\\.\s+(.*)$')
OPT_RE = re.compile(r'^([A-E])\\\.\s+(.*)$')


def read(path):
    return open(path, encoding='utf-8').read()


def local_questions(root=ROOT):
    return json.load(open(os.path.join(root, 'regional', 'local_questions.json'), encoding='utf-8'))


def first_added(ch):
    """Number of the first Arizona Edition question in a chapter (Fisher's come before it)."""
    return 6 if ch == 'ch08' else 11


# ---------------------------------------------------------------- parsing
def box_spans(lines):
    """[(slot, start, end)] for slot callouts; end is the index of the closing ':::' line."""
    out, i = [], 0
    while i < len(lines):
        m = OPEN_RE.match(lines[i])
        if m:
            depth, j = 1, i + 1
            while j < len(lines):
                if FENCE_CLOSE.match(lines[j]):
                    depth -= 1
                    if depth == 0: break
                elif FENCE_OPEN.match(lines[j]):
                    depth += 1
                j += 1
            out.append((m.group(1), i, j)); i = j
        i += 1
    return out


def note_spans(lines):
    """[(slot, line index, match)] for inline note slots."""
    return [(m.group(2), i, m) for i, l in enumerate(lines) for m in NOTE_RE.finditer(l)]


def photo_slots(lines):
    """[(slot, image line index, caption line index or None, image path, alt text)]."""
    out = []
    for i, l in enumerate(lines):
        m = PHOTO_RE.match(l)
        if m:
            cap = next((j for j in range(i + 1, min(i + 4, len(lines))) if lines[j].strip()), None)
            if cap is not None and not lines[cap].startswith('*'):
                cap = None
            alt = re.search(r'fig-alt="([^"]*)"', m.group(2))
            out.append((m.group(3), i, cap, m.group(1), alt.group(1) if alt else ''))
    return out


def caption_parts(text):
    """('Figure 3. ' or '', caption text, credit) from an italic caption line."""
    t = text.strip()
    if t.startswith('*') and t.endswith('*'):
        t = t[1:-1]
    m = re.match(r'^(Figure\s+\d+[a-z]?\.\s*)', t)
    label = m.group(1) if m else ''
    t = t[len(label):]
    c = re.search(r'\s*(\((?:credit|OpenStax|Photo|photo)[^()]*(?:\([^()]*\)[^()]*)*\))\s*$', t)
    credit = c.group(1) if c else ''
    if c:
        t = t[:c.start()]
    return label, t.strip(), credit


def section_span(lines, slot):
    for i, l in enumerate(lines):
        if f'{{slot="{slot}"}}' in l:
            m = re.match(r'^## (\d+)\.(\d+)\s', l)
            ch, sec = m.group(1), int(m.group(2))
            for j in range(i + 1, len(lines)):
                if re.match(rf'^## {ch}\.{sec + 1}\s', lines[j]):
                    return i, j
            return i, len(lines)
    return None


def split_box(body_lines):
    """Title, body text and sources from the lines inside a callout."""
    title, rest = '', list(body_lines)
    if rest and rest[0].startswith('## '):
        title = rest.pop(0)[3:].strip()
    sources = ''
    txt = '\n'.join(rest).strip()
    m = re.search(r'\n*\*Sources?:\s*(.*?)\*\s*$', txt, re.S)
    if m:
        sources = m.group(1).strip(); txt = txt[:m.start()].rstrip()
    return title, txt, sources


def questions(lines):
    """{number: (start, end, stem, [options])} for numbered review questions (after '### Review Questions')."""
    start = next((i for i, l in enumerate(lines) if re.match(r'^(#{3,4} Review Questions|\*\*Review Questions\*\*)\s*$', l)), None)
    if start is None: return {}
    qs, cur = {}, None
    for i in range(start + 1, len(lines)):
        l = lines[i]
        if l.startswith('## ') or l.startswith(':::') or l.startswith('*Answers') or l.startswith('#### '):
            break
        m = Q_RE.match(l)
        if m and not OPT_RE.match(l):
            cur = int(m.group(1)); qs[cur] = [i, i + 1, m.group(2), []]
        elif cur is not None:
            mo = OPT_RE.match(l)
            if mo: qs[cur][3].append(mo.group(2)); qs[cur][1] = i + 1
    return {k: tuple(v) for k, v in qs.items()}


def answer_key(lines, ch):
    """(line index, {number: letter}) for the Arizona Edition answer key line."""
    lo = first_added(ch)
    for i, l in enumerate(lines):
        pairs = re.findall(r'(\d+)\\?\.\s+([A-E])\b', l)
        nums = [int(n) for n, _ in pairs]
        if len(pairs) >= 3 and min(nums) >= lo and ('Fisher' not in l):
            return i, {int(n): a for n, a in pairs}
    return None, {}


def chapter_title(lines):
    m = re.match(r'^# Chapter \d+:\s*(.+)$', lines[0])
    return m.group(1).strip() if m else ''


def section_of(lines, idx):
    for j in range(idx, -1, -1):
        m = re.match(r'^## (\d+\.\d+)\s', lines[j])
        if m: return m.group(1)
    return ''


# ---------------------------------------------------------------- slots for the builder page
def collect_slots(root=ROOT):
    lq = local_questions(root)
    chapters = []
    for ch in CHAPTERS:
        lines = read(os.path.join(root, f'{ch}.qmd')).split('\n')
        slots = []
        for slot, a, b in box_spans(lines):
            title, body, sources = split_box(lines[a + 1:b])
            kind = 'apply' if slot.endswith('-apply') else 'summary' if slot.endswith('-summary') else 'box'
            title = re.sub(r'^Arizona connection:\s*', '', title)
            slots.append({'id': slot, 'kind': kind, 'section': section_of(lines, a), 'pos': a,
                          'model': {'title': title, 'body': body, 'sources': sources}})
        for i, l in enumerate(lines):
            m = re.search(r'\{slot="([^"]+)"\}', l)
            if m and l.startswith('## '):
                a, b = section_span(lines, m.group(1))
                head = re.sub(r'\s*\{slot=.*$', '', l[3:])
                sec, _, title = head.partition(' ')
                paras = [p.strip() for p in '\n'.join(lines[a + 1:b]).split('\n\n') if p.strip() and not p.strip().startswith(('!', ':::', '*', '#'))]
                slots.append({'id': m.group(1), 'kind': 'section', 'section': sec, 'pos': a,
                              'model': {'title': title.replace('Case Study: ', ''), 'body': paras[0] if paras else '', 'sources': '',
                                        'note': 'This whole section is local to Arizona. Write your own case study, or leave it blank to leave it out.'}})
        for slot, i, m in note_spans(lines):
            slots.append({'id': slot, 'kind': 'note', 'section': section_of(lines, i), 'pos': i + m.start() / 10000,
                          'model': {'body': m.group(1).strip()}})
        for slot, i, cap, img, alt in photo_slots(lines):
            label, text, credit = caption_parts(lines[cap]) if cap is not None else ('', '', '')
            slots.append({'id': slot, 'kind': 'opener' if slot.endswith('-opener') else 'photo',
                          'section': section_of(lines, i) or str(int(ch[2:])), 'pos': i,
                          'model': {'image': img, 'alt': alt, 'caption': text, 'credit': credit, 'label': label.strip()}})
        qs = questions(lines); _, key = answer_key(lines, ch)
        for n in lq.get(ch, []):
            if n in qs:
                a, b, stem, opts = qs[n]
                msec = re.match(r'\(Section ([\d.]+)\)\s*', stem)
                slots.append({'id': f'{ch}-q{n}', 'kind': 'question', 'section': msec.group(1) if msec else '', 'pos': a,
                              'model': {'stem': stem[msec.end():] if msec else stem, 'options': opts, 'answer': key.get(n, '')}})
        slots.sort(key=lambda s: s['pos'])
        for s in slots: s.pop('pos')
        chapters.append({'id': ch, 'number': int(ch[2:]), 'title': chapter_title(lines), 'slots': slots})
    return chapters
