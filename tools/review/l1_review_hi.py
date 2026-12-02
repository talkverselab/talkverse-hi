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
    1: ('ok', ['반전(생일이 같은 날)이 대화 안에서 일어나고 쉽습니다.', '프리야는 여자인데 첫 줄이 「तुम कहाँ रहते हो」(남자에게 묻는 꼴)입니다 — 「रहती हो」가 맞습니다.', '3번째 줄 「मैं सिर्फ़ यहाँ नया हूँ」는 어순이 어색하고, 6번째 줄 「कृपया」는 채팅치고 딱딱합니다.']),
    2: ('ok', ['반전(둘 다 매기 라면)이 또렷하고 쉽습니다.', '7번째 줄 「이 사람도 매기를 먹고 있네」는 혼잣말처럼 들립니다.']),
    3: ('ok', ['「아이」가 강아지였다는 반전을 A 가 직접 밝혀 앞뒤가 맞습니다.', '7번째 줄 「रात तक」(밤까지 내 옆에서 자)는 「रात को」가 자연스럽습니다. 마지막 줄에 로마자 haha 가 있습니다.']),
    4: ('ok', ['처음 판 그대로. 쉽고 자연스럽습니다.', '3번째 줄 「재밌네, 사람들 비 맞잖아」가 조금 뜬금없습니다.']),
    5: ('fix', ['깨워 주겠다는 반전은 나옵니다.', '5번째 줄 「너 마법 쓰는 아이는 아니잖아」가 뜬금없습니다(넣으라고 한 낱말 बच्चा 를 억지로 쓴 듯).', '마지막 줄이 자러 가는 사람에게 「굿모닝」입니다.']),
    6: ('redo', ['3·4번째 줄이 말이 안 됩니다(「근처에 친구 있어?」「그 친구 모습이 웃겨」).', '첫 줄에서 로한이라고 부르고 바로 이름을 묻습니다.']),
    7: ('redo', ['첫 줄 「माँ या पूरा क्या होता है」는 뜻이 안 통하고, 마지막 줄 「나 엄마가 돼」는 처음 만난 사이 채팅에 맞지 않습니다.']),
    8: ('ok', ['처음 판 그대로. 반전이 대화 안에서 일어나고 앞뒤가 맞습니다.', '마지막 줄 「커피 만들자(बनाते हैं)」는 「마시자(पीते हैं)」가 자연스럽습니다.']),
    9: ('fix', ['같은 노래를 듣고 있었다는 반전은 나옵니다.', '4번째 줄 「한 아버지가 딸을 떠나보내」와 마지막 줄 「우리 시간이 똑같네」가 어색합니다.', '아르준이 듣는 노래를 이미 말했는데 A 에게 또 묻습니다.']),
    10: ('ok', ['처음 판 그대로. 반전이 또렷하고 쉽습니다.', '2번째 줄 「나 필요해?」는 조금 갑작스럽습니다.']),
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
    M = json.load(open(D / 'l1_m.json', encoding='utf-8'))['episodes']  # 남자판·여자판은 따로 저장된 파일(tools/l1_store_hi.py)
    F = json.load(open(D / 'l1_f.json', encoding='utf-8'))['episodes']
    cards, cnt = [], {'ok': 0, 'fix': 0, 'redo': 0}
    for m, f in zip(M, F):
        k = int(m['id'][-2:])
        v, notes = NOTES.get(k, ('fix', ['아직 읽지 않음']))
        cnt[v] += 1
        text = ' '.join(x['tl'] for x in m['lines'])
        ws = ''.join(f'<span class="w {"in" if w[:max(2, len(w) - 2)] in text else "out"}">{e(w)} <i>{e(ko)}</i></span>' for _, w, ko in plan[k]['words'])
        rows = ''.join(
            f'<div class="ln {x["sp"]}"><b>{x["sp"]}</b><div class="vm"><p class="hi" lang="hi">{e(x["tl"])}</p><p class="rd">{e(x["rd"])}</p><p class="ko">{e(x["ko"])}</p></div>'
            f'<div class="vf"><p class="hi{" ch" if y["tl"] != x["tl"] else ""}" lang="hi">{e(y["tl"])}</p><p class="rd">{e(y["rd"])}</p><p class="ko">{e(y["ko"])}</p></div></div>'
            for x, y in zip(m['lines'], f['lines']))
        cards.append(f'''<article id="e{k:02d}"><header><span class="tag {VERDICT[v][1]}">{VERDICT[v][0]}</span><h2>{k}. {e(m["title"])}</h2>
<p class="mut">{e(m["format"])} · {e(m["situation"])} · 상대 {e(m["b"])} · {len(m["lines"])}줄</p><p class="tw"><b>반전</b> <span class="vm">{e(m["twist"])}</span><span class="vf">{e(f["twist"])}</span></p></header>
<div class="dlg">{rows}</div>
<div class="note"><b>읽으며 본 점</b><ul>{"".join(f"<li>{e(x)}</li>" for x in notes)}</ul></div>
<div class="ws"><b>넣으라고 한 낱말</b> {ws}</div></article>''')
    css = (ROOT / 'tools/review/progress_style.css').read_text(encoding='utf-8')
    extra = '''
article{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;display:flex;flex-direction:column;gap:12px;min-width:0}
article h2{margin:6px 0 2px;font-size:18px} article p{max-width:none}
.tag{display:inline-block;color:#fff;font-size:12px;font-weight:700;padding:2px 10px;border-radius:999px}
.tw{font-size:14px} .dlg{display:flex;flex-direction:column;gap:8px}
.ln{display:flex;gap:10px;align-items:flex-start;max-width:86%} .ln.B{align-self:flex-end;flex-direction:row-reverse;text-align:right}
.ln>b{flex:none;width:26px;height:26px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:12px;color:#fff;background:var(--c5)} .ln.B>b{background:var(--c3)}
body.f .vm,body:not(.f) .vf{display:none}
.hi.ch{text-decoration:underline;text-decoration-color:var(--c0);text-underline-offset:5px}
.pick{display:flex;gap:8px;align-items:center;flex-wrap:wrap} .pick button{font:inherit;padding:6px 14px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--fg);cursor:pointer} .pick button[aria-pressed=true]{background:var(--c5);color:#fff;border-color:var(--c5)}
.pick button:focus-visible{outline:2px solid var(--c3);outline-offset:2px}
.ln>div{background:var(--bg);border:1px solid var(--line);border-radius:10px;padding:8px 12px;min-width:0}
.ln .hi{font-size:18px;font-weight:600;line-height:1.5} .rd{font-size:12px;color:var(--mut)} .ko{font-size:14px} .f{font-size:12px;color:var(--mut);margin-top:4px}
.note{border-left:3px solid var(--c1);padding:2px 0 2px 12px;font-size:14px} .note ul{margin:4px 0 0;padding-left:18px}
.ws{font-size:13px;display:flex;flex-wrap:wrap;gap:6px;align-items:center} .w{border:1px solid var(--line);border-radius:6px;padding:1px 8px;font-family:var(--vi)} .w i{font-style:normal;font-family:var(--kr);color:var(--mut);font-size:12px}
.w.out{opacity:.5;text-decoration:line-through;text-decoration-thickness:1px}
.sum{display:flex;flex-wrap:wrap;gap:8px} .sum a{text-decoration:none;color:var(--fg);border:1px solid var(--line);background:var(--card);border-radius:8px;padding:6px 10px;font-size:13px}
'''
    idx = ''.join(f'<a href="#e{k:02d}"><span class="dot {VERDICT[NOTES[k][0]][1]}"></span>{k}</a>' for k in sorted(NOTES))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>힌디어 L1 회화 리뷰</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;600;800&family=Noto+Sans+KR:wght@400;500;700;900&display=swap">
<style>
{css}{extra}</style></head><body><main>
<header><h1>힌디어 L1 회화 리뷰</h1>
<p class="mut">2026년 12월 2일 · 새로 쓴 L1 채팅 회화 {len(cards)}편입니다(8줄, 언어교류 앱에서 학습자 A 와 인도 사람 B 가 주고받는 글). 남자판은 Gemini 가 한 편씩 쓴 그대로입니다. 편마다 제가 읽으며 본 점과 판정을 붙였습니다. 리뷰가 끝난 편만 앱에 넣습니다.</p></header>
<section><h2>한눈에</h2>
<p>쓸 만함 {cnt["ok"]}편 · 몇 줄만 다시 {cnt["fix"]}편 · 다시 쓰기 {cnt["redo"]}편.</p>
<p class="mut">학습자 이름은 남자 알렉스, 여자 스텔라입니다(나라는 밝히지 않음). 남자판과 여자판은 따로 저장한 두 벌이고, 여자판은 같은 대화에서 달라지는 줄만 손으로 고쳤습니다. 일곱 편(1·2·3·5·6·7·9)은 한 편씩 다시 쓴 판이고 4·8·10편은 처음 판입니다. 흐린 낱말은 넣으라고 했지만 대화에 안 나온 낱말입니다 — 자연스러운 말이 먼저라 빼도 됩니다.</p>
<div class="pick"><span class="mut">학습자</span><button id="pm" aria-pressed="true">남자 · 알렉스</button><button id="pf" aria-pressed="false">여자 · 스텔라</button><span class="mut">여자를 고르면 달라지는 줄에 밑줄이 보입니다.</span></div>
<div class="sum">{idx}</div></section>
{"".join(cards)}
</main>
<script>
const set = f => {{ document.body.classList.toggle('f', f); pm.setAttribute('aria-pressed', !f); pf.setAttribute('aria-pressed', f); try {{ localStorage.setItem('hi_l1_f', f ? '1' : '') }} catch (e) {{}} }};
pm.onclick = () => set(false); pf.onclick = () => set(true);
try {{ if (localStorage.getItem('hi_l1_f')) set(true) }} catch (e) {{}}
</script></body></html>
''', encoding='utf-8')
    print(OUT, OUT.stat().st_size // 1024, 'KB', cnt)


if __name__ == '__main__':
    main()
