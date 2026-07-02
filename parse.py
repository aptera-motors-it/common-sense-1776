"""Parse the original Gutenberg text and the modern markdown into
section -> paragraph lists, then report counts for alignment tuning."""
import json, re, sys

# ---------- original ----------
raw = open('original.txt', encoding='utf-8').read()
start = raw.index('INTRODUCTION.')
end = raw.index('Transcriber’s Notes') if 'Transcriber’s Notes' in raw else raw.index("Transcriber's Notes")
body = raw[start:end]

ORIG_HEADS = [
    'INTRODUCTION.',
    'OF THE ORIGIN AND DESIGN OF GOVERNMENT IN GENERAL,\nWITH CONCISE REMARKS ON THE ENGLISH CONSTITUTION.',
    'OF MONARCHY AND HEREDITARY SUCCESSION.',
    'THOUGHTS ON THE PRESENT STATE OF AMERICAN AFFAIRS.',
    'OF THE PRESENT ABILITY OF AMERICA,\nWITH SOME MISCELLANEOUS REFLEXIONS.',
    'APPENDIX.',
    'To the Representatives of the Religious Society of the People called\nQuakers,',
    'F  I  N  I  S.',
    'On Common Sense',
]
KEYS = ['intro', 'part1', 'part2', 'part3', 'part4', 'appendix', 'quakers', 'finis', 'quotes']

positions = []
for h in ORIG_HEADS:
    i = body.index(h)
    positions.append(i)
positions.append(len(body))

orig = {}
for k, h, a, b in zip(KEYS, ORIG_HEADS, positions, positions[1:]):
    seg = body[a + len(h):b]
    paras = [re.sub(r'\s+', ' ', p).strip() for p in re.split(r'\n\s*\n', seg) if p.strip()]
    orig[k] = paras

# ---------- modern ----------
md = open('modern.md', encoding='utf-8').read()
MOD_HEADS = {
    '## INTRODUCTION': 'intro',
    '## I. OF THE ORIGIN AND DESIGN': 'part1',
    '## II. OF MONARCHY': 'part2',
    '## III. THOUGHTS ON THE PRESENT STATE': 'part3',
    '## IV. OF THE PRESENT ABILITY': 'part4',
    '## APPENDIX': 'appendix',
    '## TO THE REPRESENTATIVES': 'quakers',
    '# F I N I S': 'finis',
    '## On Common Sense': 'quotes',
}
# find positions
mpos = []
for h, k in MOD_HEADS.items():
    i = md.index(h)
    mpos.append((i, h, k))
mpos.sort()
modern = {}
for (i, h, k), nxt in zip(mpos, mpos[1:] + [(len(md), '', '')]):
    seg = md[i:nxt[0]]
    seg = seg.split('\n', 1)[1] if '\n' in seg else ''
    # drop the italic subtitle line for quakers (keep it, actually - handle later)
    blocks = [b.rstrip() for b in re.split(r'\n\s*\n', seg) if b.strip() and b.strip() != '---']
    modern[k] = blocks

report = {}
for k in KEYS:
    report[k] = {'orig': len(orig.get(k, [])), 'modern': len(modern.get(k, []))}
print(json.dumps(report, indent=1))

json.dump({'orig': orig, 'modern': modern}, open('parsed.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if len(sys.argv) > 1 and sys.argv[1] == 'detail':
    k = sys.argv[2]
    print('--- ORIGINAL', k)
    for i, p in enumerate(orig[k]):
        print(f'{i:3d} O| {p[:90]}')
    print('--- MODERN', k)
    for i, p in enumerate(modern[k]):
        print(f'{i:3d} M| {p[:90].replace(chr(10), " / ")}')
