#!/usr/bin/env python3
"""젬마 바꿔쓰기 학습셋 — data/review/l1gemma 의 밑글·젬마 변형·확정 본문을 한 턴 한 줄 JSONL 로.

  python3 tools/paraphrase_trainset_hi.py   # → data/train/paraphrase/hi.jsonl (+ M6 ~/talkverse/train/paraphrase/hi.jsonl)

review = Gemini 검수로 고치기 전 문장(검수에 보낸 e<NN>_gcheck_prompt.md 에서 되살림, 안 고친 줄은 빈 값).
dropped 의 why 는 고를 때 따로 적어 두지 않아 갈래만 적는다(안 고름 / 고쳐 씀 / 검수에서 바뀜).
새 편을 젬마로 돌리면 다시 실행한다(전체를 새로 쓴다).
"""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'data/review/l1gemma'
OUT = ROOT / 'data/train/paraphrase/hi.jsonl'
CODE = {'젬마 그대로': 'g', '젬마를 Claude 가 고침': 'gc', '밑글': 'd'}


def main():
    final = {e['id']: e for e in json.load(open(SRC / 'l1_m.json', encoding='utf-8'))['episodes']}
    draft = {e['id']: e for e in json.load(open(SRC / 'draft.json', encoding='utf-8'))['episodes']}
    rows, cnt, nd = [], {'g': 0, 'gc': 0, 'd': 0}, 0
    for k, (eid, ep) in enumerate(sorted(final.items()), 1):
        gp, pp = SRC / f'e{k:02d}_gemma.json', SRC / f'e{k:02d}_gcheck_prompt.md'
        gem = {x['n']: x['v'] for x in json.load(open(gp, encoding='utf-8'))['lines']} if gp.exists() else {}
        sent = {}
        if pp.exists():
            for m in re.finditer(r'^(\d+)\. [AB]: (.*?) \| ', pp.read_text(encoding='utf-8'), re.M):
                sent[int(m.group(1))] = m.group(2)
        base = {x['n']: x for x in draft[eid]['lines']}
        for x in ep['lines']:
            n, fin, src = x['n'], x['tl'], CODE[x['src']]
            v = gem.get(n)
            before = sent.get(n, '')
            review = before if before and before != fin else ''
            dropped = []
            for t in v or []:
                if t == fin: continue
                why = '검수에서 바뀜' if t == review else ('고쳐 씀' if src == 'gc' else '밑글을 씀' if src == 'd' else '안 고름')
                dropped.append({'text': t, 'why': why})
            cnt[src] += 1; nd += len(dropped)
            rows.append({'lang': 'hi', 'dialogue': eid, 'turn': n, 'level': 'L1', 'speaker': x['sp'], 'base': base[n]['tl'], 'ko': x['ko'],
                         'variants': v, 'final': fin, 'source': src, 'dropped': dropped, 'review': review, 'model': 'gemma4:31b-it-qat', 'date': '2026-12-03'})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), encoding='utf-8')
    home = Path.home() / 'talkverse/train/paraphrase'
    if home.is_dir(): shutil.copy(OUT, home / 'hi.jsonl')
    print(f'바꿔쓰기 학습셋 — {len(rows)}줄(g {cnt["g"]} · gc {cnt["gc"]} · d {cnt["d"]} · 버린 변형 {nd}) · 검수 전 문장 {sum(1 for r in rows if r["review"])}')


if __name__ == '__main__':
    main()
