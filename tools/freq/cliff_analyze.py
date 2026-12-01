import json, csv, glob, re, sys, unicodedata, collections, subprocess, stanza
S, ROOT = sys.argv[1], '/Users/talkverse/talkverse/hi'
sys.path.insert(0, ROOT + '/tools')
from rd_hi import convert as rd
exec(open(S + '/nlpscripts/lemmatize_split.py', encoding='utf-8').read().split("nlp = stanza")[0].split("src, out, md")[0])  # imports
src = open(S + '/nlpscripts/lemmatize_split.py', encoding='utf-8').read()
ns = {}; exec(src[src.index("P = {"):src.index("nlp = stanza")], ns); SPLIT = ns['SPLIT']
def norm(s):
    s = unicodedata.normalize('NFD', unicodedata.normalize('NFC', s)).replace('़', '')
    return unicodedata.normalize('NFC', s).replace('ँ', 'ं').replace('‌', '').replace('‍', '')
KEY = re.compile(r'[^ऀ-ॣ०-ॿ]')
L = json.load(open(S + '/corpus_hi/final_lemmas4.json', encoding='utf-8'))['L']
with open(ROOT + '/data/freq/hi_lemma_freq.csv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f); w.writerow(['word', 'freq']); w.writerows(L)
lv = json.loads(subprocess.run(['python3', '/Users/talkverse/talkverse/vi/tools/freq/cliff_levels.py', ROOT + '/data/freq/hi_lemma_freq.csv', '--json'], capture_output=True, text=True).stdout)
rank = {w: i for i, (w, c) in enumerate(L, 1)}
ends = [x['to'] for x in lv]
def band(r):
    for i, e in enumerate(ends):
        if r <= e: return i
    return 6
nlp = stanza.Pipeline('hi', processors='tokenize,pos,lemma', tokenize_no_ssplit=True, verbose=False, model_dir=S + '/stanza_models', use_gpu=False)
lines = []
for p in sorted(glob.glob(ROOT + '/assets/data/dialogues/R[0-4]/*/*.json')):
    d = json.load(open(p, encoding='utf-8'))
    for t in d['turns']:
        s = re.sub(r'\([^)]*\)', ' ', t['tl']); s = re.sub(r'\{[a-z_]+\}', ' ', s)
        s = ' '.join(norm(s).replace('।', ' ').replace('॥', ' ').split())
        if re.search(r'[ऀ-ॿ]', s): lines.append((d['id'], d['region'], s))
doc = nlp('\n\n'.join(x[2] for x in lines))
assert len(doc.sentences) == len(lines)
tok = []  # per line: list of bands
seen = collections.defaultdict(set); unk = collections.Counter()
for (did, reg, s), sent in zip(lines, doc.sentences):
    bs = []
    for w in sent.words:
        if not any('ऀ' <= ch <= 'ॿ' for ch in w.text): continue
        t = w.text.replace('ँ', 'ं')
        lem = list(SPLIT[t]) if t in SPLIT else [w.lemma or w.text]
        for l in lem:
            k = KEY.sub('', l); r = rank.get(k)
            if r is None:  # 기본형이 표에 없으면 표면형으로 한 번 더
                k2 = KEY.sub('', t); r = rank.get(k2); k = k2 if r else k
            b = band(r) if r else 6
            bs.append(b)
            if b < 6: seen[b].add(k)
            else: unk[k] += 1
    tok.append((reg, bs))
def cov(sel):
    out = []
    T = [bs for reg, bs in tok if sel(reg) and bs]
    n = sum(len(b) for b in T)
    for i in range(6):
        out.append({'tok': round(sum(sum(1 for x in b if x <= i) for b in T) / n * 100, 1), 'line': round(sum(1 for b in T if all(x <= i for x in b)) / len(T) * 100, 1)})
    return {'tokens': n, 'lines': len(T), 'cum': out}
cur = {r['word']: r for r in csv.DictReader(open(ROOT + '/assets/data/freq/hi_words.csv', encoding='utf-8-sig'))}
words, prev = [], 0
for i, x in enumerate(lv):
    ws = []
    for r in range(x['from'], x['to'] + 1):
        w, c = L[r - 1]; a = cur.get(w)
        ws.append([r, w, (a['reading'] if a else rd(w)), (a['ko'] if a else ''), c, 1 if w in seen[i] else 0])
    words.append(ws)
    x['held'] = round(len(seen[i]) / x['words'] * 100, 1); x['heldN'] = len(seen[i]); x['noGloss'] = sum(1 for z in ws if not z[3])
tot = sum(c for _, c in L)
curve = lambda start: [[i + 1 - start, round(s, 3)] for i, s in __import__('itertools').islice(enumerate(__import__('itertools').accumulate(c / sum(c for _, c in L[start:]) * 100 for _, c in L[start:]), start), 0, 3200)]
out = {'total': tot, 'types': len(L), 'levels': lv, 'ends': ends,
       'cov': {'all': cov(lambda r: True), **{r: cov(lambda x, r=r: x == r) for r in ['R0', 'R1', 'R2', 'R3', 'R4']}},
       'dialogues': len({x[0] for x in lines}), 'unkTop': unk.most_common(40), 'unkTypes': len(unk),
       'curves': {'all': curve(0), 'noL0': curve(ends[1]), 'noL01': curve(ends[2])}, 'words': words}
json.dump(out, open(S + '/cliff_hi.json', 'w', encoding='utf-8'), ensure_ascii=False)
for x in lv: print(x)
print(out['cov']['all']); print({k: [c['tok'] for c in v['cum']] for k, v in out['cov'].items()}); print('unk', out['unkTypes'], out['unkTop'][:25])
