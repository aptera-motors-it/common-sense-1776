"""Build index.html: a parallel-text edition of Common Sense.
Modern English (left) aligned paragraph-by-paragraph with the 1776 original (right)."""
import html as htmllib
import json, re

# ---------------- parse original ----------------
raw = open('original.txt', encoding='utf-8').read()
start = raw.index('INTRODUCTION.')
end = raw.index("Transcriber's Notes")
body = raw[start:end]

ORIG_HEADS = [
    ('intro', 'INTRODUCTION.'),
    ('part1', 'OF THE ORIGIN AND DESIGN OF GOVERNMENT IN GENERAL,\nWITH CONCISE REMARKS ON THE ENGLISH CONSTITUTION.'),
    ('part2', 'OF MONARCHY AND HEREDITARY SUCCESSION.'),
    ('part3', 'THOUGHTS ON THE PRESENT STATE OF AMERICAN AFFAIRS.'),
    ('part4', 'OF THE PRESENT ABILITY OF AMERICA,\nWITH SOME MISCELLANEOUS REFLEXIONS.'),
    ('appendix', 'APPENDIX.'),
    ('quakers', 'To the Representatives of the Religious Society of the People called\nQuakers,'),
    ('finis', 'F  I  N  I  S.'),
    ('quotes', 'On Common Sense'),
]
pos = [(body.index(h), k, h) for k, h in ORIG_HEADS]
pos.sort()
orig, orig_raw = {}, {}
for (a, k, h), (b, _, _) in zip(pos, pos[1:] + [(len(body), '', '')]):
    seg = body[a + len(h):b]
    blocks = [p for p in re.split(r'\n\s*\n', seg) if p.strip()]
    orig[k] = [re.sub(r'\s+', ' ', p).strip() for p in blocks]
    orig_raw[k] = [p.strip('\n') for p in blocks]

# ---------------- parse modern ----------------
md = open('modern.md', encoding='utf-8').read()
MOD_HEADS = [
    ('## INTRODUCTION', 'intro'),
    ('## I. OF THE ORIGIN AND DESIGN', 'part1'),
    ('## II. OF MONARCHY', 'part2'),
    ('## III. THOUGHTS ON THE PRESENT STATE', 'part3'),
    ('## IV. OF THE PRESENT ABILITY', 'part4'),
    ('## APPENDIX', 'appendix'),
    ('## TO THE REPRESENTATIVES', 'quakers'),
    ('# F I N I S', 'finis'),
    ('## On Common Sense', 'quotes'),
]
mpos = sorted((md.index(h), h, k) for h, k in MOD_HEADS)
modern = {}
for (i, h, k), nxt in zip(mpos, mpos[1:] + [(len(md), '', '')]):
    seg = md[i:nxt[0]].split('\n', 1)[1]
    modern[k] = [b.rstrip() for b in re.split(r'\n\s*\n', seg) if b.strip() and b.strip() != '---']

# ---------------- alignment: rows of (orig_count, modern_count) ----------------
SPEC = {
    'intro':    [(1, 1)] * 8,
    'part1':    [(1, 1)] * 26,
    'part2':    [(1, 1)] * 8 + [(1, 3)] + [(1, 1)] * 15,
    'part3':    [(1, 1)] * 31 + [(1, 2)] + [(1, 1)] * 15 + [(2, 1)] + [(1, 1)] * 6,
    'part4':    [(1, 1)] * 36,
    'appendix': [(1, 1)] * 24,
    'quakers':  [(1, 1)] * 7 + [(2, 1)] + [(1, 1)] * 3 + [(1, 2)] + [(1, 1)] * 6,
}
for k, spec in SPEC.items():
    assert sum(a for a, b in spec) == len(orig[k]), f'{k}: orig {sum(a for a,b in spec)} != {len(orig[k])}'
    assert sum(b for a, b in spec) == len(modern[k]), f'{k}: modern {sum(b for a,b in spec)} != {len(modern[k])}'

# original paragraphs that are really tables -> render <pre>
ORIG_TABLES = {('part4', 8), ('part4', 10)}

# ---------------- markdown-lite -> html ----------------
def inline(s):
    s = htmllib.escape(s, quote=False)
    s = s.replace(r'\*', '&#42;')
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s, flags=re.S)
    s = re.sub(r'\*(.+?)\*', r'<em>\1</em>', s, flags=re.S)
    return s

def md_block(b):
    lines = b.split('\n')
    if lines[0].lstrip().startswith('|'):          # table
        rows = [l.strip().strip('|').split('|') for l in lines if l.strip().startswith('|')]
        rows = [r for r in rows if not all(re.fullmatch(r'\s*:?-+:?\s*', c) for c in r)]
        head, *rest = rows
        out = ['<table><thead><tr>' + ''.join(f'<th>{inline(c.strip())}</th>' for c in head) + '</tr></thead><tbody>']
        for r in rest:
            out.append('<tr>' + ''.join(f'<td>{inline(c.strip())}</td>' for c in r) + '</tr>')
        out.append('</tbody></table>')
        return ''.join(out)
    if lines[0].lstrip().startswith('>'):          # blockquote
        inner = ' '.join(l.lstrip('> ').strip() for l in lines)
        return f'<blockquote>{inline(inner)}</blockquote>'
    text = ' '.join(l.strip() for l in lines)
    cls = ' class="fn"' if text.startswith(r'*\*') else ''
    return f'<p{cls}>{inline(text)}</p>'

def orig_block(sec, idx):
    if (sec, idx) in ORIG_TABLES:
        return f'<pre class="otable">{htmllib.escape(orig_raw[sec][idx])}</pre>'
    t = htmllib.escape(orig[sec][idx], quote=False)
    return f'<p>{t}</p>'

# ---------------- assemble rows ----------------
SECTION_META = [
    ('intro',    '',     'Introduction', 'INTRODUCTION.'),
    ('part1',    'I',    'Of the Origin and Design of Government in General, with Concise Remarks on the English Constitution',
                 'OF THE ORIGIN AND DESIGN OF GOVERNMENT IN GENERAL, WITH CONCISE REMARKS ON THE ENGLISH CONSTITUTION.'),
    ('part2',    'II',   'Of Monarchy and Hereditary Succession', 'OF MONARCHY AND HEREDITARY SUCCESSION.'),
    ('part3',    'III',  'Thoughts on the Present State of American Affairs', 'THOUGHTS ON THE PRESENT STATE OF AMERICAN AFFAIRS.'),
    ('part4',    'IV',   'Of the Present Ability of America, with Some Miscellaneous Reflections',
                 'OF THE PRESENT ABILITY OF AMERICA, WITH SOME MISCELLANEOUS REFLEXIONS.'),
    ('appendix', '',     'Appendix', 'APPENDIX.'),
    ('quakers',  '',     'To the Representatives of the Religious Society of the People Called Quakers',
                 'TO THE REPRESENTATIVES OF THE RELIGIOUS SOCIETY OF THE PEOPLE CALLED QUAKERS'),
]

FLOURISH = '''<div class="flourish reveal" aria-hidden="true"><svg viewBox="0 0 400 40" fill="none">
<path class="fl-path" d="M10 20 C 60 4, 110 36, 160 20 S 240 4, 200 20 S 290 36, 340 20 S 385 12, 390 20" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>
<circle class="fl-dot" cx="200" cy="20" r="2.6" fill="currentColor"/></svg></div>'''

parts = []
for sec, roman, mtitle, otitle in SECTION_META:
    num = f'<span class="roman">{roman}</span>' if roman else ''
    parts.append(f'''<section id="{sec}" class="section">
<header class="sec-head reveal">{num}<h2 class="m-title">{htmllib.escape(mtitle)}</h2>
<p class="o-title">{htmllib.escape(otitle)}</p></header>{FLOURISH}''')
    oi = mi = 0
    for r, (oc, mc) in enumerate(SPEC[sec]):
        mcells = ''.join(md_block(modern[sec][mi + j]) for j in range(mc))
        ocells = ''.join(orig_block(sec, oi + j) for j in range(oc))
        first = ' first' if r == 0 else ''
        parts.append(f'''<div class="row reveal{first}">
<div class="cell m">{mcells}</div>
<div class="cell o">{ocells}</div>
</div>''')
        oi += oc; mi += mc
    parts.append('</section>')

rows_html = '\n'.join(parts)

# closing quotes (transcriber's addition, same in both texts) - full width
quote_cards = []
for b in modern['quotes']:
    m = re.match(r'>\s*[“"](.+)[”"]\s*\n>\s*[—–-]+\s*\*\*(.+?)\*\*', b.strip(), flags=re.S)
    if m:
        q, who = m.group(1), m.group(2)
        q = ' '.join(l.lstrip('> ').strip() for l in q.split('\n'))
        quote_cards.append(f'<figure class="qcard reveal"><blockquote>{inline(q)}</blockquote><figcaption>{inline(who)}</figcaption></figure>')
quotes_html = '\n'.join(quote_cards)

# 13 stars for the hero ring
stars = []
for i in range(13):
    stars.append(f'<g transform="rotate({i * 360 / 13:.3f}) translate(0,-150)">'
                 f'<path class="star" style="animation-delay:{i * 0.55:.2f}s" '
                 f'd="M0,-9 L2.6,-2.8 9,-2.8 4,1.1 6.2,7.3 0,3.6 -6.2,7.3 -4,1.1 -9,-2.8 -2.6,-2.8 Z"/></g>')
stars_svg = ''.join(stars)

TEMPLATE = open('template.html', encoding='utf-8').read()
out = (TEMPLATE
       .replace('__ROWS__', rows_html)
       .replace('__QUOTES__', quotes_html)
       .replace('__STARS__', stars_svg))
open('index.html', 'w', encoding='utf-8').write(out)
n_rows = sum(len(v) for v in SPEC.values())
print(f'index.html written: {n_rows} aligned rows, {len(out)//1024} KB')
