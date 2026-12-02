#!/usr/bin/env python3
"""새 회화를 Gemini 가 처음부터 쓰게 하는 프롬프트 만들기(사용자 2026-12-02 「힌디어는 처음부터 제미나이가 쓰자」·「쉽게 하자 L1이잖아」).

  python3 tools/gemini_write_hi.py l1        → data/review/l1chat/b1~b4_prompt.md (5편씩 20편, 8턴) + plan.json
  보내기: GEMINI_ANY=1 GEMINI_CDP_PORT=9266 /usr/bin/python3 tools/gemini_send.py data/review/l1chat/b1_prompt.md data/review/l1chat/b1_gemini.md
프롬프트는 짧게(vi 방식): 누가 어디서 주고받는 글 · 줄 수 · 반전이나 심쿵 포인트 · 넣을 낱말 한 줄.
넣을 낱말 = L1 학습 낱말(표 길이 2,000 안 31~168위) 가운데 L0 문장에서 아직 못 만난 것부터, 편당 3~4개꼴.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools/review'))
import progress_hi as P  # noqa: E402

FMT = [('랜덤 챗방', '한국 남자와 인도 사람이 랜덤 챗방에서 처음 만난 사이로'), ('언어교류 앱', '한국 남자와 인도 사람이 언어교류 앱에서 서로 말을 가르쳐 주며'),
       ('SNS', '한국 남자와 인도 사람이 SNS 에서 댓글과 디엠으로'), ('친구 문자', '한국 남자와 델리에 사는 인도 친구가 문자로')]


def main():
    L = [(r['word'], int(r['freq'])) for r in csv.DictReader(open(ROOT / 'data/freq/hi_lemma_freq.csv', encoding='utf-8'))]
    E = P.cut([c for _, c in L], 2000)
    cur = {r['word']: r for r in csv.DictReader(open(ROOT / 'assets/data/freq/hi_words.csv', encoding='utf-8-sig'))}
    seen = {r for _, rs in json.load(open(ROOT / 'data/freq/l0_token_ranks.json')) for r in rs}
    l1 = [r for r in range(E[1] + 1, E[2] + 1) if L[r - 1][0] in cur]
    new = [r for r in l1 if r not in seen]
    out = ROOT / 'data/review/l1chat'
    out.mkdir(parents=True, exist_ok=True)
    plan = []
    for k, (name, who) in enumerate(FMT):
        ws = new[k::4]  # 빈도 높은 것부터 네 묶음에 고르게
        words = ', '.join(L[r - 1][0] for r in ws)
        (out / f'b{k + 1}_prompt.md').write_text(
            f'''힌디어 학습 앱에 넣을 채팅 대화 5편을 써 주세요.
{who} 주고받는 글입니다. 델리 젊은 사람들이 메신저에 실제로 쓰는 말투(데바나가리로), 편마다 8줄(A·B 번갈아, A = 한국 남자), 한 줄은 짧게, 아주 쉬운 낱말로 써 주세요. 초급 첫 단계라 어려운 낱말과 긴 문장은 피합니다.
회화 공부가 재밌도록 편마다 반전이나 심쿵 포인트를 넣고, 다섯 편의 상황이 서로 다르게 연출해 주세요. 12세 이용가입니다.
되도록 이 낱말들을 써 주세요(꼴은 바꿔도 됩니다): {words}
A 가 여자일 때 꼴이 달라지는 줄은 끝에 여성판을 덧붙여 주세요.

형식:
## 제목(한국어)
반전: 한 줄
A: 힌디어 | 한국어 | 여성판 힌디어(달라질 때만)
B: 힌디어 | 한국어
''', encoding='utf-8')
        plan.append({'batch': k + 1, 'format': name, 'words': [[r, L[r - 1][0], cur[L[r - 1][0]]['ko']] for r in ws]})
    (out / 'plan.json').write_text(json.dumps({'l1': [E[1] + 1, E[2]], 'learn': len(l1), 'met_in_l0': len(l1) - len(new), 'batches': plan}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('L1 학습 낱말', len(l1), '· L0 문장에서 만난 것', len(l1) - len(new), '· 넣을 것', len(new), [len(p['words']) for p in plan])


if __name__ == '__main__':
    if sys.argv[1:] == ['l1']:
        main()
    else:
        sys.exit(__doc__)
