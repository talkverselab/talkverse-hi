# 낱말 빈도 다시 세기 · 절벽구간 분석

- `data/freq/hi_lemma_freq.csv` — 기본형별 등장 횟수(word,freq, 내림차순). 2026-12-01 다시 셈: 대사 80편, 650,855 토큰, 기본형 13,318개. **이 파일을 지우지 말 것**(11월 집계는 임시 폴더에 두었다가 사라져 다시 세야 했다).
- 다시 세는 순서: `sents.py <자막 폴더>` → `sents3.txt`, `lemmatize_split.py sents3.txt lemma_counts4.json <stanza 모델 폴더>`, `final.py` → `final_lemmas4.json`(고유명사 빼고 순위).
  - 필요한 것: python venv 에 `wordfreq`, `stanza`(힌디어 tokenize,pos,lemma). 맥미니에서 7분쯤.
  - 확인 값: 누적 55·60·70·80% 에 처음 닿는 순위 28·39·84·226.
- 절벽구간(2026-12-01 방식): `python3 ~/talkverse/vi/tools/freq/cliff_levels.py data/freq/hi_lemma_freq.csv` → 끝 순위 27·38·286·1,395·1,972·2,956.
- 회화 견주기: `cliff_analyze.py <작업 폴더>`(작업 폴더에 `nlpscripts/lemmatize_split.py`, `stanza_models/`, `corpus_hi/final_lemmas4.json`) → `cliff_hi.json`. 회화 66편을 같은 분석기로 기본형으로 바꿔 순위와 맞춘다.
- 결과 아티팩트: https://claude.ai/artifact/MBsiFvHNyHg8RNvVvAEdsu
- 앱의 `assets/data/freq/hi_words.csv` 순위는 1,407위부터 이 표보다 1 작다(뒤에 단어장에 따로 넣은 낱말 하나가 이번엔 순위에 들어감). 앱 구간(28·39·84·226)에는 영향 없음.
- 한국어 확정안 방식(2026-12-01, `~/talkverse/ko/data/corpus/CLIFF_METHOD_20261201.md` — 상위 5,000개 합을 100%로, L3 = 나머지의 60%, L4 = 5,000위까지): 끝 순위 25·35·236·1,041·2,310, L4 2,311~5,000. 전체 누적 53.4/58.7/80.4/91.1/95.3/98.2%.
- `data/freq/dialogue_token_ranks.json` — 회화 66편 672줄의 낱말별 순위([편 id, 턴, [순위…]], 0 = 표에 없음). 끝 순위를 바꿔 회화 비율을 다시 잴 때 분석기를 다시 깔지 않아도 된다(회화가 바뀌면 다시 만들 것).

## 숨긴 낱말 (사용자 결정 2026-12-25)
앱 낱말 목록(`assets/data/freq/hi_words.csv`)에서 463·615·660·884·1629위(욕설 넷, 성폭행 하나)를 뺐다. 목록을 다시 만들면 되살아나니 다시 뺄 것. 1159위 मादी 는 मादा 로 바로잡음.
