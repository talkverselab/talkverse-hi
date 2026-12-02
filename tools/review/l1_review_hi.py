#!/usr/bin/env python3
"""L1 새 회화 리뷰 페이지(아직 안 본 편만, 10편마다) — Gemini 가 쓴 그대로 보여 주고 Claude 가 읽으며 본 점을 편마다 적는다.
  python3 tools/review/l1_review_hi.py [--out <파일.html>]   읽는 것: data/review/l1chat/e<NN>_gemini.md · plan.json · NOTES(아래)
문장은 고치지 않는다(쓰는 것은 Gemini). 사용자 리뷰 뒤에만 앱에 넣는다."""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from rd_hi import convert as rd  # noqa: E402

D = ROOT / 'data/review/l1chat'
OUT = Path(sys.argv[sys.argv.index('--out') + 1]) if '--out' in sys.argv else ROOT / 'build/l1_review_hi.html'
# 편 번호 → (판정, 본 점들). 판정: ok 그대로 쓸 만함 · fix 몇 줄만 다시 · redo 다시 쓰기
NOTES = {
    1: ('fix', ['7번째 줄 「बाहर मत मारना」는 말이 안 됩니다(뜻풀이 「밖으로 뭘 던지진 마」도 원문과 다름).', '2번째 줄에서 B 가 「밖에 있다」고 했다가 6번째 줄에서 「집 안에 있다」고 해 앞뒤가 안 맞습니다.']),
    2: ('fix', ['7번째 줄 「रुक」는 तू 꼴입니다. 처음 만난 사이라 「रुको」가 맞습니다.', '여성판 칸이 꼴이 안 바뀌는 줄에도 채워져 있습니다(앱에 넣을 때 걸러 냄).']),
    3: ('redo', ['7번째 줄 「हाय ब्रो!」를 A 가 말하는데, 반전(동생이 챗방에 들어옴)과 맞지 않습니다. 누가 말하는지 알 수 없습니다.']),
    4: ('ok', ['3번째 줄 「재밌네, 사람들 비 맞잖아」가 조금 뜬금없지만 뜻은 통합니다.', '쉽고 자연스럽습니다.']),
    5: ('fix', ['반전(어제도 만났던 닉네임)이 대화 안에 나오지 않습니다.', '마지막 줄 「이제 애기처럼 굴지 마」가 앞 내용과 이어지지 않습니다.']),
    6: ('fix', ['6번째 줄 「एक ही रूप में नहीं」는 뜻이 안 통합니다(「같은 방은 아니지만」을 쓰려던 것으로 보임).', '3번째 줄은 글로 주고받는 채팅인데 「네가 웃을 때」라고 합니다.']),
    7: ('redo', ['तुम 과 तू 가 한 줄 안에 섞여 있습니다(「तुम ये कैसे जानता है」).', '여성판이 A 자신이 아니라 B 를 가리키는 꼴까지 바꿨습니다.', '무엇을 묻고 무엇이 반전인지 대화만으로는 알기 어렵습니다.']),
    8: ('ok', ['반전이 대화 안에서 일어나고 앞뒤가 맞습니다.', '마지막 줄 「커피 만들자(बनाते हैं)」는 「마시자(पीते हैं)」가 자연스럽습니다.']),
    9: ('redo', ['A 가 좋아하는 노래를 물었는데 B 가 노래를 틀어 달라고 답해 처음부터 어긋납니다.', '마지막 줄 「छोड़ो मत」는 「끄지 마」 뜻으로 쓰기 어색합니다.']),
    10: ('ok', ['반전이 또렷하고 쉽습니다.', '2번째 줄 「나 필요해?」는 조금 갑작스럽습니다.']),
}
VERDICT = {'ok': ('쓸 만함', 'c3'), 'fix': ('몇 줄만 다시', 'c1'), 'redo': ('다시 쓰기', 'c0')}
LINE = re.compile(r'^\s*([AB])\s*[:：]\s*(.+)$')
e = html.escape


def parse(p):
    t = p.read_text(encoding='utf-8').split('Gemini의 응답', 1)[-1].strip().split('\n')
    title = next(x.lstrip('# ').strip() for x in t if x.strip() and not x.startswith('<!--'))
    twist = next((x.split(':', 1)[1].strip() for x in t if x.startswith('반전')), '')
    lines = []
    for x in t:
        m = LINE.match(x)
        if m:
            c = [y.strip() for y in m.group(2).split('|')]
            f = c[2] if len(c) > 2 and c[2] and c[2] != c[0] else ''
            lines.append((m.group(1), c[0], c[1] if len(c) > 1 else '', f))
    return title, twist, lines


def main():
    plan = {x['ep']: x for x in json.load(open(D / 'plan.json', encoding='utf-8'))['episodes']}
    cards, cnt = [], {'ok': 0, 'fix': 0, 'redo': 0}
    for k in sorted(plan):
        p = D / f'e{k:02d}_gemini.md'
        if not p.exists():
            continue
        title, twist, lines = parse(p)
        v, notes = NOTES.get(k, ('fix', ['아직 읽지 않음']))
        cnt[v] += 1
        text = ' '.join(x[1] for x in lines)
        ws = ''.join(f'<span class="w {"in" if w[:max(2, len(w) - 2)] in text else "out"}">{e(w)} <i>{e(ko)}</i></span>' for _, w, ko in plan[k]['words'])
        rows = ''.join(
            f'<div class="ln {sp}"><b>{sp}</b><div><p class="hi" lang="hi">{e(tl)}</p><p class="rd">{e(rd(tl))}</p><p class="ko">{e(ko)}</p>'
            + (f'<p class="f">여자일 때: <span class="hi" lang="hi">{e(f)}</span></p>' if f else '') + '</div></div>' for sp, tl, ko, f in lines)
        cards.append(f'''<article id="e{k:02d}"><header><span class="tag {VERDICT[v][1]}">{VERDICT[v][0]}</span><h2>{k}. {e(title)}</h2>
<p class="mut">{e(plan[k]["format"])} · {e(plan[k]["situation"])} · {len(lines)}줄</p><p class="tw"><b>반전</b> {e(twist)}</p></header>
<div class="dlg">{rows}</div>
<div class="note"><b>읽으며 본 점</b><ul>{"".join(f"<li>{e(n)}</li>" for n in notes)}</ul></div>
<div class="ws"><b>넣으라고 한 낱말</b> {ws}</div></article>''')
    css = (ROOT / 'tools/review/progress_style.css').read_text(encoding='utf-8')
    extra = '''
article{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;display:flex;flex-direction:column;gap:12px;min-width:0}
article h2{margin:6px 0 2px;font-size:18px} article p{max-width:none}
.tag{display:inline-block;color:#fff;font-size:12px;font-weight:700;padding:2px 10px;border-radius:999px}
.tw{font-size:14px} .dlg{display:flex;flex-direction:column;gap:8px}
.ln{display:flex;gap:10px;align-items:flex-start;max-width:86%} .ln.B{align-self:flex-end;flex-direction:row-reverse;text-align:right}
.ln>b{flex:none;width:26px;height:26px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:12px;color:#fff;background:var(--c5)} .ln.B>b{background:var(--c3)}
.ln>div{background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:8px 12px;min-width:0}
.ln .hi{font-size:18px;font-weight:600;line-height:1.5} .rd{font-size:12px;color:var(--mut)} .ko{font-size:14px} .f{font-size:12px;color:var(--mut);margin-top:4px}
.note{border-left:3px solid var(--c1);padding:2px 0 2px 12px;font-size:14px} .note ul{margin:4px 0 0;padding-left:18px}
.ws{font-size:13px;display:flex;flex-wrap:wrap;gap:6px;align-items:center} .w{border:1px solid var(--line);border-radius:6px;padding:1px 8px;font-family:var(--vi)} .w i{font-style:normal;font-family:var(--kr);color:var(--mut);font-size:12px}
.w.out{opacity:.5;text-decoration:line-through;text-decoration-thickness:1px}
.sum{display:flex;flex-wrap:wrap;gap:8px} .sum a{text-decoration:none;color:var(--fg);border:1px solid var(--line);background:var(--card);border-radius:8px;padding:6px 10px;font-size:13px}
'''
    idx = ''.join(f'<a href="#e{k:02d}"><span class="dot {VERDICT[NOTES[k][0]][1]}"></span>{k}</a>' for k in sorted(plan) if (D / f'e{k:02d}_gemini.md').exists())
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>힌디어 L1 회화 리뷰</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;600;800&family=Noto+Sans+KR:wght@400;500;700;900&display=swap">
<style>
{css}{extra}</style></head><body><main>
<header><h1>힌디어 L1 회화 리뷰</h1>
<p class="mut">2026년 12월 2일 · 새로 쓴 L1 채팅 회화 {len(cards)}편입니다(8줄, 한국 남자 A 와 인도 사람 B). Gemini 가 한 편씩 쓴 그대로이고, 문장은 손대지 않았습니다. 편마다 제가 읽으며 본 점과 판정을 붙였습니다. 리뷰가 끝난 편만 앱에 넣습니다.</p></header>
<section><h2>한눈에</h2>
<p>쓸 만함 {cnt["ok"]}편 · 몇 줄만 다시 {cnt["fix"]}편 · 다시 쓰기 {cnt["redo"]}편.</p>
<p class="mut">열 편 가운데 여섯 편의 반전이 「알고 보니 바로 근처에 있었다」로 같습니다. 한 편씩 따로 부탁하다 보니 서로 겹쳤습니다. 다시 쓸 때는 반전 종류를 편마다 정해 주려고 합니다. 흐린 낱말은 넣으라고 했지만 대화에 안 나온 낱말입니다(쉬운 말이 먼저라 빼도 되는 것으로 했습니다).</p>
<div class="sum">{idx}</div></section>
{"".join(cards)}
</main></body></html>
''', encoding='utf-8')
    print(OUT, OUT.stat().st_size // 1024, 'KB', cnt)


if __name__ == '__main__':
    main()
