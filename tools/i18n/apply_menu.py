#!/usr/bin/env python3
"""전 언어앱 공용 화면 문구 번역표(~/talkverse/_shared/menu/, 쓰는 법은 그 안 README.md)를 data/i18n/tr/<코드>.json 에 덮는다.

  python3 tools/i18n/apply_menu.py      # 덮은 뒤 pack_ui.py 로 묶는다

순서 = shared → app/hi. 표의 값이 "" 이면 지금 번역을 그대로 둔다.
이 앱에서 뜻이나 자리가 다른 키(KEEP — 요일 좁은 칸 · 문법의 「수」 · 이름 없는 학습자)는 data/i18n/override.json 이 이긴다.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MENU = Path.home() / 'talkverse/_shared/menu'
KEEP = ['월요일', '화요일', '수요일', '목요일', '금요일', '토요일', '일요일', '수', '일', '한', '학습자 본인']


def load(p):
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}


def main():
    src = set(load(ROOT / 'data/i18n/ui_src.json')['s'])
    ovr = load(ROOT / 'data/i18n/override.json')
    for p in sorted((ROOT / 'data/i18n/tr').glob('*.json')):
        code = p.stem
        table = {**load(MENU / f'shared/{code}.json'), **load(MENU / f'app/hi/{code}.json')}
        if not table:
            print(code, '표 없음'); continue
        d = load(p)
        s = d['s']
        before = dict(s)
        s.update({k: v for k, v in table.items() if k in src and v})
        s.update({k: v for k, v in ovr.get(code, {}).items() if k in KEEP})
        n = sum(1 for k, v in s.items() if before.get(k) != v)
        p.write_text(json.dumps(d, ensure_ascii=False, indent=0) + '\n', encoding='utf-8')
        print(code, '바뀜', n)


if __name__ == '__main__':
    main()
