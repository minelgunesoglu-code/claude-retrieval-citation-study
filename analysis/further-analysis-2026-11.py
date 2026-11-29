"""Read-only recount of the further-analysis figures for the Claude retrieval and citation study.
Usage: python3 -I analysis/further-analysis-2026-11.py /path/to/claude-retrieval-citation-study
"""
import json, glob, re, sys, csv, collections as C, statistics as st, datetime as dt
from urllib.parse import urlparse

ROOT = sys.argv[1].rstrip('/') + '/data/'
runs = [json.load(open(f)) for f in sorted(glob.glob(ROOT + 'raw/r*/q*.json'))]
print('runs', len(runs))

# result slots: one per distinct URL per run
slots = []
for r in runs:
    cited = {c['url'] for c in r['cited']}
    seen = set()
    for x in r['retrieved']:
        if x['url'] in seen:
            continue
        seen.add(x['url'])
        slots.append(dict(r=r, u=x['url'], t=(x.get('title') or '').lower(), pa=x.get('page_age'), c=x['url'] in cited))
print('results (url per run)', len(slots), 'distinct urls', len({s['u'] for s in slots}))
print('cited results', sum(s['c'] for s in slots), round(100 * sum(s['c'] for s in slots) / len(slots), 1))

def fmt(s, order='writer'):
    path = urlparse(s['u']).path.lower().rstrip('/'); t = s['t']
    if path == '': return 'homepage'
    if order == 'writer':
        if re.search(r'(^|[-/])(best|top)[-/]', path) or re.search(r'\b(best|top \d+|top)\b', t): return 'list'
        if re.search(r'alternative|competitor', path + t): return 'alternatives'
        if re.search(r'(-vs-|/vs/|-versus-)', path) or ' vs' in t: return 'vs'
        if re.search(r'review', path + t): return 'review'
        if re.search(r'pricing', path): return 'pricing'
        return 'other'
    if order == 'vsfirst':
        if re.search(r'(-vs-|/vs/|-versus-|\bvs\b)', path) or re.search(r'\bvs\.?\b|versus', t): return 'vs'
        if re.search(r'alternative|competitor', path + t): return 'alternatives'
        if re.search(r'(^|[-/])(best|top)[-/]', path) or re.search(r'\b(best|top \d+|top)\b', t): return 'list'
        if re.search(r'pricing|price|cost', path + t): return 'pricing'
        return 'other'
    if order == 'urlonly':
        p = urlparse(s['u']).path.lower()
        if re.search(r'(-vs-|/vs/|-versus-)', p): return 'vs'
        if re.search(r'alternative|competitor', p): return 'alternatives'
        if re.search(r'(best|top)', p): return 'list'
        if 'pricing' in p: return 'pricing'
        return 'other'

for order in ('writer', 'vsfirst', 'urlonly'):
    cnt = C.Counter(fmt(s, order) for s in slots)
    print('rule', order)
    for k, n in cnt.most_common():
        c = sum(s['c'] for s in slots if fmt(s, order) == k)
        print(f'  {k}: {n} ({100*n/len(slots):.1f}%) cited {c} ({100*c/n:.1f}%)')
    print('  list+vs+alternatives', sum(cnt[k] for k in ('list', 'vs', 'alternatives')))

# searches
sr = [r for r in runs if r['searched']]
ss = [(r, s) for r in sr for s in r['searched']]
print('searching runs', len(sr), 'searches', len(ss), 'runs by search count', dict(C.Counter(len(r['searched']) for r in sr)))
print('verbatim', sum(s.strip().lower() == r['query'].strip().lower() for r, s in ss))
sy = lambda s: re.sub(r'\s*\b20\d\d\b\s*', ' ', s).strip().lower()
print('query plus year only', sum(sy(s) == r['query'].strip().lower() for r, s in ss))
print('runs with 2026 in a search', sum(any('2026' in s for s in r['searched']) for r in sr))
for w in ('comparison', 'pricing', 'features'):
    n = sum(bool(re.search(r'\b' + w + r'\b', s.lower())) for r, s in ss)
    inq = sum(bool(re.search(r'\b' + w + r'\b', r['query'].lower())) for r, s in ss)
    print(w, 'in searches', n, 'of which query already had the word', inq)
print('titles with 2026', sum('2026' in s['t'] for s in slots), round(100 * sum('2026' in s['t'] for s in slots) / len(slots), 1))

# page age
COL = dt.date(2026, 9, 7)
def age(p):
    if not p: return None
    m = re.match(r'(\d+|an?|one)\s+(minute|hour|day|week|month|year)s?\s+ago', p.strip(), re.I)
    if m:
        n = 1 if m.group(1).lower() in ('a', 'an', 'one') else int(m.group(1))
        return n * {'minute': 0, 'hour': 0, 'day': 1, 'week': 7, 'month': 30, 'year': 365}[m.group(2).lower()]
    for f in ('%B %d, %Y', '%b %d, %Y', '%Y-%m-%d', '%d %B %Y'):
        try: return (COL - dt.datetime.strptime(p.strip(), f).date()).days
        except Exception: pass
    return 'X'
for s in slots: s['a'] = age(s['pa'])
print('unparsed', sum(s['a'] == 'X' for s in slots))
for nm, lo, hi in [('0-30', 0, 30), ('31-90', 31, 90), ('91-180', 91, 180), ('181-365', 181, 365), ('>365', 366, 10**6)]:
    b = [s for s in slots if isinstance(s['a'], int) and lo <= s['a'] <= hi]
    print('age', nm, len(b), round(100 * sum(s['c'] for s in b) / len(b), 1))
nd = [s for s in slots if s['a'] is None]
print('no age', len(nd), round(100 * sum(s['c'] for s in nd) / len(nd), 1))
dated = [s for s in slots if isinstance(s['a'], int)]
print('dated', len(dated), 'le90', sum(s['a'] <= 90 for s in dated), round(100 * sum(s['a'] <= 90 for s in dated) / len(dated), 1))
print('median age cited', st.median(s['a'] for s in dated if s['c']), 'uncited', st.median(s['a'] for s in dated if not s['c']))

# own-site pages for named brands
br = list(csv.DictReader(open(ROOT + 'brand-retrieval.csv')))
urls = list(csv.DictReader(open(ROOT + 'urls.csv')))
print('run-brand pairs', len(br), 'own site retrieved', sum(b['brand_site_retrieved'] == '1' for b in br))
kinds = C.Counter(); cited = 0
for b in br:
    if b['brand_site_retrieved'] != '1': continue
    doms = b['brand_domains'].split(';')
    us = [u for u in urls if u['run'] == b['run'] and u['qid'] == b['qid'] and any(u['domain'] == d or u['domain'].endswith('.' + d) for d in doms)]
    s = ' '.join(u['url'].lower() for u in us)
    k = 'comparison' if ('-vs-' in s or 'compare-helpdesks' in s) else 'alternatives' if 'alternatives' in s else 'pricing' if ('pricing' in s or 'cost' in s) else 'other'
    kinds[k] += 1; cited += any(u['cited'] == '1' for u in us)
    if any(urlparse(u['url']).path.strip('/') == '' for u in us): kinds['homepage'] += 1
print('own-site page kinds', dict(kinds), 'own page cited in', cited, 'of', sum(b['brand_site_retrieved'] == '1' for b in br))

# citations
ct = [c for r in runs for c in r['cited']]
L = [len(c['cited_text']) for c in ct]
cap = [c for c in ct if len(c['cited_text']) == 153 and c['cited_text'].endswith('...')]
comp = [c for c in ct if not c['cited_text'].rstrip().endswith('...')]
print('citations', len(ct), 'at cap (150 chars + ...)', len(cap), 'ending in ... any length', sum(c['cited_text'].rstrip().endswith('...') for c in ct),
      'complete', len(comp), 'median complete', st.median(len(c['cited_text']) for c in comp))

# domain level relation (runs.csv)
rr = list(csv.DictReader(open(ROOT + 'runs.csv')))
sr_ = [r for r in rr if int(r['retrieved_domains']) > 0]
print('searching runs in runs.csv', len(sr_), 'mean per-run ratio', round(100 * st.mean(int(r['cited_domains']) / int(r['retrieved_domains']) for r in sr_), 1),
      'pooled', round(100 * sum(int(r['cited_domains']) for r in sr_) / sum(int(r['retrieved_domains']) for r in sr_), 1))

# extra counts
print('results with a single path segment', sum(len([p for p in urlparse(s['u']).path.split('/') if p]) == 1 for s in slots))
print('search strings containing 2026', sum('2026' in s for r, s in ss))
old = [s for s in slots if isinstance(s['a'], int) and s['a'] > 365]
print('over a year: results', len(old), 'distinct urls', len({s['u'] for s in old}), 'distinct queries', len({s['r']['qid'] for s in old}))
print('citations ending in an ellipsis below the cap', sum(c['cited_text'].rstrip().endswith('...') and len(c['cited_text']) != 153 for c in ct))
