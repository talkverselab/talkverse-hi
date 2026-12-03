#!/usr/bin/env python3
"""새 회화를 Gemini 가 처음부터 쓴다 — **한 번에 한 편씩**(사용자 2026-12-02 「힌디어는 처음부터 제미나이가 쓰자」·「쉽게 하자 L1이잖아」·「제미나이에는 한 다이얼로그씩 요청해」).

  python3 tools/gemini_write_hi.py l1            → data/review/l1chat/e01~e10_prompt.md + plan.json (편마다 프롬프트 하나)
  GEMINI_CDP_PORT=9266 /usr/bin/python3 tools/gemini_write_hi.py l1 --send   [편 번호…] → 한 편씩 보내 e<NN>_gemini.md 로 저장(번호를 주면 그 편만 새로, 옛 답은 _v<N>), 8줄·화자 순서 검사(틀리면 한 번 다시)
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
# 이름은 정해 둔다(사용자 2026-12-02 「이름 그냥 정해서 진행해」·「민준으로 하지 마 글로벌앱이야」) — A = एलेक्स(알렉스, 힌디어를 배우는 외국인 — 나라를 밝히지 않는다), B = 편마다 아래 이름. {name} 자리표시는 쓰지 않는다.
# 형식은 모두 언어교류 앱(사용자 2026-12-02 「랜덤 챗방 → 언어교류앱으로 수정」) — 앞 다섯 편은 처음 만난 사이, 뒤 다섯 편은 서로 말을 가르쳐 주는 사이.
# (형식, 누가 어디서, 상황, B 이름·성별, 반전 종류) — 상황과 반전이 겹치지 않게 편마다 하나씩 준다
EP = [('언어교류 앱', '언어교류 앱에서 처음 만난 사이', '서로 어디 사는지 묻는 첫인사', 'प्रिया(프리야, 여자)', '알고 보니 둘의 생일이 같은 날'),
      ('언어교류 앱', '언어교류 앱에서 처음 만난 사이', '늦은 밤 배고파서 뭐 먹을지 얘기', 'रोहन(로한, 남자)', '둘이 똑같은 음식을 먹고 있었음'),
      ('언어교류 앱', '언어교류 앱에서 처음 만난 사이', '가족 얘기', 'अनन्या(아난야, 여자)', '「아이」라고 한 것이 사실은 강아지였음'),
      ('언어교류 앱', '언어교류 앱에서 처음 만난 사이', '델리에 비가 오는 날 날씨 얘기', 'प्रिया(프리야, 여자)', '알고 보니 맞은편 카페에 있었음'),
      ('언어교류 앱', '언어교류 앱에서 처음 만난 사이', '자러 가기 전 내일 또 얘기하자는 인사', 'अर्जुन(아르준, 남자)', '상대가 내일 아침에 깨워 주겠다고 함'),
      ('언어교류 앱', '언어교류 앱에서 서로 말을 가르쳐 주는 사이', '서로 무슨 일을 하는지 묻다가', 'रोहन(로한, 남자)', '알고 보니 둘 다 학생이고 같은 것을 공부함'),
      ('언어교류 앱', '언어교류 앱에서 서로 말을 가르쳐 주는 사이', '고맙다는 말을 힌디어로 어떻게 하는지 물어봄', 'अनन्या(아난야, 여자)', 'B 가 가르쳐 준 말을 A 가 바로 B 에게 써서 B 가 웃음'),
      ('언어교류 앱', '언어교류 앱에서 서로 말을 가르쳐 주는 사이', '오늘 한 일 얘기', 'प्रिया(프리야, 여자)', '알고 보니 같은 카페 밖에 앉아 있었음'),
      ('언어교류 앱', '언어교류 앱에서 서로 말을 가르쳐 주는 사이', '좋아하는 영화·노래 얘기', 'अर्जुन(아르준, 남자)', '둘이 같은 노래를 듣고 있었음'),
      ('언어교류 앱', '언어교류 앱에서 서로 말을 가르쳐 주는 사이', '주말에 뭐 할지 얘기', 'रोहन(로한, 남자)', '상대가 이미 A 가 사는 도시에 와 있었음')]
LINE = re.compile(r'^\s*([AB])\s*[:：]\s*(.+)$')
KEY = re.compile(r'^\s*K\s*[:：]\s*([^|\n]+)\|', re.M)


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
    for k, (fmt, who, sit, bname, twist) in enumerate(EP):
        ws = take[k::n]
        words = ', '.join(f"{L[r - 1][0]}({cur[L[r - 1][0]]['ko']})" for r in ws)
        (OUT / f'e{k + 1:02d}_prompt.md').write_text(
            f'''힌디어 학습 앱에 넣을 대화 한 편을 써 주세요. 학습자는 이 대화를 여러 번 듣고, 글을 보며 소리 내어 따라 말하고, 글 없이 소리만 듣고 따라 말한 뒤, 자기 목소리를 녹음해 견주어 봅니다(따라 말하기 훈련). 그래서 눈으로 읽기 좋은 글이 아니라 **입으로 그대로 따라 말할 수 있는 말**이어야 합니다.

[장면]
힌디어를 배우는 외국인 남자 एलेक्स(알렉스, A)와 인도 사람 {bname}(B). {who}로 메시지를 주고받습니다. 상황: {sit}.
흐름: 가볍게 시작 → 가운데에서 「{twist}」가 실제로 일어남 → 마지막 줄은 대화가 자연스럽게 끝나는 말. 앞뒤가 맞아야 합니다.

[말투]
- 델리 젊은 사람들이 친구에게 실제로 하는 말 그대로(데바나가리). 소리 내어 읽었을 때 어색한 문장, 교과서 같은 문장은 쓰지 않습니다.
- 서로 तुम 으로만 부릅니다(तू 꼴은 쓰지 않음).
- 초급 첫 단계입니다. 한 줄은 한 호흡에 말할 수 있는 길이(한 문장, 길어도 두 문장)로, 뜻이 분명한 쉬운 말만 씁니다.
- 실제 대화처럼 맞장구·되묻기·감탄 같은 짧은 반응이 들어가면 좋습니다.

[핵심 표현]
- 원어민이 입에 달고 쓰는 굳은 표현(맞장구, 감탄, 인사, 되묻는 말 등) **3개**를 대화 안에 자연스럽게 넣고, 대화 아래에 따로 적어 주세요. 낱말 하나가 아니라 통째로 외워 쓰는 말이어야 합니다.
- 아래 낱말은 자연스럽게 들어갈 때만 쓰세요. 억지로 넣지 않습니다: {words}

[지킬 것]
- 정확히 8줄, A·B 번갈아, A 로 시작.
- 대사는 모두 힌디어(데바나가리)로만 씁니다. 대사 안에 한글·로마자를 넣지 않습니다.
- 글로 주고받는 메시지라 얼굴·목소리 얘기는 넣지 않습니다.
- 여러 나라 사람이 쓰는 앱이라 A 의 나라·도시 이름과 A 의 모국어는 적지 않습니다.
- 실제 영화·노래·가수·방송·상표 이름은 쓰지 않습니다(「그 노래」「옛날 영화」처럼만).
- 12세 이용가.

[형식] 표 없이 아래 그대로, 다른 설명은 붙이지 않습니다.
## 제목(한국어)
반전: 한 줄
A: 힌디어 | 한국어
B: 힌디어 | 한국어
(…8줄)
핵심 표현
K: 힌디어 표현 | 한국어 뜻 | 언제 쓰는 말인지 한 줄
K: …
K: …
''', encoding='utf-8')
        plan.append({'ep': k + 1, 'format': fmt, 'situation': sit, 'b': bname, 'twist': twist, 'words': [[r, L[r - 1][0], cur[L[r - 1][0]]['ko']] for r in ws]})
    (OUT / 'plan.json').write_text(json.dumps({'l1': [E[1] + 1, E[2]], 'to_meet': len(new), 'planned': len(take), 'episodes': plan}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(f'프롬프트 {n}편 · 넣을 L1 낱말 {len(take)}/{len(new)}')


def check(p):
    """(문제 없으면 '') — 8줄, A 로 시작해 번갈아."""
    if not p.exists():
        return '답 없음'
    sp = [m.group(1) for m in map(LINE.match, p.read_text(encoding='utf-8').split('\n')) if m]
    if len(sp) != 8:
        return f'{len(sp)}줄'
    if sp != list('ABABABAB'):
        return '화자 순서'
    t = p.read_text(encoding='utf-8')
    if re.search(r'^[AB]\s*[:：][^|\n]*[가-힣]', t, re.M):
        return '대사에 한글'
    return '' if len(KEY.findall(t)) == 3 else f'핵심 표현 {len(KEY.findall(t))}개'


def send():
    if not os.environ.get('GEMINI_CDP_PORT'):
        sys.exit('GEMINI_CDP_PORT 없음')
    env = {**os.environ, 'GEMINI_ANY': '1'}
    only = [int(x) for x in sys.argv[3:] if x.isdigit()]
    for k in (only or range(1, len(EP) + 1)):
        dst = OUT / f'e{k:02d}_gemini.md'
        if k in only and dst.exists():
            n = len(list(OUT.glob(f'e{k:02d}_gemini_v*.md'))) + 1
            dst.rename(OUT / f'e{k:02d}_gemini_v{n}.md')
        if not check(dst):
            print(f'e{k:02d} 이미 있음'); continue
        base = (OUT / f'e{k:02d}_prompt.md').read_text(encoding='utf-8').split('\n[이미 쓴 핵심 표현]')[0]
        used = sorted({m.group(1).strip() for q in OUT.glob('e??_gemini.md') if q != dst for m in KEY.finditer(q.read_text(encoding='utf-8'))})
        if used:  # 편끼리 핵심 표현이 겹치지 않게, 앞 편에서 고른 것을 알려 준다
            base += '\n[이미 쓴 핵심 표현] 다른 편에서 이미 골랐으니 핵심 표현으로는 고르지 마세요(대사에 쓰는 것은 괜찮습니다): ' + ' · '.join(used) + '\n'
        (OUT / f'e{k:02d}_prompt.md').write_text(base, encoding='utf-8')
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
