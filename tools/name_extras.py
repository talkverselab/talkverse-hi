#!/usr/bin/env python3
"""역할로만 적힌 조연에게 이름 붙이기(사용자 지시 2026-12-25).  python3 tools/name_extras.py
`speakers` 에는 로마자 이름(이미 깔린 앱에서도 모든 화면 언어로 읽힘), `speaker_names` 에는 한글·데바나가리(새 앱이 씀).
대사 속 호칭은 바꾸지 않는다. 같은 인물은 편이 달라도 같은 이름(집주인 Usha, 아난야 엄마 Kavita)."""
import json
from pathlib import Path
R = Path(__file__).resolve().parents[1]
NAMES = {
 'tv_01': {'C': 'Sunita|수니타|सुनीता'}, 'tv_03': {'B': 'Kamla|캄라|कमला'}, 'tv_04': {'B': 'Raju|라주|राजू'}, 'tv_05': {'B': 'Manoj|마노지|मनोज'},
 'tv_06': {'C': 'Gudiya|구리야|गुड़िया'},
 'r0_culture_a4': {'C': 'Mukesh|무케시|मुकेश'}, 'r0_friends_a2': {'C': 'Ramesh|라메시|रमेश'}, 'r0_travel_a1': {'C': 'Suresh|수레시|सुरेश'}, 'r0_travel_a2': {'C': 'Dinesh|디네시|दिनेश'},
 'r1_culture_b1': {'C': 'Sanjay|산자이|संजय'}, 'r1_survival_s1': {'C': 'Ganesh|가네시|गणेश', 'D': 'Santosh|산토시|संतोष'}, 'r1_survival_s2': {'C': 'Gopal|고팔|गोपाल'},
 'r1_survival_s3': {'C': 'Meena|미나|मीना'}, 'r1_travel_a5': {'C': 'Anil|아닐|अनिल'}, 'r1_travel_b1': {'C': 'Vikas|비카스|विकास'},
 'r2_culture_b1': {'C': 'Ashok|아쇼크|अशोक'}, 'r2_friends_b1': {'C': 'Naresh|나레시|नरेश'}, 'r2_life_b1': {'C': 'Usha|우샤|उषा'}, 'r2_life_b2': {'C': 'Anita|아니타|अनीता'},
 'r2_love_b2': {'C': 'Kavita|카비타|कविता'}, 'r2_travel_b1': {'C': 'Deepak|디팍|दीपक'}, 'r2_travel_b2': {'C': 'Vinod|비노드|विनोद'},
 'r3_friends_b2': {'C': 'Saroj|사로지|सरोज', 'D': 'Ravi|라비|रवि'}, 'r3_life_b1': {'C': 'Pankaj|판카지|पंकज'}, 'r3_life_b2': {'C': 'Usha|우샤|उषा'}, 'r3_love_b2': {'C': 'Reeta|리타|रीता'},
 'r3_study_b1': {'C': 'Harish|하리시|हरीश'}, 'r3_study_b2': {'C': 'Sunil|수닐|सुनील'}, 'r3_travel_b1': {'C': 'Rakesh|라케시|राकेश'}, 'r3_travel_b2': {'C': 'Nirmala|니르말라|निर्मला'},
 'r3_work_b1': {'C': 'Kishan|키샨|किशन'}, 'r3_work_b2': {'C': 'Rajiv|라지브|राजीव'}, 'r4_love_b1': {'C': 'Kavita|카비타|कविता', 'D': 'Neelam|닐람|नीलम'},
}


def style(s, d):
    for kw in ({'indent': 1}, {'indent': 2}, {'indent': 0}, {}, {'separators': (',', ':')}):
        for tail in ('', '\n'):
            if json.dumps(d, ensure_ascii=False, **kw) + tail == s: return kw, tail
    return {'indent': 1}, '\n'


n = 0
for f in sorted([*(R / 'assets/data/dialogues').glob('R[0-4]/*/*.json'), *(R / 'data/newdlg/TV').glob('tv_*.json')]):
    s = f.read_text(encoding='utf-8'); d = json.loads(s); m = NAMES.get(d['id'])
    if not m: continue
    kw, tail = style(s, d); extra = {}
    for k, v in m.items():
        en, ko, hi = v.split('|'); d['speakers'][k] = en; extra[k] = {'ko': ko, 'hi': hi}
    out = {}
    for k, v in d.items():
        if k == 'speaker_names': continue
        out[k] = v
        if k == 'speakers': out['speaker_names'] = extra
    f.write_text(json.dumps(out, ensure_ascii=False, **kw) + tail, encoding='utf-8'); n += 1
print(f'{n}개 파일, {len(NAMES)}편')
