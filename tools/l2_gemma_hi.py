#!/usr/bin/env python3
"""L2 새 회화 40편(12턴) — Claude 밑글 → 바꿔쓰기 모델이 줄마다 2개 → Claude 가 고름 → 검수 모델 검수 → 저장. L1 과 같은 순서(tools/l1_gemma_hi.py).
사용자 확정 2026-12-02: L2 40편 × 12턴. L2 = 친구를 만들 수 있는 교두보 — 연애 위주의 긴 채팅·대화. 쉽고 자연스러운 말이 낱말 폭보다 먼저.

  python3 tools/l2_gemma_hi.py draft          data/review/l2gemma/draft_src.txt → draft.json
  python3 tools/l2_gemma_hi.py gemma [편…]    한 편씩 보내 e<NN>_gemma.json (한 번에 한 편, 30분 제한, 실패하면 5분 뒤 한 번 더)
  python3 tools/l2_gemma_hi.py pick           pick_src.json(편 → 줄마다 고른 것) → e<NN>_pick.json
  python3 tools/l2_gemma_hi.py gcheck         검수 프롬프트 e<NN>_gcheck_prompt.md
  python3 tools/l2_gemma_hi.py store          l2_m.json(학습자 남자 एलेक्स) · l2_f.json(여자 स्टेला — female_src.json 의 달라지는 줄)
밑글 글꼴(draft_src.txt): 「# 제목 | B 이름(성) | 상황 | 반전」 한 줄, 이어서 「A: 힌디어 | 한국어」 12줄(A 로 시작해 번갈아), 「K: 표현 | 뜻」 3줄.
A = एलेक्स(학습자 남자판), B = 인도 친구. तुम 만 쓴다.
"""
import json
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
OUT = ROOT / 'data/review/l2gemma'
URL = 'http://100.84.94.23:11434/api/chat'
N = 12


def _eps():
    return json.load(open(OUT / 'draft.json', encoding='utf-8'))['episodes']


def draft():
    eps, cur = [], None
    for raw in (OUT / 'draft_src.txt').read_text(encoding='utf-8').split('\n'):
        s = raw.strip()
        if not s:
            continue
        if s.startswith('#'):
            t, b, sit, tw = [x.strip() for x in s.lstrip('# ').split('|')]
            cur = {'id': f'l2_chat_{len(eps) + 1:02d}', 'title': t, 'b': b, 'situation': sit, 'twist': tw, 'lines': [], 'keys': []}
            eps.append(cur)
        elif s[:2] in ('A:', 'B:'):
            tl, ko = [x.strip() for x in s[2:].split('|')]
            cur['lines'].append({'n': len(cur['lines']) + 1, 'sp': s[0], 'tl': tl, 'ko': ko})
        elif s.startswith('K:'):
            tl, ko = [x.strip() for x in s[2:].split('|')]
            cur['keys'].append({'tl': tl, 'ko': ko})
        else:
            sys.exit('모르는 줄: ' + s)
    for e in eps:
        assert ''.join(x['sp'] for x in e['lines']) == 'AB' * (N // 2) and len(e['keys']) == 3, e['id']
        assert all(k['tl'] in ' '.join(x['tl'] for x in e['lines']) for k in e['keys']), (e['id'], '핵심 표현이 대사에 없음')
    (OUT / 'draft.json').write_text(json.dumps({'_meta': {'by': 'Claude 밑글', 'learner': 'एलेक्स(남자판)', 'level': 'L2'}, 'episodes': eps}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(len(eps), '편 밑글')


def ask(ep):
    lines = '\n'.join(f"{x['n']}. {x['sp']}: {x['tl']}  ({x['ko']})" for x in ep['lines'])
    prompt = f'''आप दिल्ली के एक युवा हिंदी भाषी हैं। नीचे हिंदी सीखने वालों के ऐप के लिए दो दोस्तों की एक बातचीत है।
A = एलेक्स (पुरुष, विदेशी, हिंदी सीख रहा है), B = {ep['b'].split('(')[0]} ({'महिला' if '여' in ep['b'] else 'पुरुष'}, भारतीय दोस्त)।
हर पंक्ति के लिए 2 अलग तरीके लिखिए जिनसे वही बात कही जा सके — जैसे दिल्ली के दोस्त सच में आपस में बोलते हैं।
नियम: अर्थ वही रहे; आसान, रोज़ के शब्द; एक पंक्ति छोटी, एक साँस में बोलने लायक; सिर्फ़ "तुम" (तू नहीं, आप नहीं); बोलने वाले और सुनने वाले के लिंग के हिसाब से क्रिया सही हो; सिर्फ़ देवनागरी (रोमन या दूसरी लिपि नहीं); नाम मत बदलिए।
सिर्फ़ JSON दीजिए, और कुछ नहीं: {{"lines":[{{"n":1,"v":["…","…"]}}, … ,{{"n":{N},"v":["…","…"]}}]}}

{lines}'''
    body = json.dumps({'model': 'gemma4:31b-it-qat', 'stream': False, 'think': False, 'options': {'temperature': 0.7, 'num_ctx': 4096},
                       'messages': [{'role': 'user', 'content': prompt}]}).encode()
    r = json.load(urllib.request.urlopen(urllib.request.Request(URL, body, {'Content-Type': 'application/json'}), timeout=1800))
    t = r['message']['content']
    return json.loads(t[t.index('{'):t.rindex('}') + 1])


def gemma():
    only = [int(x) for x in sys.argv[2:] if x.isdigit()]
    for k, ep in enumerate(_eps(), 1):
        dst = OUT / f'e{k:02d}_gemma.json'
        if (only and k not in only) or (not only and dst.exists()):
            continue
        for t in (1, 2):
            try:
                t0 = time.time()
                d = ask(ep)
                assert [x['n'] for x in d['lines']] == list(range(1, N + 1)) and all(len(x['v']) == 2 for x in d['lines'])
                dst.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
                print(f'e{k:02d} OK {time.time() - t0:.0f}s', flush=True)
                break
            except Exception as ex:  # noqa: BLE001
                print(f'e{k:02d} try{t}: {str(ex)[:80]}', flush=True)
                if t == 1:
                    time.sleep(300)


# 맞춤법만 고르게(누크타·यह/वह) — 바꿔쓰기 모델이 점을 자주 빼먹는다. 낱말을 바꾸는 것이 아니라 표기라서 출처는 「그대로」로 둔다.
NORM = [('फिल्म', 'फ़िल्म'), ('सिर्फ ', 'सिर्फ़ '), ('गलत', 'ग़लत'), ('खुद', 'ख़ुद'), ('ज्यादा', 'ज़्यादा'), ('जरूर', 'ज़रूर'), ('हफ्त', 'हफ़्त'), ('खास', 'ख़ास'), ('खरीद', 'ख़रीद'),
        ('तरफ ', 'तरफ़ '), ('साफ ', 'साफ़ '), ('फोन', 'फ़ोन'), ('कैफे', 'कैफ़े'), ('इंतजार', 'इंतज़ार'), ('दरवाज', 'दरवाज़'), ('मजा', 'मज़ा'), ('नाराज ', 'नाराज़ '), ('कॉफी', 'कॉफ़ी'),
        ('जिंदगी', 'ज़िंदगी'), ('खबर', 'ख़बर'), ('खत्म', 'ख़त्म'), ('खुश', 'ख़ुश'), ('माफ ', 'माफ़ '), ('माफी', 'माफ़ी'), ('सफेद', 'सफ़ेद'), ('गरम', 'गर्म'), ('तारीख ', 'तारीख़ '), ('आखिर', 'आख़िर'),
        ('फोटो', 'फ़ोटो'), ('खराब', 'ख़राब'), ('बाजार', 'बाज़ार'), ('चीज ', 'चीज़ '), ('रोज ', 'रोज़ '), ('आवाज ', 'आवाज़ '), ('हजार', 'हज़ार'), ('शायद', 'शायद'), ('काफी', 'काफ़ी'), ('तेज ', 'तेज़ '), ('मेज ', 'मेज़ '), ('कौन सी', 'कौन-सी'), ('कौन सा', 'कौन-सा')]
WORD = {'ये': 'यह', 'वो': 'वह', 'पे': 'पर'}


def norm(t):
    for a, b in NORM:
        t = (t + ' ').replace(a, b).replace(a.rstrip() + '।', b.rstrip() + '।').replace(a.rstrip() + '?', b.rstrip() + '?').replace(a.rstrip() + '!', b.rstrip() + '!').replace(a.rstrip() + ',', b.rstrip() + ',')[:-1]
    import re
    t = t.replace('\u093c\u093c', '\u093c')
    return re.sub(r'(?<![ऀ-ॿ])(ये|वो|पे)(?![ऀ-ॿ])', lambda m: WORD[m.group(1)], t)


SRC = {'g': '바꿔쓰기 그대로', 'e': '바꿔쓰기를 Claude 가 고침', 'd': '밑글'}


def pick():
    """pick_src.json: {"편": [줄마다 1|2|"d"|["고친 문장", n] 또는 ["고친 문장", n, "한국어"]]}"""
    P = json.load(open(OUT / 'pick_src.json', encoding='utf-8'))
    cnt = {'g': 0, 'e': 0, 'd': 0}
    FIX = json.load(open(OUT / 'fix_src.json', encoding='utf-8')) if (OUT / 'fix_src.json').exists() else {}
    for k, ep in enumerate(_eps(), 1):
        if not (OUT / f'e{k:02d}_gemma.json').exists():  # 바꿔쓰기를 받지 못한 편(사용자 12-03 밤 「취소되었어」) = Claude 밑글 그대로
            P[str(k)] = ['d'] * N
            g = [{'v': []} for _ in range(N)]
        elif str(k) not in P:
            continue
        else:
            g = json.load(open(OUT / f'e{k:02d}_gemma.json', encoding='utf-8'))['lines']
        assert len(P[str(k)]) == N, k
        out = []
        for x, y, c in zip(ep['lines'], g, P[str(k)]):
            tl, src = (x['tl'], 'd') if c == 'd' else (y['v'][c - 1], 'g') if isinstance(c, int) else (c[0], 'g' if c[0] in y['v'] or c[0] in [norm(v) for v in y['v']] else 'e')
            tl = norm(tl)
            cnt[src] += 1
            if isinstance(c, list) and len(c) > 2:
                x = {**x, 'ko': c[2]}
            out.append({**x, 'tl': tl, 'src': SRC[src], 'draft': x['tl'], 'gemma': y['v']})
        for x in out:  # 검수 모델 지적 가운데 Claude 가 받아들인 것(fix_src.json) — 「편-줄」: [힌디어] 또는 [힌디어, 한국어]
            f = FIX.get(f"{k}-{x['n']}")
            if f:
                if f[0] != x['tl']:
                    x['src'] = SRC['d'] if f[0] == x['draft'] else '바꿔쓰기 그대로' if f[0] in [norm(v) for v in x['gemma']] else '검수 뒤 Claude 가 고침'
                    x['tl'] = f[0]
                if len(f) > 1:
                    x['ko'] = f[1]
        (OUT / f'e{k:02d}_pick.json').write_text(json.dumps({**ep, 'written_by': 'cg' if any(x['src'] == SRC['g'] for x in out) else 'c', 'lines': out}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('고른 줄', cnt)


GCHECK = """힌디어 학습 앱에 넣을 짧은 대화를 검수해 주세요. 새로 쓰지 말고, 틀리거나 어색한 줄만 짚어 주세요.
A = एलेक्स(남자, 힌디어를 배우는 외국인), B = {b}. 친구 사이의 대화. 상황: {sit}. 흐름: {twist}.
볼 것: 1) 문법 오류(성·수 일치, 후치사, 동사 꼴 — 말하는 사람과 듣는 사람의 성별에 맞는지) 2) 델리 젊은 사람이 친구에게 실제로 하지 않을 어색한 말 3) 데바나가리가 아닌 글자·철자 오류 4) तू·आप 꼴이 섞였는지(तुम 만 써야 함) 5) 한국어 뜻이 힌디어와 어긋나는지.
초급 단계라 쉬운 말이어야 합니다. 고칠 때 더 어려운 낱말로 바꾸지 마세요.
답 형식(다른 설명 없이, 코드 블록 하나로): [{{"n": 줄번호, "problem": "문제(한국어 한 문장)", "fix": "고친 힌디어 문장"}}, …] 꼴의 JSON 배열. 문제가 없으면 [].

{lines}
"""


def gcheck():
    for p in sorted(OUT.glob('e??_pick.json')):
        ep = json.load(open(p, encoding='utf-8'))
        lines = '\n'.join(f"{x['n']}. {x['sp']}: {x['tl']} | {x['ko']}" for x in ep['lines'])
        (OUT / p.name.replace('_pick.json', '_gcheck_prompt.md')).write_text(GCHECK.format(b=ep['b'], sit=ep['situation'], twist=ep['twist'], lines=lines), encoding='utf-8')
    print('검수 프롬프트', len(list(OUT.glob('e??_gcheck_prompt.md'))))


def store():
    """female_src.json: {"편-줄": ["힌디어"] 또는 ["힌디어", "한국어"]} — 여자 학습자판에서 달라지는 줄만(Claude 가 손으로 적음)."""
    from rd_hi import convert as rd
    FEM = json.load(open(OUT / 'female_src.json', encoding='utf-8')) if (OUT / 'female_src.json').exists() else {}
    M, F = [], []
    for p in sorted(OUT.glob('e??_pick.json')):
        ep = json.load(open(p, encoding='utf-8'))
        k = int(p.name[1:3])
        base = {a: ep[a] for a in ('id', 'title', 'b', 'situation', 'twist')}
        keys = [{**x, 'rd': rd(x['tl'])} for x in ep['keys']]
        ml = [{'n': x['n'], 'sp': x['sp'], 'tl': x['tl'], 'rd': rd(x['tl']), 'ko': x['ko'], 'src': x['src']} for x in ep['lines']]
        fl = []
        for x in ml:
            f = FEM.get(f"{k}-{x['n']}")
            tl = f[0] if f else x['tl'].replace('एलेक्स', 'स्टेला')
            ko = (f[1] if f and len(f) > 1 else x['ko']).replace('알렉스', '스텔라')
            fl.append({**x, 'tl': tl, 'rd': rd(tl), 'ko': ko})
        M.append({**base, 'a': 'एलेक्स', 'keys': keys, 'lines': ml})
        F.append({**base, 'a': 'स्टेला', 'twist': base['twist'].replace('알렉스', '스텔라'), 'keys': keys, 'lines': fl})
    for name, data, who in (('l2_m.json', M, '남자 एलेक्स(알렉스)'), ('l2_f.json', F, '여자 स्टेला(스텔라)')):
        (OUT / name).write_text(json.dumps({'_meta': {'level': 'L2', 'learner': who}, 'episodes': data}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(len(M), '편 · 다른 줄', sum(1 for a, b in zip(M, F) for x, y in zip(a['lines'], b['lines']) if x['tl'] != y['tl']))


if __name__ == '__main__':
    {'draft': draft, 'gemma': gemma, 'pick': pick, 'gcheck': gcheck, 'store': store}[sys.argv[1]]()
