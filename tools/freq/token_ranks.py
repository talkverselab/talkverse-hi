#!/usr/bin/env python3
"""회화 66편과 L0 문장의 낱말별 빈도 순위를 잰다(빈도표를 만든 것과 같은 분석기·같은 나눔 규칙).
  <stanza 가 깔린 python> tools/freq/token_ranks.py <stanza 모델 폴더>
  → data/freq/dialogue_token_ranks.json  [[편 id, 턴, [순위…]]…]   · data/freq/l0_token_ranks.json  [[문장 id, [순위…]]…]   (0 = 표에 없음)
회화나 L0 문장이 바뀌면 다시 돌린다. 진행률 페이지(tools/review/progress_hi.py)가 이 두 파일을 읽는다."""
import csv, glob, json, re, sys, unicodedata
import stanza
src = open('tools/freq/lemmatize_split.py', encoding='utf-8').read(); ns = {}
exec(src[src.index("P = {"):src.index("nlp = stanza")], ns); SPLIT = ns['SPLIT']
def norm(s):
    s = unicodedata.normalize('NFD', unicodedata.normalize('NFC', s)).replace('़', '')
    return unicodedata.normalize('NFC', s).replace('ँ', 'ं').replace('‌', '').replace('‍', '')
KEY = re.compile('[^ऀ-ॣ०-ॿ]')
rank = {r['word']: i for i, r in enumerate(csv.DictReader(open('data/freq/hi_lemma_freq.csv', encoding='utf-8')), 1)}
md = sys.argv[1]
stanza.download('hi', processors='tokenize,pos,lemma', verbose=False, model_dir=md)
nlp = stanza.Pipeline('hi', processors='tokenize,pos,lemma', tokenize_no_ssplit=True, verbose=False, model_dir=md, use_gpu=False)
def ranks(texts):
    clean = [' '.join(norm(re.sub(r'\{[a-z_]+\}', ' ', re.sub(r'\([^)]*\)', ' ', t))).replace('।', ' ').replace('॥', ' ').split()) for t in texts]
    doc = nlp('\n\n'.join(c if re.search('[ऀ-ॿ]', c) else 'है' for c in clean)); out = []
    assert len(doc.sentences) == len(clean)
    for c, sent in zip(clean, doc.sentences):
        rs = []
        if re.search('[ऀ-ॿ]', c):
            for w in sent.words:
                if not any('ऀ' <= ch <= 'ॿ' for ch in w.text): continue
                t = w.text.replace('ँ', 'ं')
                for l in (list(SPLIT[t]) if t in SPLIT else [w.lemma or w.text]):
                    rs.append(rank.get(KEY.sub('', l)) or rank.get(KEY.sub('', t)) or 0)
        out.append(rs)
    return out
turns = []
for p in sorted(glob.glob('assets/data/dialogues/R[0-4]/*/*.json')):
    d = json.load(open(p, encoding='utf-8')); turns += [(d['id'], t['num'], t['tl']) for t in d['turns']]
r = ranks([t[2] for t in turns])
json.dump([[a, b, x] for (a, b, _), x in zip(turns, r)], open('data/freq/dialogue_token_ranks.json', 'w'), separators=(',', ':'))
sents = [(s['id'], s['tl']) for st in json.load(open('assets/data/sentences/hi_l0_sentences.json', encoding='utf-8'))['sets'] for s in st['sentences']]
r = ranks([t for _, t in sents])
json.dump([[a, x] for (a, _), x in zip(sents, r)], open('data/freq/l0_token_ranks.json', 'w'), separators=(',', ':'))
print('turns', len(turns), 'l0', len(sents), 'l0 words in top38', len({x for _, rs in zip(sents, r) for x in rs if 0 < x <= 38}))
