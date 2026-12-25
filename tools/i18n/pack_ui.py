#!/usr/bin/env python3
"""화면 문구 번역 묶음 만들기 — data/i18n/tr/<코드>.json(번역 원고) → assets/data/i18n/<코드>.json(앱·서버 원고).

  python3 tools/i18n/pack_ui.py          # 검사하고 묶음을 쓴다

검사: 원본(data/i18n/ui_src.json)에 없는 키는 버리고, 자리표가 원문과 다른 틀·한글이 남은 번역은 빼고 알린다(앱에서는 한국어로 나온다).
묶음 형식 {"s": {한국어: 번역}, "t": [[한국어 틀, 번역 틀]]} — 틀은 긴 것부터(먼저 맞는 것을 쓴다).
새 문구가 생기면 tools/i18n/extract_ui.py → 빠진 키만 번역해 tr/<코드>.json 에 더함 → 이 도구 → tools/script_publish.py --publish.
"""
import glob
import json
import re
from pathlib import Path

from pack_content import HAN as HAN_ALL, PH as PH_ALL, name_template, ph_key

ROOT = Path(__file__).resolve().parents[2]
HAN = re.compile('[가-힣]')
PH = re.compile(r'\{\d+\}')


def main():
    src = json.loads((ROOT / 'data/i18n/ui_src.json').read_text(encoding='utf-8'))
    S, T = set(src['s']), set(src['t'])
    out_dir = ROOT / 'assets/data/i18n'
    out_dir.mkdir(parents=True, exist_ok=True)
    for p in sorted(glob.glob(str(ROOT / 'data/i18n/tr/*.json'))):
        code = Path(p).stem
        d = json.loads(Path(p).read_text(encoding='utf-8'))
        s = {k: v for k, v in d.get('s', {}).items() if k in S and v and not HAN.search(v) and v != k and sorted(PH.findall(k)) == sorted(PH.findall(v))}  # trf 틀({0})은 이 앱에서 문장(s)으로 뽑힌다 — 자리표가 다르면 뺀다
        t, bad = [], 0
        for k, v in d.get('t', {}).items():
            if k not in T or not v: continue
            if sorted(PH.findall(k)) != sorted(PH.findall(v)) or HAN.search(v):
                bad += 1; continue
            t.append([k, v])
        t.sort(key=lambda x: -len(PH.sub('', x[0])))
        # 이름이 든 학습 문장의 틀도 화면 문구 묶음에 함께 싣는다 — 빌드 59 까지의 앱은 화면 문구 → 영어 뜻풀이 → 고른 언어 차례로 틀을 맞춰,
        # 여기에 없으면 이 문장들이 영어로 나온다(12-26). 화면 문구 틀 뒤에 둔다.
        for f in sorted((ROOT / 'data/i18n/content_tr' / code).glob('*.json')):
            for ko, v in json.loads(f.read_text(encoding='utf-8')).items():
                tpl = name_template(ko, v) if v and ko not in S else None
                if tpl and not HAN_ALL.search(PH_ALL.sub('', v)) and sorted(map(ph_key, PH_ALL.findall(ko))) == sorted(map(ph_key, PH_ALL.findall(v))): t.append(tpl)
        han = sum(1 for k, v in d.get('s', {}).items() if k in S and v and HAN.search(v))
        (out_dir / f'{code}.json').write_text(json.dumps({'s': s, 't': t}, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
        print(f'{code}: 문장 {len(s)}/{len(S)} · 틀 {len(t)}/{len(T)} · 뺀 틀 {bad} · 한글 남아 뺀 문장 {han}')


if __name__ == '__main__':
    main()
