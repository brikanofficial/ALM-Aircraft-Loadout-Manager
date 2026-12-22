"""Expected read-back values for the layout V2 send (docs/layout/expected-readback.json)."""
import csv, json, sys
from pathlib import Path
from famref.round5 import live_after_round5
from famref.layout import V2, render_page, render_glossary, guidance_order
from famref.links import page_link, family_linker

root = Path('.')
live = live_after_round5(root)
wb = {r['n']: r for r in csv.DictReader(open('data/workbooks.tsv'), delimiter='\t')}

def plain(c):
    return c if not isinstance(c, dict) else c.get('markdown')

def rows_of(rendered, first, last):  # 1-based inclusive
    return [[plain(c) for c in r.cells] for r in rendered[first - 1:last]]

out = {}
for n, w in sorted(wb.items()):
    book = live.books[w['tab']]
    link = page_link(w)
    frag = json.load(open(f'data/fragments/fragments_{n}.json'))
    gl = render_glossary(book, V2, guidance_order(live.live, w['tab']), family_linker(w, frag, book))
    pages = list(book.pages.items())
    def first_gap(rows):
        r = render_page(rows, V2, link)
        for i, x in enumerate(r, 1):
            if x.kind == 'gap':
                return i, r
        return None, r
    sample = None
    for name, rows in pages:
        g, r = first_gap(rows)
        if g and 5 <= g <= 7:
            sample = (name, r); break
    if not sample:
        name, rows = pages[0]; sample = (name, render_page(rows, V2, link))
    entry = {'tab': w['tab'], 'glossary_A1_E10': rows_of(gl, 1, 10), 'glossary_rows': len(gl),
             'sample_page': sample[0], 'sample_rows_1_8': rows_of(sample[1], 1, 8),
             'page_link': f"[◀ Glossary]({link})"}
    N = len(gl)
    entry['glossary_last_rows'] = {str(i): ([plain(c) for c in gl[i - 1].cells] if i <= N else [None] * 5) for i in range(N - 1, N + 2)}
    f = next(Path('out/layout').glob(f'{n}.base*.json'))
    base = int(f.stem.split('.base')[1])
    entry['file'] = f.name
    entry['base'] = base
    entry['updates'] = len(json.loads(f.read_text(encoding='utf-8')))
    entry['expected_final_revision'] = base + entry['updates']
    if n == '09':
        entry['glossary_full'] = rows_of(gl, 1, N)
        entry['pages_full'] = {name: rows_of(render_page(rows, V2, link), 1, 10 ** 6) for name, rows in pages}
    if n in ('01', '02', '07'):
        bname, brows = max(pages, key=lambda kv: len(kv[1]))
        g, r = first_gap(brows)
        entry['biggest_page'] = bname
        entry['biggest_first_gap_row'] = g
        entry['biggest_rows_around_gap'] = {str(i): [plain(c) for c in r[i - 1].cells] for i in range(g - 1, g + 3)} if g else None
    out[n] = entry
OUTP = Path(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/review/expected-readback.json')
OUTP.write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
print({n: (e['sample_page'], e['glossary_rows'], e.get('biggest_page'), e.get('biggest_first_gap_row')) for n, e in out.items()})
