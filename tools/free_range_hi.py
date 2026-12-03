#!/usr/bin/env python3
"""회화 편의 무료 표시(free)를 편 파일에 적는다 — 무료 = L0(R0) 전부 · L1(R1) 절반 · L2 이상(R2~R4) 다섯 편씩(사용자 2026-12-03, 전 언어 베트남어 방식).
  python3 tools/free_range_hi.py     → assets/data/dialogues/R*/**.json 의 "free": true|false
순서는 앱 목록과 같다(survival → a → b → c, 번호 순 — lib/services/dialogue_service.dart orderKey). 편이 늘거나 순서가 바뀌면 다시 돌리고 서버 원고를 올린다(tools/script_publish.py --publish).
앱은 편 파일의 free 만 본다(Dialogue.free). 커리큘럼 단계의 free 값은 건드리지 않는다.
"""
import glob
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def order_key(i):
    if i.startswith(('l1_chat_', 'l2_chat_')): return ' ' + i  # 새 L1 채팅(가장 쉬운 편)이 맨 앞
    m = re.search(r'_([abcs])(\d+)$', i)
    return i if not m else f"{'sabc'.index(m.group(1))}{int(m.group(2)):02d}"


def main():
    out = {}
    for r in ('R0', 'R1', 'R2', 'R3', 'R4'):
        fs = [(json.load(open(f, encoding='utf-8')), f) for f in glob.glob(str(ROOT / f'assets/data/dialogues/{r}/*/*.json'))]
        fs.sort(key=lambda x: order_key(x[0]['id']))
        n = len(fs) if r == 'R0' else math.ceil(len(fs) / 2) if r == 'R1' else min(5, len(fs))
        for k, (d, f) in enumerate(fs):
            d['free'] = k < n
            Path(f).write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        out[r] = f'{n}/{len(fs)}'
    print('무료 편', out)


if __name__ == '__main__':
    main()
