#!/usr/bin/env python3
"""새 L1 회화(data/review/l1gemma/l1_m.json·l1_f.json)를 앱 회화 파일로 — assets/data/dialogues/R1/friends/l1_chat_NN.json.

  python3 tools/l1_to_app_hi.py     # 쓴 뒤: tools/free_range_hi.py → tools/usage_catalog.py --build N → tools/script_publish.py --publish

· 학습자 이름(एलेक्स·स्टेला)은 `{name}` 자리로, 여성 학습자판에서 달라지는 줄은 tl_f·rd_f·ko_f.
· 단계 목록(assets/curriculum_hi.json 1단계 맨 앞)에 편 id 를 넣고 rev 를 올린다 — 운영 서버 커리큘럼은 건드리지 않는다(묶음 rev 가 더 높아 앱은 묶음을 쓴다).
· 리뷰에서 고친 줄이 생기면 원본(tools/l1_gemma_hi.py 의 PICK·FEMALE → store)을 고친 뒤 이 도구를 다시 돌린다.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'data/review/l1gemma'
DST = ROOT / 'assets/data/dialogues/R1/friends'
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
    M = json.load(open(SRC / 'l1_m.json', encoding='utf-8'))['episodes']
    F = json.load(open(SRC / 'l1_f.json', encoding='utf-8'))['episodes']
    ids = []
    for m, f in zip(M, F):
        turns = []
        for x, y in zip(m['lines'], f['lines']):
            t = {'num': x['n'], 'speaker': x['sp'], 'tl': name(x['tl']), 'ko': name(x['ko']), 'emotion': emotion(x['tl']), 'rd': name(x['rd'])}
            for k in ('tl', 'rd', 'ko'):
                if name(y[k]) != t[k]: t[k + '_f'] = name(y[k])
            turns.append(t)
        d = {'id': m['id'], 'region': 'R1', 'island': 'friends', 'kind': 'chat', 'title': m['title'], 'emoji': '💬',
             'scene': m['situation'] + '.', 'where': '언어교류 앱', 'speakers': {'A': '{name}', 'B': m['b'].split('(')[0]},
             'genders': {'B': 'f' if '여' in m['b'] else 'm'}, 'register': 'casual', 'flags': [], 'purpose': ['conversation_friends'], 'domain': ['friends'],
             'goal': '언어교류 앱에서 주고받는 짧은 채팅 — ' + ' · '.join(k['tl'] for k in m.get('keys', [])),
             'expressions': [k['tl'] for k in m.get('keys', [])], 'keys': m.get('keys', []), 'turns': turns, 'checked': '2026-12-03'}
        (DST / f"{m['id']}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        ids.append(m['id'])
    cp = ROOT / 'assets/curriculum_hi.json'
    cur = json.load(open(cp, encoding='utf-8'))
    st = cur['stages'][0]
    if not set(ids) <= set(st['dialogueIds']):
        st['dialogueIds'] = ids + [i for i in st['dialogueIds'] if i not in ids]
        cur['rev'] += 1
        cp.write_text(json.dumps(cur, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(len(ids), '편 →', DST, '· 단계 목록 rev', cur['rev'], '· 여성판 줄', sum(1 for m, f in zip(M, F) for x, y in zip(m['lines'], f['lines']) if name(x['tl']) != name(y['tl'])))


if __name__ == '__main__':
    main()
