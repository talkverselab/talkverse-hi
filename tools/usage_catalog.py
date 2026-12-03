#!/usr/bin/env python3
"""화면 열람 목록 내보내기 → tool/usage_catalog.json (uk 가 서버에 올린다: tools/usage_catalog.sh hi <파일>). 한국어앱 것을 옮김(2026-12-01).

page ID 는 lib/data/usage_pages.dart 와 글자까지 같다. tier 는 lib/data/entitlement.dart 의 잠금 기준(assets/curriculum_hi.json):
  회화 편 ep/<id> — 무료 단계(free)에 든 편 free, 그 밖 pro · 언어감각 sense/<회차> — freeSenseLevels 급까지 free · 문법 grammar/<스텝> — freeSteps 까지 free · 나머지 free
쓰는 법: python3 tools/usage_catalog.py --build N
"""
import glob
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'assets/data'


def load(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


def main():
    build = int(sys.argv[sys.argv.index('--build') + 1]) if '--build' in sys.argv else 0
    cur = load(ROOT / 'assets/curriculum_hi.json')
    free_ids = {i for s in cur['stages'] if s.get('free') for i in s['dialogueIds']}
    pages = []
    for p in sorted(glob.glob(str(DATA / 'dialogues/R[0-4]/*/*.json'))):
        d = load(p)
        pages.append((f"ep/{d['id']}", 'free' if d.get('free', d['id'] in free_ids) else 'pro', d['title']))  # 편 파일의 free 가 먼저(2026-12-03)
    old = load(DATA / 'dialogues/L1.json')
    for e in old['episodes']:
        pages.append((f"story/{old['level']}/{e['id']}", 'free', e['title']))
    vis = 0
    for lv in load(DATA / 'grammar/sense_course.json')['levels']:
        ls = [x for x in lv['lessons'] if x.get('open') is not None or x.get('sentences') or any(q.get('sentences') for q in x.get('points') or [])]
        if not ls:
            continue
        vis += 1
        for x in ls:
            pages.append((f"sense/{x['id']}", 'free' if vis <= cur['freeSenseLevels'] else 'pro', f"{re.sub(r'^L', 'S', lv['id'])} {lv['title']} — {x['title']}"))
    steps = sorted((load(p) for p in glob.glob(str(DATA / 'grammar/lesson*.json'))), key=lambda d: d['lesson'])
    for i, d in enumerate(steps, 1):
        pages.append((f"grammar/{d['lesson']}", 'free' if i <= cur['freeSteps'] else 'pro', d['title']))
    l0 = sum(len(s['sentences']) for s in load(DATA / 'sentences/hi_l0_sentences.json')['sets'])
    for d in range(1, -(-l0 // 20) + 1):
        pages.append((f'l0/day{d}', 'free', f'자주 쓰는 문장 {d}일차'))
    for pid, t in (('words/cliff', '절벽 단어 L0~L3'), ('words/topic', '단어'), ('words/cards', '단어 카드'), ('words/quiz', '단어 퀴즈'),
                   ('sentences/cards', '문장 카드'), ('sentences/speaking', '문장 말하기'), ('devanagari', '데바나가리와 발음'), ('chunks', '청크 검색')):
        pages.append((pid, 'free', t))
    ids = [p[0] for p in pages]
    assert len(ids) == len(set(ids)) and all(re.fullmatch(r'[\w./:#-]{1,120}', i, re.ASCII) for i in ids)
    (ROOT / 'tool/usage_catalog.json').write_text(json.dumps({'build': build, 'pages': [dict(zip(('page', 'tier', 'title'), p)) for p in pages]}, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print(len(pages), {t: sum(p[1] == t for p in pages) for t in ('free', 'pro')})


if __name__ == '__main__':
    main()
