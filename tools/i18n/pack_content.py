#!/usr/bin/env python3
"""학습 자료 뜻풀이 번역 원고 → 서버 묶음.

  python3 tools/i18n/pack_content.py            # 묶음만 만들어 수를 본다(build/i18n_content/<코드>.json)
  python3 tools/i18n/pack_content.py --upload [코드 …]  # 서버 script/hi/i18n_content/<코드>.json 에 올린다

원고 = data/i18n/content_tr/<코드>/*.json {한국어: 번역}. 앱(lib/core/ui_lang.dart)은 고른 언어의 묶음만 받아
화면 문구 묶음 뒤에 얹는다. 그래서 화면 문구와 같은 키는 뺀다(화면 문구가 이긴다).
`{name}` 이 든 문장은 앱이 이름을 넣은 뒤에 그리므로 틀(t)로 보낸다.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HAN = re.compile('[가-힣ㄱ-ㅎㅏ-ㅣ]')
PH = re.compile(r'\{[^{}]*\}')

# 단어표에서는 없어졌지만 이미 깔린 앱(빌드 59 까지)의 단어장이 쓰는 뜻 — 빼면 그 앱에서 틀린 번역이 나온다
SHIPPED_WORDS = {'나', '우주', '농장·양식', '선생님·머리', '해야 하다', '주장', '안녕', '아니다', '부족', '손님', '네·응', '통치·비밀', '~해야 한다', '마지막의', '~에서·~로부터', '그만·단지', '~위해(के लिए)', '~의(복수·사격)', '번호', '아니', '마치', '어떻게', '가까이·곁', '천천히', '가자·걷다(어간)', '채우다·가득', '숨·기력', '계좌·장부', '어딘가', '계산', '백조', '말씨·입찰', '도망치다(어간)', '모인·예금된', '세트', '붙이다', '쌀', '그러면·그래서', '누구', '깨끗한', '외침·몰기', '묻다(어간)', '음', '완전히·물론', '성관계', '자살', '성적인', '백조·웃다(हँसना 어간)'}


def ph_key(x):
    # {낱말|번호} 색칠 표시는 안의 낱말이 번역되므로 번호만 견준다
    return '|' + x.rsplit('|', 1)[1] if '|' in x else x


def name_template(ko, tr):
    """이름·나라·도시 자리({name} 등)가 든 문장 → [한국어 틀, 번역 틀]({0}). 없으면 None. pack_ui.py 도 쓴다."""
    named = list(dict.fromkeys(re.findall(r'\{(?:name|country|city)\}', ko)))
    if not named: return None
    for i, n in enumerate(named):
        ko, tr = ko.replace(n, '{%d}' % i), tr.replace(n, '{%d}' % i)
    return [ko, tr]


def main():
    ui = set(json.loads((ROOT / 'data/i18n/ui_src.json').read_text(encoding='utf-8'))['s'])
    import csv
    # 낱말 뜻(절벽 단어) — 화면 문구와 한국어가 같으면 묶음의 "c" 칸에 따로 싣는다(「나」= Me / I)
    words = {r['ko'] for r in csv.DictReader((ROOT / 'assets/data/freq/hi_words.csv').open(encoding='utf-8'))}
    tw = json.loads((ROOT / 'assets/data/vocab/travel_words.json').read_text(encoding='utf-8'))
    words |= {w['ko'] for t in tw['themes'] for x in t['sections'] for w in x['words']}
    out_dir = ROOT / 'build/i18n_content'
    out_dir.mkdir(parents=True, exist_ok=True)
    for d in sorted((ROOT / 'data/i18n/content_tr').iterdir()):
        only = [a for a in sys.argv[1:] if not a.startswith('--')]  # 코드를 주면 그 언어만
        if not d.is_dir() or (only and d.name not in only): continue
        s, t, c, empty, han, ph = {}, [], {}, 0, 0, 0
        for p in sorted(d.glob('*.json')):
            for ko, tr in json.loads(p.read_text(encoding='utf-8')).items():
                if ko in ui:
                    if ko in words and tr and not HAN.search(tr): c[ko] = tr
                    continue
                if not tr: empty += 1; continue
                if HAN.search(PH.sub('', tr)): han += 1; continue
                if sorted(map(ph_key, PH.findall(ko))) != sorted(map(ph_key, PH.findall(tr))): ph += 1; continue
                tpl = name_template(ko, tr)
                if tpl:  # 이름·나라·도시 자리는 앱이 채운 뒤에 그리므로 틀로
                    t.append(tpl)
                else:
                    s[ko] = tr
        # 낱말 뜻 전용 번역 — 글자가 같은 화면 문구·문장 뜻(「무기」= 무기음, 「와」= 이리 와, 「토요일」= Sat)과 섞이지 않게 따로 둔다(12-26).
        # 앱의 UiLang.trWord 가 "c" 를 먼저 보므로 깔린 앱에도 바로 듣는다. 단어표 번역은 앞으로 모두 여기에.
        wp = ROOT / 'data/i18n/word_tr' / f'{d.name}.json'
        if wp.exists():
            wt = json.loads(wp.read_text(encoding='utf-8'))
            stray = [k for k, v in wt.items() if k not in words | SHIPPED_WORDS or not v or HAN.search(v)]
            if stray: sys.exit(f'word_tr/{d.name}: 단어표에 없는 뜻이거나 번역이 빔 {stray}')
            c.update(wt)
        f = out_dir / f'{d.name}.json'
        f.write_text(json.dumps({'s': s, 't': t, 'c': c}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
        print(f'{d.name}: 문장 {len(s)} · 겹친 낱말 뜻 {len(c)} · 이름 틀 {len(t)} · 빈 값 {empty} · 한글 남아 뺌 {han} · 자리표 달라 뺌 {ph} · {f.stat().st_size // 1024}KB')
        if '--upload' in sys.argv:
            r = subprocess.run(['npx', '-y', 'wrangler@4', 'r2', 'object', 'put', f'talkverse-art/script/hi/i18n_content/{d.name}.json', '--file', str(f),
                                '--content-type', 'application/json; charset=utf-8', '--remote'], cwd=ROOT, capture_output=True, text=True)
            if r.returncode != 0: sys.exit(f'올리기 실패 {d.name}\n{r.stdout[-300:]}{r.stderr[-300:]}')
            print('  올림')


if __name__ == '__main__':
    main()
