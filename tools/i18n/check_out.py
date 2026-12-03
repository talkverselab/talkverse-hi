#!/usr/bin/env python3
"""번역 담당이 낸 data/i18n/out/<코드>.json(번역 목록)을 검사한다 — 지침 data/i18n/TRANSLATE_BRIEF.md.
  python3 tools/i18n/check_out.py <코드>          # 검사만
  python3 tools/i18n/check_out.py --merge         # 통과한 언어를 씨앗(data/i18n/seed/)과 합쳐 data/i18n/tr/<코드>.json 으로
"""
import glob
import json
import re
import sys
from pathlib import Path

import apply_menu

ROOT = Path(__file__).resolve().parents[2]
HAN = re.compile('[가-힣]')
PH = re.compile(r'\{\d+\}')


def check(code):
    todo = json.loads((ROOT / f'data/i18n/todo/{code}.json').read_text(encoding='utf-8'))['s']
    p = ROOT / f'data/i18n/out/{code}.json'
    if not p.exists(): return None, ['출력 파일 없음']
    try:
        out = json.loads(p.read_text(encoding='utf-8'))
    except Exception as e:
        return None, [f'JSON 이 안 열림: {e}']
    errs = []
    if not isinstance(out, list) or len(out) != len(todo):
        return None, [f'길이가 다름: 원문 {len(todo)} · 번역 {len(out) if isinstance(out, list) else "목록 아님"}']
    for i, (k, v) in enumerate(zip(todo, out)):
        if not isinstance(v, str): errs.append(f'{i}: 문자열 아님'); continue
        if not v: continue
        if sorted(PH.findall(k)) != sorted(PH.findall(v)): errs.append(f'{i}: 자리표 다름 — {k!r} → {v!r}')
        if HAN.search(v): errs.append(f'{i}: 한글 남음 — {v!r}')
        if k.count('\n') != v.count('\n'): errs.append(f'{i}: 줄바꿈 수 다름 — {k!r}')
    empty = sum(1 for v in out if v == '')
    if empty > len(out) * 0.08: errs.append(f'빈 값이 너무 많음: {empty}/{len(out)}')
    return dict(zip(todo, out)), errs


JAMO = re.compile('[가-힣ㄱ-ㅎㅏ-ㅣ]')


def check_fable(code):
    """Fable 이 통째로 다시 옮긴 목록 data/i18n/fable/<코드>.json — ui_src.json 의 s 와 같은 길이·순서."""
    src = json.loads((ROOT / 'data/i18n/ui_src.json').read_text(encoding='utf-8'))['s']
    p = ROOT / f'data/i18n/fable/{code}.json'
    if not p.exists(): return None, ['출력 파일 없음']
    try:
        out = json.loads(p.read_text(encoding='utf-8'))
    except Exception as e:
        return None, [f'JSON 이 안 열림: {e}']
    if not isinstance(out, list) or len(out) != len(src):
        return None, [f'길이가 다름: 원문 {len(src)} · 번역 {len(out) if isinstance(out, list) else "목록 아님"}']
    errs = []
    for i, (k, v) in enumerate(zip(src, out)):
        if not isinstance(v, str): errs.append(f'{i}: 문자열 아님'); continue
        if not v: continue
        if sorted(PH.findall(k)) != sorted(PH.findall(v)): errs.append(f'{i}: 자리표 다름 — {k!r} → {v!r}')
        if JAMO.search(v): errs.append(f'{i}: 한글 남음 — {v!r}')
        if k.count('\n') != v.count('\n'): errs.append(f'{i}: 줄바꿈 수 다름 — {k!r}')
        if re.findall('[\u0900-\u097F]+', k) != re.findall('[\u0900-\u097F]+', v) and sorted(re.findall('[\u0900-\u097F]+', k)) != sorted(re.findall('[\u0900-\u097F]+', v)): errs.append(f'{i}: 데바나가리 다름 — {k!r} → {v!r}')
    empty = sum(1 for v in out if v == '')
    if empty > 8: errs.append(f'빈 값이 너무 많음: {empty}/{len(out)}')
    return dict(zip(src, out)), errs


def main():
    if len(sys.argv) == 3 and sys.argv[1] == '--fable':
        got, errs = check_fable(sys.argv[2])
        for e in errs[:40]: print(e)
        print('통과' if got is not None and not errs else f'고칠 것 {len(errs)}건')
        return
    if sys.argv[1:] == ['--merge']:
        # 한 글자라 뜻이 갈리는 문구(요일·수·일·한→외)는 손으로 정한 값이 이긴다
        OVR = json.loads((ROOT / 'data/i18n/override.json').read_text(encoding='utf-8'))
        for p in sorted(glob.glob(str(ROOT / 'data/i18n/todo/*.json'))):
            code = Path(p).stem
            got, errs = check(code)
            if got is None or errs:
                print(code, '건너뜀:', (errs or ['?'])[0]); continue
            seed = json.loads((ROOT / f'data/i18n/seed/{code}.json').read_text(encoding='utf-8'))
            fp = ROOT / f'data/i18n/fix/{code}.json'  # Fable 검토에서 고친 줄(지침 REVIEW_BRIEF.md)
            fix = json.loads(fp.read_text(encoding='utf-8')) if fp.exists() else {}
            s = {**seed['s'], **{k: v for k, v in got.items() if v}, **{k: v for k, v in fix.items() if v}}
            old = s.get('이름 (예: 민준, Mina)')  # 예시 이름을 세계 공용 이름으로 바꾼 새 키
            if old: s['이름 (예: Alex, Stella)'] = re.split('[(（]', old)[0].rstrip() + ' (Alex, Stella)'
            fb, fe = check_fable(code)  # Fable 통번역(사용자 12-03 「메뉴전부다시」)이 있으면 그것이 이긴다
            if fb is not None and not fe: s.update({k: v for k, v in fb.items() if v})
            s.update(OVR.get(code, {}))
            (ROOT / f'data/i18n/tr/{code}.json').write_text(json.dumps({'s': s, 't': seed['t']}, ensure_ascii=False, indent=0) + '\n', encoding='utf-8')
            print(code, '합침', len(s))
        apply_menu.main()  # 전 언어앱 공용 번역표가 마지막에 덮는다
        return
    got, errs = check(sys.argv[1])
    for e in errs[:40]: print(e)
    print('통과' if got is not None and not errs else f'고칠 것 {len(errs)}건')


if __name__ == '__main__':
    main()
