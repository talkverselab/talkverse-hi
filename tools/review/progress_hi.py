#!/usr/bin/env python3
"""「힌디어 절벽구간과 진행률」 페이지 만들기 — 베트남어 페이지(~/talkverse/_shared/cliff_progress_sample_vi.html)와 같은 차례·표·그래프.

  python3 tools/review/progress_hi.py [--pop 2000] [--confirmed] [--out <파일.html>]
  ① 레벨의 뜻과 회화 목표 ② 레벨별 낱말 목표 ③ 구간 표·끊는 법·구간별 특징(+고를 안) ④ 그래프 3개 ⑤ 낱말 목록
소수언어라 L3 까지. 끊는 법 = 표 길이(--pop) 합을 100%로 55·60% / 나머지 55% / 60% / 60%.
읽는 것: data/freq/hi_lemma_freq.csv · dialogue_token_ranks.json · l0_token_ranks.json(tools/freq/token_ranks.py), 단어장 assets/data/freq/hi_words.csv.
구간을 사용자가 정하면 --pop 값을 맞추고 --confirmed 를 붙인다. 회화를 레벨에 나눠 담으면 LEVEL_OF 를 채운다.
"""
import csv
import glob
import html
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from rd_hi import convert as rd  # noqa: E402

POP = int(sys.argv[sys.argv.index('--pop') + 1]) if '--pop' in sys.argv else 2000
CONFIRMED = '--confirmed' in sys.argv
OUT = Path(sys.argv[sys.argv.index('--out') + 1]) if '--out' in sys.argv else ROOT / 'build/progress_hi.html'
NAMES = ['L0', 'L1', 'L2', 'L3']  # L0A·L0B 는 L0 하나로 보인다(사용자 12-03, uk 전달) — 끊는 셈(55·60%)은 그대로
COL = ['c0', 'c2', 'c3', 'c5']
RV_URL = 'https://claude.ai/artifact/HkS2N6uFgkKk1d3vA2jBU8'  # L1 회화 리뷰 아티팩트
PLAN = {'L1': (10, 8), 'L2': (40, 12)}  # 새로 쓰는 회화: 편 수 · 턴 수. 사용자 확정(hi 창 12-02 「L1회화를 줄이고 L2를 늘려야겠네」 → Claude 제안 10·40 에 「니제안」) — 소수언어 공통 20·30 과 다름
LEVEL_OF = {}  # 옛 회화 중 L1·L2 에 남길 편 id → 'L1'|'L2'. 비어 있으면 66편 모두 L3.
DOMAIN = [('여행', ['travel']), ('생활', ['life', 'survival']), ('연애', ['love']), ('친구·문화', ['friends', 'culture']), ('일·공부', ['work', 'study'])]
ISLAND_KO = {'travel': '여행', 'life': '생활', 'survival': '서바이벌', 'love': '사랑', 'friends': '친구', 'culture': '문화', 'work': '일', 'study': '학업'}

def TOP_CONV():  # 맨 위 한 줄(사용자 12-03 uk 전달) — 새 회화 목표 L1 10 + L2 40
    l1 = len(_json(ROOT / 'data/review/l1gemma/l1_m.json').get('episodes', []))
    l2 = len(_json(ROOT / 'data/review/l2gemma/l2_m.json').get('episodes', []))
    tot = PLAN['L1'][0] + PLAN['L2'][0]
    return f'다 씀 {l1 + l2}편' if l1 + l2 >= tot else f'쓰는 중 {l1 + l2}/{tot}편(L1 {l1}/{PLAN["L1"][0]} · L2 {l2}/{PLAN["L2"][0]} — L2 는 밑글 40편을 다 쓰고 바꿔쓰기·검토 중)'


STATUS = {
    'top_build': '38 끝(https://apps.talkverse.uk/Bt9EU/964) — 새 L1 10편·L2 40편이 든 빌드',
  # 2026-12-03 — 손으로 적는 상태(공개 페이지 규칙: 도구·자료 이름은 쓰지 않는다)
    'l0': '검수 모델 검수 끝 · 녹음은 며칠 뒤 한꺼번에(그때까지 기기 음성)',
    'audio': '녹음 있는 줄 0 · 전부 기기 음성 · 녹음 대기: L0 문장 200줄 + 여성판 31줄(검수가 끝나는 대로), 시험 녹음 3편은 사용자 청취 대기',
    'art': '서버 낱말 그림 표 1,557줄(11월 확인, 앱이 내려받아 씀 — 지금 수는 다시 세지 않음) · L0 그림은 사용자가 말할 때까지 그리지 않음 · 장면 그림은 새 회화가 앱에 들어간 뒤',
    'build': '안드로이드 빌드 36(12월 3일, 화면 언어 21개 · 뜻풀이 없는 언어는 영어로) · iOS 는 멈춤',
    'todo': '① 새 L1 10편을 리뷰 페이지에 올릴지 ② iOS 빌드 다시 시작 ③ L2 이상 무료 다섯 편을 정규과정 안에서도 열지 ④ 발음 설명의 한글 자모 견줌을 언어별로 다시 쓸지',
}


def _json(p):
    try:
        return json.load(open(p, encoding='utf-8'))
    except (FileNotFoundError, ValueError):
        return {}


n = lambda x: f'{x:,}'  # noqa: E731
e = html.escape


def ends(f, start, targets):
    base, s, out, ti = sum(f[start:]), 0, [], 0
    for i in range(start, len(f)):
        s += f[i]
        while ti < len(targets) and s / base * 100 >= targets[ti]:
            out.append(i)
            ti += 1
    return out


def cut(f0, pop):
    f = f0[:pop]
    a, b = ends(f, 0, [55, 60])
    (l1,) = ends(f, b, [55])
    (l2,) = ends(f, l1, [60])
    (l3,) = ends(f, l2, [60])
    return [a, b, l1, l2, l3]


def meter(c, num, den):
    p = round(num / den * 100) if den else 0
    return f'<td class="m"><div class="mt"><span class="{c}" style="width:{min(p, 100)}%"></span></div><span class="mv">{n(num)}/{n(den)} · {p}%</span></td>'


def main():
    L = [(r['word'], int(r['freq'])) for r in csv.DictReader(open(ROOT / 'data/freq/hi_lemma_freq.csv', encoding='utf-8'))]
    f0 = [c for _, c in L]
    tot = sum(f0)
    E = cut(f0, POP)
    S = [0] + E  # 구간 시작(0 기준)
    cur = {r['word']: r for r in csv.DictReader(open(ROOT / 'assets/data/freq/hi_words.csv', encoding='utf-8-sig'))}
    excluded = lambda r: L[r - 1][0] not in cur  # noqa: E731  단어장에 없는 말 = 이름·분석기가 만든 조각
    band = lambda r: next((i for i, x in enumerate(E) if r <= x), 5) if r else 5  # noqa: E731
    lev = lambda r: max(0, band(r) - 1) if band(r) < 5 else 4  # noqa: E731  0=L0 1=L1 2=L2 3=L3 4=밖

    dlg = json.load(open(ROOT / 'data/freq/dialogue_token_ranks.json'))
    l0s = json.load(open(ROOT / 'data/freq/l0_token_ranks.json'))
    meta = {}
    for p in glob.glob(str(ROOT / 'assets/data/dialogues/R[0-4]/*/*.json')):
        d = json.load(open(p, encoding='utf-8'))
        meta[d['id']] = d
    ep_level = {i: LEVEL_OF.get(i, 'L3') for i in meta}
    count = {k: sum(1 for v in ep_level.values() if v == k) for k in ('L1', 'L2', 'L3')}
    seen_l0 = {r for _, rs in l0s for r in rs if r}
    seen_ep = {k: {r for i, _, rs in dlg if ep_level[i] == k for r in rs if r} for k in ('L1', 'L2', 'L3')}
    seen_any = {r for _, _, rs in dlg for r in rs if r}
    toks = [r for _, _, rs in dlg for r in rs]
    E4, S4 = E[1:], [0] + E[1:4]  # 보이는 구간 넷(L0 = 1~E[1])
    known = [round(sum(1 for r in toks if 0 < r <= x) / len(toks) * 100, 1) for x in E4]

    # 레벨별 낱말(L0 = L0A+L0B)
    lv_rng = [(1, E[1]), (E[1] + 1, E[2]), (E[2] + 1, E[3]), (E[3] + 1, E[4])]
    lv_name, lv_col = ['L0', 'L1', 'L2', 'L3'], ['c0', 'c2', 'c3', 'c5']
    learn = [[r for r in range(a, b + 1) if not excluded(r)] for a, b in lv_rng]
    excl = [[r for r in range(a, b + 1) if excluded(r)] for a, b in lv_rng]
    cum_seen = [seen_l0, seen_l0 | seen_ep['L1'], seen_l0 | seen_ep['L1'] | seen_ep['L2'], seen_l0 | seen_ep['L1'] | seen_ep['L2'] | seen_ep['L3']]

    now = datetime.now()
    status = '사용자 확정' if CONFIRMED else '아직 확정 전(임시)'
    H = []
    H.append(f'''<header><h1>힌디어 절벽구간과 진행률</h1>
<p class="mut">{now.year}년 {now.month}월 {now.day}일 {now:%H:%M} 기준입니다. 힌디어는 소수언어라 L3 까지 가르칩니다. 구간은 {status}입니다 — 이 페이지는 표 길이 상위 {n(POP)}개 안(L0 1~{E[1]}위 · L1 ~{n(E[2])} · L2 ~{n(E[3])} · L3 ~{n(E[4])}위, 낱말 기본형 단위)으로 그렸고, 다른 안은 아래 「고를 안」 표에 있습니다. 회화는 {len(meta)}편, 「자주 쓰는 문장」은 {len(l0s)}개입니다.</p>
<p><b>회화:</b> {TOP_CONV()}</p><p><b>빌드:</b> {STATUS['top_build']}</p></header>''')

    # ⓪ 지금 상태 — 손으로 적는 값은 STATUS 에(바뀌면 여기만 고친다)
    cat = _json(ROOT / 'tool/usage_catalog.json').get('pages', [])
    free_ep = sum(1 for d in meta.values() if d.get('free'))
    ui_n = len(_json(ROOT / 'assets/data/i18n/en.json').get('s', {}))
    ui_src = len(_json(ROOT / 'data/i18n/ui_src.json').get('s', []))
    gl_langs = sorted(x.name for x in (ROOT / 'data/i18n/content_tr').glob('*') if x.is_dir())
    gl_n = sum(len(_json(x)) for x in (ROOT / 'data/i18n/content_src').glob('*.json'))
    st = [('회화', f'앱에 {len(meta)}편(다시 쓰기 대기) · 새 L1 {len(_json(ROOT / "data/review/l1gemma/l1_m.json").get("episodes", []))}편은 검수 모델 검수까지 끝, 사용자 리뷰 전이라 앱에는 아직 없음 · 새 L2 0/{PLAN["L2"][0]}편'),
          ('L0 자주 쓰는 문장', f'{len(l0s)}문장 앱에 게시 · ' + STATUS['l0']),
          ('무료 범위', f'L0 전부 · L1 절반 · L2 이상 다섯 편씩 = 회화 {free_ep}/{len(meta)}편 무료 · 화면 목록 {len(cat)}쪽(무료 {sum(1 for x in cat if x.get("tier") == "free")} · 유료 {sum(1 for x in cat if x.get("tier") == "pro")})'),
          ('화면 언어', f'한국어 + 20개 언어 — 화면 문구 {ui_n}/{ui_src}문장 번역(20개 언어 모두) · 학습 자료 뜻풀이 {n(gl_n)}문장은 {len(gl_langs)}개 언어({", ".join(gl_langs)})만'),
          ('음성', STATUS['audio']), ('낱말 그림', STATUS['art']), ('마지막 빌드', STATUS['build']), ('사용자가 정할 것', STATUS['todo'])]
    H.append('<section><h2>지금 상태</h2>\n<div class="tw"><table><tbody>' + ''.join(f'<tr><th>{k}</th><td class="tx">{v}</td></tr>' for k, v in st) + '</tbody></table></div></section>')

    # ① 레벨의 뜻과 회화 목표
    rows = [f'<tr><th><span class="dot c0"></span>L0</th><td class="tx">화자들이 가장 많이 쓰는 문장</td><td class="tx">자주 쓰는 문장</td><td>문장 {len(l0s)}개</td><td class="m">—</td><td class="tx">기기 TTS</td></tr>']
    for k, c, mean, form in (('L1', 'c2', '챗으로 갈 수 있는 교두보', '짧은 채팅(8턴)'), ('L2', 'c3', '친구를 만들 수 있는 교두보', '연애 위주의 긴 채팅·대화(12턴)')):
        goal = PLAN[k][0]
        rows.append(f'<tr><th><span class="dot {c}"></span>{k}</th><td class="tx">{mean}</td><td class="tx">{form}</td><td>{count[k]}편<span class="sub">옛 {count[k]} · 새 0</span></td>'
                    f'<td class="m"><div class="mt"><span class="{c}" style="width:0%"></span></div><span class="mv">0/{goal} · 0%</span></td><td class="tx">기기 TTS</td></tr>')
    rows.append(f'<tr><th><span class="dot c5"></span>L3</th><td class="tx">일상 회화 가능</td><td class="tx">도메인별 장면 회화(턴 수 제한 없음)</td><td>{count["L3"]}편<span class="sub">옛 {count["L3"]} · 새 0</span></td><td class="m">—</td><td class="tx">기기 TTS</td></tr>')
    # ①-2 새 회화 리뷰 진행률 — 쓴 편(l1_m.json) · Claude 판정(l1_review_hi.NOTES) · 사용자 리뷰(리뷰 아티팩트 db 를 읽어 적어 둔 reviews.json)
    def _load(p, key=None):
        try:
            d = json.load(open(p, encoding='utf-8'))
            return d[key] if key else d
        except FileNotFoundError:
            return [] if key else {}
    LC = ROOT / 'data/review/l1gemma'  # 12-03 부터: Claude 밑글 → 젬마 바꿔 말하기 → Claude 검토 → Gemini 검수
    written = {'L1': len(_load(LC / 'l1_m.json', 'episodes')), 'L2': len(_load(ROOT / 'data/review/l2gemma/l2_m.json', 'episodes'))}
    claude_ok = {'L1': len(list(LC.glob('e??_gcheck.md'))), 'L2': 0}  # Gemini 검수까지 끝난 편
    urev = _load(LC / 'reviews.json')  # 새 10편에 대한 사용자 리뷰(리뷰 페이지에 다시 올린 뒤부터 쌓임)
    udone = {'L1': sum(1 for v in urev.values() if v.get('verdict')), 'L2': 0}
    uok = {'L1': sum(1 for v in urev.values() if v.get('verdict') == 'ok'), 'L2': 0}
    cov = _load(LC / 'coverage.json').get('bands', {})
    cv_rows = ''.join(f'<tr><th><span class="dot {c}"></span>{k}</th><td>{n(v["words"])}</td>{meter(c, v["in_l1chat"], v["words"])}{meter(c, v["with_l0"], v["words"])}</tr>'
                      for (k, c) in (('L0', 'c0'), ('L1', 'c2'), ('L2', 'c3'), ('L3', 'c5')) for v in [cov.get(k)] if v)
    COVER = ('<h2 style="margin-top:22px">새 L1 회화 10편이 덮는 낱말(어림셈)</h2><div class="tw"><table><thead><tr><th>구간</th><th>낱말 수</th>'
             '<th style="text-align:left">새 L1 회화에 나온 낱말</th><th style="text-align:left">L0 문장까지 합쳐 만난 낱말</th></tr></thead><tbody>' + cv_rows + '</tbody></table></div>'
             '<p class="mut" style="margin-top:10px">기본형 분석 없이 낱말 앞부분을 맞춰 센 어림값입니다. 자연스러움을 낱말 폭보다 먼저 두어, L1 회화에 L2·L3 낱말도 섞여 있습니다.</p>') if cv_rows else ''
    rv_rows = ''.join(f'<tr><th><span class="dot {c}"></span>{k}</th><td>{PLAN[k][0]}편</td>{meter(c, written[k], PLAN[k][0])}{meter(c, claude_ok[k], PLAN[k][0])}{meter(c, udone[k], PLAN[k][0])}{meter(c, uok[k], PLAN[k][0])}{meter(c, 0, PLAN[k][0])}</tr>'
                      for k, c in (('L1', 'c2'), ('L2', 'c3')))
    REVIEW_SEC = ('<section><h2>새 회화 리뷰 진행률</h2>\n<div class="tw"><table><thead><tr><th>레벨</th><th>목표</th><th style="text-align:left">쓴 편(밑글 → 바꿔쓰기 모델)</th><th style="text-align:left">검수 모델 검수 끝난 편</th>'
                  '<th style="text-align:left">사용자 리뷰한 편</th><th style="text-align:left">「넣어」 받은 편</th><th style="text-align:left">앱에 넣은 편</th></tr></thead><tbody>' + rv_rows + '</tbody></table></div>\n'
                  f'<p style="margin-top:10px"><a href="{RV_URL}">L1 회화 리뷰 페이지 열기</a> — 지금 리뷰 페이지에는 옛 원고가 올라 있습니다. 새 10편은 아직 올리지 않았고, 올리면 편마다 「내 리뷰」 칸의 판정(넣어·고쳐·다시 써)이 여기 숫자에 반영됩니다.</p>'
                  '<p class="mut">순서는 밑글을 씀 → 바꿔쓰기 모델이 줄마다 바꿔 말함 → 고름 → 검수 모델 검수 → 사용자 리뷰 → 「넣어」 받은 편만 앱에 넣음 → 그 뒤 장면 그림입니다. L2 는 L1 리뷰가 끝난 뒤 쓰기 시작합니다. 이 페이지는 다시 만들 때의 숫자이며 저절로 바뀌지 않습니다.</p>' + COVER + '</section>')
    dom = []
    for name, isl in DOMAIN:
        ids = [i for i, d in meta.items() if d['island'] in isl and ep_level[i] == 'L3']
        parts = ' · '.join(f"{ISLAND_KO[x]} {sum(1 for i in ids if meta[i]['island'] == x)}" for x in isl)
        dom.append(f'<tr><th>{name}</th><td>{len(ids)}편</td><td class="tx">{parts}</td></tr>')
    H.append('<section><h2>레벨의 뜻과 회화 목표</h2>\n<div class="tw"><table><thead><tr><th>레벨</th><th style="text-align:left">뜻</th><th style="text-align:left">형식</th><th>지금 있는 것</th><th style="text-align:left">새로 쓰는 회화 / 목표</th><th style="text-align:left">음성</th></tr></thead><tbody>'
             + ''.join(rows) + '</tbody></table></div>\n'
             '<p class="mut" style="margin-top:10px">옛 회화 66편은 장면을 먼저 정하고 쓴 것이라 지금은 모두 L3 에 두었습니다. L1·L2 에 남길 만한 편은 구간이 정해진 뒤에 고릅니다. L1(10편 × 8턴)과 L2(40편 × 12턴)는 절벽구간 낱말에 맞춰 새로 씁니다. 새 회화는 아직 쓰기 시작하지 않았습니다. 힌디어는 녹음이 없어 모든 대사와 문장을 기기 TTS 로 읽습니다.</p>\n'
             '<h2 style="margin-top:22px">L3 도메인별 편 수(임시)</h2><div class="tw"><table><thead><tr><th>도메인</th><th>편 수</th><th style="text-align:left">지금 앱의 주제</th></tr></thead><tbody>'
             + ''.join(dom) + '</tbody></table></div>\n<p class="mut" style="margin-top:10px">도메인 묶음의 이름과 개수는 아직 정해지지 않아 다른 언어의 다섯 주제를 임시로 썼습니다.</p></section>')

    H.append(REVIEW_SEC)
    # ② 레벨별 낱말 목표
    rows = []
    for i, k in enumerate(lv_name):
        c = lv_col[i]
        if i == 0:
            a = b = f'문장 {len(l0s)}개'
        else:
            new = PLAN.get(k, (0, 0))[0]
            a = f'{count[k]}편'
            b = f'{count[k] + new}편<span class="sub">옛 {count[k]} + 새 {new}</span>' if new else f'{count[k]}편<span class="sub">그대로</span>'
        met = len(set(learn[i]) & cum_seen[i])
        anyw = len(set(learn[i]) & (seen_any | seen_l0))
        rows.append(f'<tr><th><span class="dot {c}"></span>{k}</th><td>{a}</td><td>{b}</td><td>{n(len(learn[i]))}</td><td>{len(excl[i])}</td><td>—</td>'
                    + meter(c, met, len(learn[i])) + f'<td>{n(len(learn[i]) - met)}</td>' + meter(c, anyw, len(learn[i])) + '</tr>')
    H.append('<section><h2>레벨별 낱말 목표</h2>\n<div class="tw"><table><thead><tr><th>레벨</th><th>회화 편 수(지금)</th><th>회화 편 수(예정)</th><th>학습 낱말</th><th>제외</th><th>목표(95%)</th><th style="text-align:left">그 레벨까지 배우면서 만나는 낱말 / 학습 낱말</th><th>아직 못 만나는 낱말</th><th style="text-align:left">전체 회화·문장 어디에든 나오는 낱말</th></tr></thead><tbody>'
             + ''.join(rows) + '</tbody></table></div>\n'
             '<p class="mut" style="margin-top:10px">「그 레벨까지 배우면서 만나는 낱말」은, 예를 들어 L1 줄이면 L0 문장과 L1 회화를 모두 공부한 사람이 L1 학습 낱말 가운데 한 번이라도 본 낱말 수입니다. 지금은 L1·L2 회화가 없어 L0 문장에서 만난 낱말만 셉니다. 소수언어에 95% 목표를 둘지는 아직 정해지지 않아 목표 칸은 비워 두었습니다. 「제외」는 단어장에 뜻이 없는 말(사람 이름, 분석기가 잘못 만든 조각)입니다. 낱말은 빈도표를 만든 것과 같은 분석기로 기본형으로 바꿔 셌고, 분석기가 틀린 기본형을 내는 낱말은 못 만난 것으로 세어져 실제보다 조금 낮게 나옵니다.</p></section>')

    # ③ 구간
    share = [sum(f0[S4[i]:E4[i]]) / tot * 100 for i in range(4)]
    cum = [sum(f0[:x]) / tot * 100 for x in E4]
    bars = ('<div class="bars" style="margin-top:6px"><span class="lab">낱말 수</span><div class="bar">'
            + ''.join(f'<span class="{COL[i]}" style="flex:{E4[i] - S4[i]}" title="{NAMES[i]}"></span>' for i in range(4))
            + '</div><span class="lab">덮는 몫</span><div class="bar">'
            + ''.join(f'<span class="{COL[i]}" style="flex:{share[i]:.1f}" title="{NAMES[i]}"><b>{NAMES[i]}</b></span>' for i in range(4))
            + f'<span class="rest" style="flex:{100 - cum[3]:.1f}"></span></div></div>')
    rows = ''.join(f'<tr><th><span class="dot {COL[i]}"></span>{NAMES[i]}</th><td>{n(S4[i] + 1)}~{n(E4[i])}위</td><td>{n(E4[i] - S4[i])}</td><td>{share[i]:.1f}%p</td><td>{cum[i]:.1f}%</td>'
                   f'<td>{share[i] / (E4[i] - S4[i]) * 100:.1f}</td><td class="grp">{known[i]}%</td></tr>' for i in range(4))

    def sample(i, k=8):
        ws = [r for r in range(S4[i] + 1, E4[i] + 1) if not excluded(r)]
        step = max(1, len(ws) // k)
        return ' · '.join(L[r - 1][0] for r in ws[::step][:k])
    feat = [('말의 뼈대', '후치사·대명사와 「이다·있다」, 하다·가다·주다·오다·보다 같은 기본 동사, 「~도」「그러면」 같은 말. 문장마다 나오며 「자주 쓰는 문장」으로 배우는 범위입니다.'),
            ('기본 동사·형용사', '몸으로 하는 동작, 가족·시간·수, 묻는 말과 기분을 말하는 낱말입니다.'),
            ('생활 낱말', '집·음식·일·사람 사이를 말하는 낱말과 자주 쓰는 영어 차용어입니다.'),
            ('장면 낱말', '직업·감정·생각을 말하는 낱말과 장면마다 다른 물건 이름. 한 편에 한두 번만 나옵니다.')]
    frows = ''.join(f'<tr><th><span class="dot {COL[i]}"></span>{NAMES[i]}</th><td class="tx"><b>{feat[i][0]}</b></td>'
                    f'<td class="tx">{feat[i][1]} 낱말 하나가 {n(f0[S4[i]])}~{n(f0[E4[i] - 1])}번 나옵니다.</td><td class="tx hi" lang="hi">{e(sample(i))}</td></tr>' for i in range(4))
    opts = ''
    for p in (2000, 3000, 5000):
        x = cut(f0, p)
        opts += (f'<tr><th>상위 {n(p)}개{" ← 이 페이지" if p == POP else ""}</th><td>{x[1]}</td><td>{n(x[2])}</td><td>{n(x[3])}</td><td><b>{n(x[4])}</b></td>'
                 f'<td>{n(x[2] - x[1])} · {n(x[3] - x[2])} · {n(x[4] - x[3])}</td><td>{sum(f0[:x[4]]) / tot * 100:.1f}%</td></tr>')
    H.append(f'''<h1 style="margin-top:14px">절벽구간</h1>
<section><h2>구간 — L0 · L1 · L2 · L3</h2>
{bars}
<div class="tw" style="margin-top:14px"><table><thead><tr><th>구간</th><th>빈도 순위</th><th>낱말 수</th><th>덮는 몫</th><th>전체 누적</th><th>낱말 100개당 %p</th><th class="grp">지금 회화 {len(meta)}편에서 아는 낱말(누적)</th></tr></thead><tbody>{rows}</tbody></table></div><h2 style="margin-top:22px">구간별 특징</h2><div class="tw"><table><thead><tr><th>구간</th><th style="text-align:left">성격</th><th style="text-align:left">어떤 낱말인가</th><th style="text-align:left">보기</th></tr></thead><tbody>{frows}</tbody></table></div>
<p class="mut" style="margin-top:10px">학습 범위는 1~{n(E[4])}위이고, 그 뒤는 학습범위 밖입니다. 바탕은 대사 80편, {n(tot)} 토큰, 기본형 {n(len(L))}개입니다.</p>
<p class="mut" style="margin-top:6px">끊는 법: 표 길이(상위 {n(POP)}개)의 합을 100%로 놓고 L0는 60% 직전. L1은 L0를 뺀 나머지의 55%. L2는 그 나머지의 60%. L3는 또 그 나머지의 60%. 끝 순위는 문턱을 넘기 직전 순위입니다.</p>
<h2 style="margin-top:22px">고를 안 — 표 길이에 따른 L3 끝</h2><div class="tw"><table><thead><tr><th>표 길이</th><th>L0 끝</th><th>L1 끝</th><th>L2 끝</th><th>L3 끝 = 학습 범위</th><th>L1 · L2 · L3 낱말 수</th><th>L3 까지 전체 누적</th></tr></thead><tbody>{opts}</tbody></table></div>
<p class="mut" style="margin-top:10px">구간은 {status}입니다. 견줄 값: 카자흐어 상위 2,000개 → 915, 미얀마어 909, 몽골어 상위 5,000개 → 2,130. 지금 앱 단어장은 2,000위까지 뜻과 독음이 있습니다.</p></section>''')

    # ④ 그래프(가로축 3,000 낱말까지)
    def graph(title, label, start, cuts, legend):
        f = f0[start:POP]
        base = sum(f)
        X = lambda i: 44 + (i - 1) / 2999 * 662  # noqa: E731
        Y = lambda p: 266 - p / 100 * 250  # noqa: E731
        s = f'<section><h2>{title}</h2><div class="fig"><svg viewBox="0 0 720 300" role="img" aria-label="{label}">'
        for p in (0, 20, 40, 60, 80, 100):
            s += f'<line x1="44" x2="706" y1="{Y(p):.1f}" y2="{Y(p):.1f}" class="g"/><text x="38" y="{Y(p) + 4:.1f}" class="ax" text-anchor="end">{p}%</text>'
        acc, pts, at = 0, [], {}
        for i, c in enumerate(f, 1):
            acc += c
            pct = acc / base * 100
            if i <= 120 or i % 8 == 0 or i == len(f) or (start + i) in cuts:
                pts.append(f'{X(i):.1f},{Y(pct):.1f}')
            if (start + i) in cuts:
                at[start + i] = (i, pct)
        for k, (r, (i, pct)) in enumerate(sorted(at.items())):
            s += f'<line x1="{X(i):.1f}" x2="{X(i):.1f}" y1="{Y(pct):.1f}" y2="266" class="cut"/><text x="{max(X(i), 84) + (20 if k % 2 == 0 else 26):.1f}" y="{Y(pct) + (16 if k % 2 == 0 else 30):.1f}" class="ax" text-anchor="middle">{n(r)}위 · {pct:.0f}%</text>'
        s += f'<polyline points="{" ".join(pts)}" fill="none" stroke="var(--fg)" stroke-width="2"/>'
        for r in (1, 1000, 2000, 3000):
            lab = f'{n(start + r)}위' if start else f'{n(r)}위'
            s += f'<text x="{X(r):.1f}" y="288" class="ax" text-anchor="middle">{lab}</text>'
        return s + '</svg><div class="leg">' + ''.join(f'<span><span class="dot {c}"></span>{t}</span>' for c, t in legend) + '</div></div></section>'
    H.append(graph('그래프 1 — L0 포함, 전체 낱말로', 'L0 포함', 0, {E[1]}, [('c0', 'L0'), ('c4', '그 뒤')]))
    H.append(graph(f'그래프 2 — L0 제외, {n(E[1] + 1)}위부터 남은 낱말로', 'L0 제외', E[1], {E[2]}, [('c2', 'L1'), ('c4', '그 뒤')]))
    H.append(graph(f'그래프 3 — L0 · L1 제외, {n(E[2] + 1)}위부터 남은 낱말로', 'L0·L1 제외', E[2], {E[3], E[4]}, [('c3', 'L2'), ('c5', 'L3'), ('c4', '그 뒤')]))

    # ⑤ 낱말 목록
    def tiles(a, b):
        out = []
        for r in range(a, b + 1):
            w, _ = L[r - 1]
            row = cur.get(w)
            if row:
                out.append(f'<li><span class="rk">{r}</span><span class="vi" lang="hi">{e(w)}</span><span class="rd">{e(row["reading"])}</span><span class="ko">{e(row["ko"])}</span></li>')
            else:
                out.append(f'<li class="x"><span class="rk">{r}</span><span class="vi" lang="hi">{e(w)}</span><span class="rd">{e(rd(w))}</span><span class="ko">단어장에 없는 말로 제외</span></li>')
        return ''.join(out)
    lists = ''
    for i in range(4):
        a, b = S4[i] + 1, E4[i]
        ex = sum(1 for r in range(a, b + 1) if excluded(r))
        lists += (f'<details class="lv"{" open" if i < 1 else ""}><summary><span class="dot {COL[i]}"></span><b>{NAMES[i]}</b><span class="sm">{n(a)}~{n(b)}위 · 학습 {n(b - a + 1 - ex)}개'
                  + (f' · 제외 {ex}개' if ex else '') + f'</span></summary><ul class="tiles">{tiles(a, b)}</ul></details>')
    last = min(3000, len(L))
    lists += f'<details class="lv"><summary><span class="dot c4"></span><b>학습범위 밖</b><span class="sm">{n(E[4] + 1)}~{n(last)}위</span></summary><ul class="tiles">{tiles(E[4] + 1, last)}</ul></details>'
    nex = sum(len(x) for x in excl)
    H.append(f'''<section><h2>낱말 목록 — {n(E[4])}위가 기준</h2>
<p class="mut">학습 범위 안에서 가르치지 않을 낱말 {nex}개는 지우지 않고 「단어장에 없는 말로 제외」라고 적었습니다. 사람 이름과 분석기가 잘못 만든 조각입니다. {n(E[4] + 1)}위부터는 「학습범위 밖」으로 두었고 3,000위까지 보입니다. 앱 단어장은 1,407위부터 이 표보다 순위가 1 작습니다.</p>
<div style="margin-top:14px">{lists}</div></section>''')

    css = (ROOT / 'tools/review/progress_style.css').read_text(encoding='utf-8')
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text('<title>힌디어 절벽구간과 진행률</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
                   '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;600;800&family=Noto+Sans+KR:wght@400;500;700;900&display=swap">\n'
                   f'<style>\n{css}</style><main>\n' + '\n\n'.join(H) + '\n</main>\n', encoding='utf-8')
    print(OUT, f'{OUT.stat().st_size // 1024}KB', 'ends', E, 'known', known, 'learn', [len(x) for x in learn], 'excl', [len(x) for x in excl],
          'met', [len(set(learn[i]) & cum_seen[i]) for i in range(4)])


if __name__ == '__main__':
    main()
