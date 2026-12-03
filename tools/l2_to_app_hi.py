#!/usr/bin/env python3
"""새 L2 회화(data/review/l2gemma/l2_m.json·l2_f.json)를 앱 회화 파일로 — assets/data/dialogues/R2/friends/l2_chat_NN.json.

  python3 tools/l2_to_app_hi.py     # 쓴 뒤: tools/free_range_hi.py → tools/usage_catalog.py --build N → tools/script_publish.py --publish

· 학습자 이름(एलेक्स·स्टेला)은 `{name}` 자리로, 여성 학습자판에서 달라지는 줄은 tl_f·rd_f·ko_f.
· 단계 목록(assets/curriculum_hi.json 2단계 맨 앞)에 편 id 를 넣고 rev 를 올린다 — 운영 서버 커리큘럼은 건드리지 않는다(묶음 rev 가 더 높아 앱은 묶음을 쓴다).
· 리뷰에서 고친 줄이 생기면 원본(tools/l2gemma 의 pick_ovr.json·fix_src.json·female_src.json → store)을 고친 뒤 이 도구를 다시 돌린다.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'data/review/l2gemma'
DST = ROOT / 'assets/data/dialogues/R2/friends'
NAMES = [('एलेक्स', 'स्टेला'), ('알렉스', '스텔라'), ('엘레크스', '스텔라')]


def name(s):
    for a, b in NAMES:
        s = s.replace(a, '{name}').replace(b, '{name}')
    return s


def emotion(tl):
    if re.search('हा हा|हाहा', tl): return 'amused'
    if re.search('अरे|क्या बात|सच में|क्या\\?|वाह', tl): return 'surprised'
    return 'cheerful'


def main():
    M = json.load(open(SRC / 'l2_m.json', encoding='utf-8'))['episodes']
    F = json.load(open(SRC / 'l2_f.json', encoding='utf-8'))['episodes']
    ids = []
    PF = json.load(open(SRC / 'partner_f.json', encoding='utf-8')) if (SRC / 'partner_f.json').exists() else {}
    for m, f in zip(M, F):
        turns = []
        for x, y in zip(m['lines'], f['lines']):
            t = {'num': x['n'], 'speaker': x['sp'], 'tl': name(x['tl']), 'ko': name(x['ko']), 'emotion': emotion(x['tl']), 'rd': name(x['rd'])}
            for k in ('tl', 'rd', 'ko'):
                if name(y[k]) != t[k]: t[k + '_f'] = name(y[k])
            turns.append(t)
        d = {'id': m['id'], 'region': 'R2', 'island': 'friends', 'kind': 'chat', 'title': m['title'], 'emoji': '💬',
             'scene': m['situation'] + '.', 'where': '친구와 나누는 대화', 'speakers': {'A': '{name}', 'B': m['b'].split('(')[0]},
             'genders': {'B': 'f' if '여' in m['b'] else 'm'}, 'register': 'casual', 'flags': [], 'purpose': ['conversation_friends'], 'domain': ['friends'],
             'goal': '친구와 나누는 긴 대화 — ' + ' · '.join(k['tl'] for k in m.get('keys', [])),
             'expressions': [k['tl'] for k in m.get('keys', [])], 'keys': m.get('keys', []), 'turns': turns, 'checked': '2026-12-03'}
        if str(int(m['id'][-2:])) in PF: d['speakers_f'] = {'B': PF[str(int(m['id'][-2:]))]}  # 연애 편: 여자 학습자판에서는 상대가 남자(옛 연애 회화와 같은 규칙)
        (DST / f"{m['id']}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        ids.append(m['id'])
    cp = ROOT / 'assets/curriculum_hi.json'
    cur = json.load(open(cp, encoding='utf-8'))
    st = cur['stages'][1]
    if not set(ids) <= set(st['dialogueIds']):
        st['dialogueIds'] = ids + [i for i in st['dialogueIds'] if i not in ids]
        cur['rev'] += 1
        cp.write_text(json.dumps(cur, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(len(ids), '편 →', DST, '· 단계 목록 rev', cur['rev'], '· 여성판 줄', sum(1 for m, f in zip(M, F) for x, y in zip(m['lines'], f['lines']) if name(x['tl']) != name(y['tl'])))


if __name__ == '__main__':
    main()
