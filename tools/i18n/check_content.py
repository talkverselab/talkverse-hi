#!/usr/bin/env python3
"""뜻풀이 번역 검사 — python3 tools/i18n/check_content.py <코드> [c9 c10 …]  (묶음을 안 주면 전부)"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HAN = re.compile('[가-힣ㄱ-ㅎㅏ-ㅣ]')
PH = re.compile(r'\{[^{}]*\}')


def key(x):
    return '|' + x.rsplit('|', 1)[1] if '|' in x else x


def main():
    code, names = sys.argv[1], sys.argv[2:]
    names = names or sorted((p.stem for p in (ROOT / 'data/i18n/content_chunks').glob('c*.json')), key=lambda n: int(n[1:]))
    bad = 0
    for n in names:
        rows = json.loads((ROOT / f'data/i18n/content_chunks/{n}.json').read_text(encoding='utf-8'))
        p = ROOT / f'data/i18n/content_tr/{code}/{n}.json'
        if not p.exists(): print(n, '파일 없음'); bad += 1; continue
        d = json.loads(p.read_text(encoding='utf-8'))
        errs = []
        for r in rows:
            k = r['ko']
            if k not in d: errs.append(f'키 없음 {k!r}'); continue
            v = d[k]
            if not v: continue
            if HAN.search(PH.sub('', v)): errs.append(f'한글 남음 {k!r} → {v!r}')
            if sorted(map(key, PH.findall(k))) != sorted(map(key, PH.findall(v))): errs.append(f'자리표 다름 {k!r} → {v!r}')
        empty = sum(1 for r in rows if d.get(r['ko']) == '')
        if empty > len(rows) * 0.03: errs.append(f'빈 값 많음 {empty}/{len(rows)}')
        for e in errs[:15]: print(n, e)
        print(n, f'{len(rows)}문장 · 빈 값 {empty} · 고칠 것 {len(errs)}')
        bad += len(errs)
    print(code, '통과' if not bad else f'고칠 것 {bad}건')


if __name__ == '__main__':
    main()
