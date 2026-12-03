#!/usr/bin/env python3
"""L0 「자주 쓰는 문장」 200줄(+여성판)을 Gemini 검수에 보낼 프롬프트로 — data/review/l0gcheck/p<N>.md (50줄씩).

  python3 tools/l0_gcheck_hi.py            # 프롬프트 만들기
  GEMINI_ANY=1 GEMINI_CDP_PORT=9266 /usr/bin/python3 tools/gemini_send.py data/review/l0gcheck/p1.md data/review/l0gcheck/a1.md
고칠 것은 원본 tools/l0_sentences_hi.py 에서 고친다.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'data/review/l0gcheck'
HEAD = """힌디어 학습 앱의 왕초보 「자주 쓰는 문장」을 검수해 주세요. 녹음하기 전 마지막 확인입니다. 새로 쓰지 말고, 틀리거나 어색한 줄만 짚어 주세요.
형식: 「번호 | 힌디어 | 한국어 뜻」. 「번호f」 줄은 말하는 사람이 여자일 때 쓰는 꼴입니다(같은 번호의 남자 꼴과 뜻이 같아야 함).
볼 것: 1) 문법 오류(성·수 일치, 후치사, 동사 꼴) 2) 인도 사람이 일상에서 실제로 하지 않을 어색한 말 3) 철자·데바나가리 오류(누크타·찬드라빈두 포함) 4) 한국어 뜻이 힌디어와 어긋나는지 5) 여자 꼴이 틀렸거나 여자 꼴이 필요한데 없는 줄.
왕초보용이라 아주 쉬운 말이어야 합니다. 고칠 때 더 어려운 낱말로 바꾸지 마세요.
답 형식(다른 설명 없이, 코드 블록 하나로): [{"id": "번호", "problem": "문제(한국어 한 문장)", "fix": "고친 힌디어 문장"}, …] 꼴의 JSON 배열. 문제가 없으면 [].

"""


def main():
    d = json.load(open(ROOT / 'assets/data/sentences/hi_l0_sentences.json', encoding='utf-8'))
    rows = []
    for s in d['sets']:
        for x in s['sentences']:
            rows.append((f"{x['id']} | {x['tl']} | {x['ko']}" + (f"  (참고: {x['note']})" if x.get('note') else ''), bool(x.get('tl_f'))))
            if x.get('tl_f'): rows[-1] = (rows[-1][0] + f"\n{x['id']}f | {x['tl_f']} | {x.get('ko_f') or x['ko']}", True)
    OUT.mkdir(parents=True, exist_ok=True)
    for i in range(0, len(rows), 50):
        (OUT / f'p{i // 50 + 1}.md').write_text(HEAD + '\n'.join(r[0] for r in rows[i:i + 50]) + '\n', encoding='utf-8')
    print(len(rows), '문장 · 여성판', sum(r[1] for r in rows), '· 프롬프트', (len(rows) + 49) // 50)


if __name__ == '__main__':
    main()
