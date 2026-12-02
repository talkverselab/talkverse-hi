#!/usr/bin/env python3
"""L1 새 회화 저장본 — 남자 학습자판과 여자 학습자판을 **따로** 둔다(사용자 2026-12-02 「코딩으로 하지말고 DB를 달리해서 똑같은걸 … 저장해」·「여성화자면 스텔라로 해」).

  python3 tools/l1_store_hi.py   → data/review/l1chat/l1_m.json(학습자 남자 एलेक्स) · l1_f.json(학습자 여자 स्टेला)
남자판 = Gemini 가 쓴 그대로(e<NN>_gemini.md 의 힌디어·한국어 칸). 여자판 = 같은 대화를 통째로 복사한 뒤, 달라지는 줄을 Claude 가 손으로 고쳐 적은 것(FEMALE 표) —
앱은 성별에 따라 둘 중 한 파일을 그대로 읽고, 실행 중에 꼴을 바꾸지 않는다. 대화가 바뀌면 FEMALE 표의 그 편을 다시 손본다.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
from rd_hi import convert as rd  # noqa: E402

D = ROOT / 'data/review/l1chat'
LINE = re.compile(r'^\s*([AB])\s*[:：]\s*(.+)$')
# 여자판에서 달라지는 줄: (편, 줄 번호) → (힌디어, 한국어 — None 이면 남자판과 같음). 여기 없는 줄은 남자판과 글자까지 같다.
FEMALE = {
    (1, 7): ('मैं मज़ाक नहीं कर रही हूँ।', None),
    (3, 2): ('हाय स्टेला! मेरे मम्मी-पापा और एक भाई है, तुम्हारी तरह।', '안녕 스텔라! 나도 너처럼 엄마 아빠랑 남동생 한 명 있어.'),
    (4, 4): ('हाँ, तुम बाहर जा रही हो?', None), (4, 5): ('नहीं, मैं कैफ़े में बैठी हूँ।', None), (4, 6): ('तुम वापस कब जाओगी?', None),
    (5, 1): ('अब मैं सोने जा रही हूँ।', None), (5, 2): ('ठीक है, तुम कल किस टाइम उठोगी?', None), (5, 3): ('मैं सात बजे उठूँगी।', None),
    (6, 3): ('मैं भी काम करती हूँ, पर आजकल थोड़ा व्यस्त हूँ।', None), (6, 4): ('अच्छा, तुम किस तरह का काम करती हो?', None),
    (6, 5): ('मैं डिज़ाइन के प्रोजेक्ट करती हूँ, तुम क्या करते हो?', None), (6, 7): ('क्या सच में? मैं भी स्टूडेंट हूँ और डिज़ाइन पढ़ती हूँ।', None),
    (7, 2): ("तुम आसानी से 'शुक्रिया' बोल सकती हो।", None), (7, 7): ('मैं जल्दी सीखना चाहती हूँ।', None), (7, 8): ('तुम बहुत अच्छा कर रही हो।', None),
    (8, 2): ('वाह, तुम तो बहुत पढ़ रही हो! अभी क्या कर रही हो?', None), (8, 3): ('मैं बाहर चाय पी रही हूँ।', None),
    (9, 3): ('मुझे भी, और मैं एक गाना सुन रही हूँ।', None), (9, 6): ('बहुत अच्छा है, तुम इसे कब से सुन रही हो?', None),
    (10, 7): ('सच में? मैं तो ख़ुशी से मर जाऊँगी!', None),
}
# 제목·반전 글의 「랜덤 챗방」을 「언어교류 앱」으로(사용자 2026-12-02) — 대사에는 그 말이 없다
TITLE = {1: '언어교류 앱에서 만난 같은 날 생일'}
TWIST = {4: '언어교류 앱에서 만난 상대가 같은 카페 건너편에 앉아 있었다.', 10: '주말에 뭐 하냐고 물었는데, 알고 보니 B 가 이미 A 가 사는 도시에 와서 바로 근처에 있었다.'}  # 원고의 나라 이름을 뺌(글로벌 앱)


def parse(p):
    t = p.read_text(encoding='utf-8').split('Gemini의 응답', 1)[-1].strip().split('\n')
    title = next(x.lstrip('# ').strip() for x in t if x.strip() and not x.startswith('<!--'))
    twist = next((x.split(':', 1)[1].strip() for x in t if x.startswith('반전')), '')
    lines = []
    for x in t:
        m = LINE.match(x)
        if m:
            c = [y.strip() for y in m.group(2).split('|')]
            lines.append((m.group(1), c[0], c[1] if len(c) > 1 else ''))
    return title, twist, lines


def main():
    plan = {x['ep']: x for x in json.load(open(D / 'plan.json', encoding='utf-8'))['episodes']}
    M, F = [], []
    for k in sorted(plan):
        p = D / f'e{k:02d}_gemini.md'
        if not p.exists():
            continue
        title, twist, lines = parse(p)
        twist = TWIST.get(k, twist)
        title = TITLE.get(k, title)
        base = {'id': f'l1_chat_{k:02d}', 'title': title, 'format': plan[k]['format'], 'situation': plan[k]['situation'], 'b': plan[k]['b']}
        M.append({**base, 'a': 'एलेक्स', 'twist': twist, 'lines': [{'n': i, 'sp': sp, 'tl': tl, 'rd': rd(tl), 'ko': ko} for i, (sp, tl, ko) in enumerate(lines, 1)]})
        fl = []
        for i, (sp, tl, ko) in enumerate(lines, 1):
            ftl, fko = FEMALE.get((k, i), (tl, None))
            assert 'एलेक्स' not in ftl and '알렉스' not in (fko or ko), (k, i)
            fl.append({'n': i, 'sp': sp, 'tl': ftl, 'rd': rd(ftl), 'ko': fko or ko})
        F.append({**base, 'a': 'स्टेला', 'twist': twist.replace('알렉스', '스텔라'), 'lines': fl})
    for name, data, who in (('l1_m.json', M, '남자 एलेक्स(알렉스)'), ('l1_f.json', F, '여자 स्टेला(스텔라)')):
        (D / name).write_text(json.dumps({'_meta': {'level': 'L1', 'learner': who, 'status': 'review'}, 'episodes': data}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    diff = sum(1 for a, b in zip(M, F) for x, y in zip(a['lines'], b['lines']) if x['tl'] != y['tl'])
    print(len(M), '편 · 남자판·여자판 따로 저장 · 다른 줄', diff)


if __name__ == '__main__':
    main()
