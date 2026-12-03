#!/usr/bin/env python3
"""L1 새 회화 리뷰 페이지(아직 안 본 편만, 10편마다) — Gemini 가 쓴 그대로 보여 주고 Claude 가 읽으며 본 점을 편마다 적는다.
  python3 tools/review/l1_review_hi.py [--out <파일.html>]   읽는 것: data/review/l1chat/e<NN>_gemini.md · plan.json · NOTES(아래)
문장은 고치지 않는다(쓰는 것은 Gemini). 사용자 리뷰 뒤에만 앱에 넣는다."""
import html
import hashlib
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
    2: ('ok', ['반전(둘 다 같은 라면)이 또렷하고 쉽습니다.', '7번째 줄 「이 사람도 매기를 먹고 있네」는 혼잣말처럼 들립니다.', '「매기」는 실제 라면 상표입니다 — 앱에 넣을 때 「라면(नूडल्स)」으로 바꾸는 것이 안전합니다.']),
    3: ('ok', ['「아이」가 강아지였다는 반전을 A 가 직접 밝혀 앞뒤가 맞습니다.', '7번째 줄 「रात तक」(밤까지 내 옆에서 자)는 「रात को」가 자연스럽습니다. 마지막 줄에 로마자 haha 가 있습니다.']),
    4: ('ok', ['처음 판 그대로. 쉽고 자연스럽습니다.', '3번째 줄 「재밌네, 사람들 비 맞잖아」가 조금 뜬금없습니다.']),
    5: ('ok', ['새 프롬프트(자연스러움 먼저)로 다시 쓴 판. 짧고 쉽고 앞뒤가 맞습니다.', '마지막 줄 「शुभ रात्रि」는 조금 격식 있는 밤 인사입니다(친구끼리는 「गुड नाइट」도 흔함).']),
    6: ('fix', ['새 프롬프트로 다시 쓴 판. 말은 자연스럽습니다.', '앞뒤가 조금 안 맞습니다 — 둘 다 「일한다」고 해 놓고 뒤에서 「학생」이라고 합니다. 로한은 「수업 끝나고 일해」라 통하지만 알렉스 쪽은 설명이 없습니다.', '줄이 깁니다(व्यस्त·प्रोजेक्ट).']),
    7: ('ok', ['새 프롬프트로 다시 쓴 판. 「고마워」를 배우자마자 써먹는 반전이 자연스럽게 나옵니다.', '첫 줄이 조금 이상합니다 — 「고마워」를 어떻게 말하냐고 물으면서 답(धन्यवाद·शुक्रिया)을 이미 말합니다.', '6번째 줄 「इस्तेमाल कर दिया」(써먹었네)는 L1 폭을 넘지만 자연스러운 말입니다.']),
    8: ('ok', ['처음 판 그대로. 반전이 대화 안에서 일어나고 앞뒤가 맞습니다.', '마지막 줄 「커피 만들자(बनाते हैं)」는 「마시자(पीते हैं)」가 자연스럽습니다.']),
    9: ('fix', ['새 프롬프트로 다시 쓴 판. 짧고 쉽습니다.', '4번째 줄에서 아르준이 무슨 노래인지 듣지도 않고 「나도 그 노래 듣고 있어」라고 합니다 — 노래를 한 번 밝히는 줄이 있어야 앞뒤가 맞습니다.', '그 앞 판에는 실제 영화 제목이 들어가 버렸습니다(공개 저장소라 지움).']),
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


# 리뷰 칸(사용자 2026-12-02 「리뷰칸을 만들어줘야 리뷰를 할 수 있어」) — 편마다 판정 버튼 + 메모. 아티팩트 db 의 reviews/e<NN> 에 저장되고
# Claude 가 db_list 로 읽는다. rev = 그 편 대사의 짧은 지문: 대사를 다시 쓰면 달라져서 「앞선 판에 남긴 리뷰」로 표시된다.
REVIEW_JS = r"""
(async () => {
  const LAB = {ok: '넣어', fix: '고쳐', redo: '다시 써'};
  const boxes = [...document.querySelectorAll('.rv')], state = {}, chain = {}, timer = {};
  const top = document.getElementById('rvst');
  let db = null;
  const paint = b => {
    const k = b.dataset.ep, d = state[k] || {};
    b.querySelectorAll('button[data-v]').forEach(x => x.setAttribute('aria-pressed', String(x.dataset.v === d.verdict)));
    const ta = b.querySelector('textarea');
    if (document.activeElement !== ta) ta.value = d.note || '';
    b.querySelector('.old').hidden = !(d.rev && d.rev !== b.dataset.rev && (d.verdict || d.note));
  };
  const say = (b, t) => { b.querySelector('.st').textContent = t; };
  const save = b => {
    const k = b.dataset.ep, d = state[k] = {verdict: (state[k] || {}).verdict || '', note: b.querySelector('textarea').value.trim(), rev: b.dataset.rev, title: b.dataset.title, at: new Date().toISOString()};
    try { localStorage.setItem('hi_l1_rv_' + k, JSON.stringify(d)); } catch (e) {}
    paint(b);
    if (!db) { say(b, '이 기기에만 저장됨'); return; }
    say(b, '저장 중…');
    chain[k] = (chain[k] || Promise.resolve()).then(() => db.doc('reviews/' + k).set(d)).then(() => say(b, '저장됨'), () => say(b, '저장 실패 — 이 기기에만 남음'));
  };
  boxes.forEach(b => {
    const k = b.dataset.ep;
    try { const d = JSON.parse(localStorage.getItem('hi_l1_rv_' + k) || 'null'); if (d) state[k] = d; } catch (e) {}
    paint(b);
    b.querySelectorAll('button[data-v]').forEach(x => x.onclick = () => { const d = state[k] = state[k] || {}; d.verdict = d.verdict === x.dataset.v ? '' : x.dataset.v; save(b); });
    const ta = b.querySelector('textarea');
    ta.oninput = () => { say(b, '쓰는 중…'); clearTimeout(timer[k]); timer[k] = setTimeout(() => save(b), 1500); };
    ta.onblur = () => { if (timer[k]) { clearTimeout(timer[k]); timer[k] = 0; save(b); } };
  });
  document.getElementById('rvall').onclick = () => {
    const out = document.getElementById('rvout');
    out.value = boxes.map(b => { const d = state[b.dataset.ep] || {}; return b.dataset.n + '편: ' + (LAB[d.verdict] || '판정 없음') + (d.note ? ' — ' + d.note : ''); }).join('\n');
    out.hidden = false; out.focus(); out.select();
  };
  const slow = setTimeout(() => { top.textContent = '저장소에 아직 연결되지 않았습니다. 적은 내용은 이 기기에 남습니다.'; }, 10000);
  try { db = window.claude && await window.claude.use('db'); } catch (e) { db = null; }
  if (!db) { clearTimeout(slow); top.textContent = '저장소를 쓸 수 없는 화면입니다. 적은 내용은 이 기기에만 남으니 「리뷰 모아 보기」로 복사해 주세요.'; return; }
  db.collection('reviews').onSnapshot(snap => {
    if (!snap.metadata.fromCache) { clearTimeout(slow); top.textContent = '적으면 바로 저장되고, Claude 가 읽습니다.'; }
    snap.docs.forEach(x => {
      const b = boxes.find(y => y.dataset.ep === x.id), d = x.data();
      if (!b || !d || x.metadata.hasPendingWrites || timer[x.id]) return;
      if (!state[x.id] || String(d.at || '') >= String(state[x.id].at || '')) { state[x.id] = {verdict: String(d.verdict || ''), note: String(d.note || ''), rev: String(d.rev || ''), at: String(d.at || '')}; paint(b); }
    });
  }, () => { clearTimeout(slow); top.textContent = '저장소 연결이 끊겼습니다. 적은 내용은 이 기기에 남습니다.'; });
})();
"""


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
<div class="ke"><b>핵심 표현</b>{"".join(f'<p><span class="hi" lang="hi">{e(x["tl"])}</span> <span class="rd">{e(x["rd"])}</span> — {e(x["ko"])}<span class="mut"> · {e(x["use"])}</span></p>' for x in m.get("keys", []))}</div>
<div class="note"><b>읽으며 본 점</b><ul>{"".join(f"<li>{e(x)}</li>" for x in notes)}</ul></div>
<div class="ws"><b>넣으라고 한 낱말</b> {ws}</div>
<div class="rv" data-ep="e{k:02d}" data-n="{k}" data-rev="{hashlib.sha1(text.encode()).hexdigest()[:8]}" data-title="{e(m["title"])}"><b>내 리뷰</b>
<div class="rvb"><button data-v="ok" aria-pressed="false">넣어</button><button data-v="fix" aria-pressed="false">고쳐</button><button data-v="redo" aria-pressed="false">다시 써</button><span class="st mut" role="status"></span></div>
<p class="old mut" hidden>앞선 판에 남긴 리뷰입니다. 대사가 그 뒤 바뀌었습니다.</p>
<textarea rows="3" aria-label="{k}편 메모" placeholder="고칠 줄, 어색한 말, 바꿀 반전 등을 적어 주세요"></textarea></div></article>''')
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
.ke{margin:12px 0;font-size:14px} .ke p{margin:4px 0} .ke .hi{font-size:17px}
.rv{border:1px solid var(--line);border-radius:12px;padding:12px;margin-top:12px;background:var(--card)} .rvb{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:8px 0}
.rv button{font:inherit;padding:8px 16px;border-radius:999px;border:1px solid var(--line);background:transparent;color:var(--fg);cursor:pointer} .rv button[aria-pressed=true]{background:var(--c5);color:#fff;border-color:var(--c5)}
.rv textarea,#rvout{width:100%;box-sizing:border-box;font:inherit;padding:10px;border-radius:10px;border:1px solid var(--line);background:transparent;color:var(--fg);resize:vertical} .rv button:focus-visible,.rv textarea:focus-visible,#rvall:focus-visible{outline:2px solid var(--c3);outline-offset:2px}
#rvall{font:inherit;padding:6px 14px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--fg);cursor:pointer}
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
<p class="mut">학습자 이름은 남자 알렉스, 여자 스텔라입니다(나라는 밝히지 않음). 남자판과 여자판은 따로 저장한 두 벌이고, 여자판은 같은 대화에서 달라지는 줄만 손으로 고쳤습니다. 5·6·7·9편은 「자연스러운 대화가 가장 중요, 낱말은 억지로 넣지 말 것」으로 바꾼 프롬프트로 다시 쓴 판입니다. 흐린 낱말은 넣으라고 했지만 대화에 안 나온 낱말입니다.</p>
<div class="pick"><span class="mut">학습자</span><button id="pm" aria-pressed="true">남자 · 알렉스</button><button id="pf" aria-pressed="false">여자 · 스텔라</button><span class="mut">여자를 고르면 달라지는 줄에 밑줄이 보입니다.</span></div>
<div class="sum">{idx}</div>
<p class="mut" id="rvst" role="status">리뷰 저장소 연결 중…</p><div class="pick"><button id="rvall">리뷰 모아 보기</button><span class="mut">편마다 아래 「내 리뷰」 칸에 판정과 메모를 남겨 주세요.</span></div><textarea id="rvout" rows="10" readonly hidden aria-label="리뷰 모음"></textarea></section>
{"".join(cards)}
</main>
<script>
const set = f => {{ document.body.classList.toggle('f', f); pm.setAttribute('aria-pressed', !f); pf.setAttribute('aria-pressed', f); try {{ localStorage.setItem('hi_l1_f', f ? '1' : '') }} catch (e) {{}} }};
pm.onclick = () => set(false); pf.onclick = () => set(true);
try {{ if (localStorage.getItem('hi_l1_f')) set(true) }} catch (e) {{}}
{REVIEW_JS}</script></body></html>
''', encoding='utf-8')
    print(OUT, OUT.stat().st_size // 1024, 'KB', cnt)


if __name__ == '__main__':
    main()
