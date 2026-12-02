#!/usr/bin/env python3
"""새 회화를 Gemini 가 처음부터 쓴다 — **한 번에 한 편씩**(사용자 2026-12-02 「힌디어는 처음부터 제미나이가 쓰자」·「쉽게 하자 L1이잖아」·「제미나이에는 한 다이얼로그씩 요청해」).

  python3 tools/gemini_write_hi.py l1            → data/review/l1chat/e01~e10_prompt.md + plan.json (편마다 프롬프트 하나)
  GEMINI_CDP_PORT=9266 /usr/bin/python3 tools/gemini_write_hi.py l1 --send   → 한 편씩 보내 e<NN>_gemini.md 로 저장, 8줄·화자 순서 검사(틀리면 한 번 다시)
프롬프트는 짧게: 누가 어디서 주고받는 글 · 상황 한 줄 · 8줄 · 반전이나 심쿵 포인트 · 넣을 낱말 한 줄. 모델은 고르지 않는다(자동 모드, uk 12-02).
넣을 낱말 = L1 학습 낱말(31~168위) 가운데 L0 문장에서 아직 못 만난 것, 편당 3~4개.
"""
import csv
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/review/l1chat'
# (형식, 누가 어디서, 상황) — 상황이 겹치지 않게 편마다 하나씩 준다
EP = [('랜덤 챗방', '랜덤 챗방에서 처음 만난 사이', '서로 어디 사는지 묻는 첫인사'), ('랜덤 챗방', '랜덤 챗방에서 처음 만난 사이', '늦은 밤 배고파서 뭐 먹을지 얘기'),
      ('랜덤 챗방', '랜덤 챗방에서 처음 만난 사이', '가족 얘기'), ('랜덤 챗방', '랜덤 챗방에서 처음 만난 사이', '델리에 비가 오는 날 날씨 얘기'),
      ('랜덤 챗방', '랜덤 챗방에서 처음 만난 사이', '자러 가기 전 내일 또 얘기하자는 인사'), ('언어교류 앱', '언어교류 앱에서 서로 말을 가르쳐 주는 사이', '서로 이름을 묻다가'),
      ('언어교류 앱', '언어교류 앱에서 서로 말을 가르쳐 주는 사이', '힌디어 낱말 하나의 뜻을 물어봄'), ('언어교류 앱', '언어교류 앱에서 서로 말을 가르쳐 주는 사이', '오늘 한 일 얘기'),
      ('언어교류 앱', '언어교류 앱에서 서로 말을 가르쳐 주는 사이', '좋아하는 영화·노래 얘기'), ('언어교류 앱', '언어교류 앱에서 서로 말을 가르쳐 주는 사이', '주말에 뭐 할지 얘기')]
LINE = re.compile(r'^\s*([AB])\s*[:：]\s*(.+)$')


def build():
    sys.path.insert(0, str(ROOT / 'tools/review'))
    import progress_hi as P
    L = [(r['word'], int(r['freq'])) for r in csv.DictReader(open(ROOT / 'data/freq/hi_lemma_freq.csv', encoding='utf-8'))]
    E = P.cut([c for _, c in L], 2000)
    cur = {r['word']: r for r in csv.DictReader(open(ROOT / 'assets/data/freq/hi_words.csv', encoding='utf-8-sig'))}
    seen = {r for _, rs in json.load(open(ROOT / 'data/freq/l0_token_ranks.json')) for r in rs}
    new = [r for r in range(E[1] + 1, E[2] + 1) if L[r - 1][0] in cur and r not in seen]
    n = len(EP)
    take = new[:n * 4]  # 빈도 높은 것부터 편당 4개까지
    OUT.mkdir(parents=True, exist_ok=True)
    plan = []
    for k, (fmt, who, sit) in enumerate(EP):
        ws = take[k::n]
        words = ', '.join(f"{L[r - 1][0]}({cur[L[r - 1][0]]['ko']})" for r in ws)
        (OUT / f'e{k + 1:02d}_prompt.md').write_text(
            f'''힌디어 학습 앱에 넣을 채팅 대화 한 편을 써 주세요.
한국 남자(A)와 인도 사람(B)이 {who}로 주고받는 글입니다. 상황: {sit}.
정확히 8줄(A·B 번갈아, A 로 시작), 한 줄은 짧게. 델리 젊은 사람들이 메신저에 실제로 쓰는 쉬운 말(데바나가리)로, 서로 तुम 으로 부릅니다. 초급 첫 단계라 어려운 낱말과 긴 문장은 피합니다.
회화 공부가 재밌도록 반전이나 심쿵 포인트를 하나 넣고, 그 일이 대화 안에서 실제로 일어나게 해 주세요. 12세 이용가입니다.
되도록 이 낱말들을 써 주세요(꼴은 바꿔도 되고, 어색하면 빼도 됩니다): {words}
A 가 여자라면 A 자신의 낱말 꼴이 달라지는 줄에만 셋째 칸에 여성판을 적어 주세요.
표 없이 아래 형식 그대로, 다른 설명은 붙이지 말아 주세요.

## 제목(한국어)
반전: 한 줄
A: 힌디어 | 한국어 | 여성판 힌디어(달라질 때만)
B: 힌디어 | 한국어
''', encoding='utf-8')
        plan.append({'ep': k + 1, 'format': fmt, 'situation': sit, 'words': [[r, L[r - 1][0], cur[L[r - 1][0]]['ko']] for r in ws]})
    (OUT / 'plan.json').write_text(json.dumps({'l1': [E[1] + 1, E[2]], 'to_meet': len(new), 'planned': len(take), 'episodes': plan}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'프롬프트 {n}편 · 넣을 L1 낱말 {len(take)}/{len(new)}')


def check(p):
    """(문제 없으면 '') — 8줄, A 로 시작해 번갈아."""
    if not p.exists():
        return '답 없음'
    sp = [m.group(1) for m in map(LINE.match, p.read_text(encoding='utf-8').split('\n')) if m]
    if len(sp) != 8:
        return f'{len(sp)}줄'
    return '' if sp == list('ABABABAB') else '화자 순서'


def send():
    if not os.environ.get('GEMINI_CDP_PORT'):
        sys.exit('GEMINI_CDP_PORT 없음')
    env = {**os.environ, 'GEMINI_ANY': '1'}
    for k in range(1, len(EP) + 1):
        dst = OUT / f'e{k:02d}_gemini.md'
        if not check(dst):
            print(f'e{k:02d} 이미 있음'); continue
        for t in (1, 2):
            r = subprocess.run(['/usr/bin/python3', 'tools/gemini_send.py', str(OUT / f'e{k:02d}_prompt.md'), str(dst)], cwd=ROOT, env=env, capture_output=True, text=True)
            last = (r.stdout.strip().splitlines() or [r.stderr.strip()[-100:]])[-1]
            bad = check(dst) if last.startswith('OK') else last[:60]
            print(f'e{k:02d} try{t}: {bad or "OK"}', flush=True)
            if last.startswith(('LOGGEDOUT', 'BLOCKED')):
                sys.exit('멈춤 — ' + last)
            time.sleep(20)
            if not bad:
                break


if __name__ == '__main__':
    if sys.argv[1:2] != ['l1']:
        sys.exit(__doc__)
    send() if '--send' in sys.argv else build()
