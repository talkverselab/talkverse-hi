# HANDOFF — talkverse-hi (힌디어유니버스) · 2026-12-14 토크버스 필수 회화 5편·빌드 58

## ▶ 이어서 할 일 (12-26 밤, lab 계정으로 옮기며 멈춤)
- 하던 일 없음. 낱말 뜻 번역(d39792e)·WORDCHECK2(e5c46b3)까지 커밋·푸시·서버 올림·uk 답을 마침. 돌고 있는 작업 없음. 이 메모만 커밋하지 않음.
- 재개하면: uk 새 전달이 있는지 보고, 없으면 대기. 빌드는 사용자가 말할 때만.
- 다음 빌드 뒤 확인: 켜지는 시간, 그림 내려받기 묻기, 학습 기록 유지, 단어표 1,874개, 이름이 든 문장이 고른 언어로 나오는지.
- 번역 도우미 스크립트(임시 폴더의 `tr.py`)는 `~/.claude-world` 로 부르게 되어 있었음 — 다시 쓰면 lab 설정 폴더로 바꿀 것.

## 12-26 단어장 이상한 낱말 넷째 회 (uk 전달, 사용자 「틀린 것은 고치고 욕설·성 낱말만 빼기」)
- 단어표 1,878 → **1,874**: 성·자살 낱말 3개(सेक्स·यौन·आत्महत्या)와 겹친 बिलकुल(= बिल्कुल) 뺌. 철자 12개: 누크타 7(मुलाक़ात·वाक़ई·वक़्त·मौक़ा·ग़ुस्सा·लायक़·मुर्ग़ी), 콧소리 점 5(स्वतंत्रता·सुंदर·शांति·सिद्धांत·कैंप).
- हंस 는 「백조」만. 회화의 हँस(웃다의 어간)를 누르면 हँसना 가 열린다(`wordKey`). **다음 빌드부터**.
- 그대로 둔 것: कर·सोच(어간 꼴, 빼지 않기로 함), मांस(힌트만의 문제), स्तन(낮은 말이 아닌 몸 이름 — uk 에 물음).
- 회화 원고에는 वक्त·मौका·वाकई·गुस्सा(누크타 없음)가 몇 줄 남아 있다. 눌렀을 때는 맞는 낱말이 열린다.

## 12-26 회화 그림이 대사보다 앞서가던 것 (uk 전달, 사용자 「모든 앱 고치기」)
- 두 줄에 한 컷씩 넘기던 것을 편 전체 줄을 컷 수로 고르게 나누게 바꿈(`ArtService.cutNo`, 회화 화면·목록·회화 카드). 어긋나던 편 4개(r2_friends_b1·r2_life_b3·r2_travel_b1·r2_work_b2). **다음 빌드부터**. 시험 `test/scene_cut_test.dart`.

## 12-26 단어장 이상한 낱말 2개 (uk 전달, 사용자 「모두 고치기」)
- हम्म(음) 은 망설이는 소리일 뿐이고 회화에도 없어 단어표에서 뺌 → **1,878개**, 다음 빌드부터. मजबूर 는 지적이 틀려 그대로 둠(아랍어 majbūr 의 j 라 누크타 없는 ज 가 맞음, मज़बूत 와 뿌리가 다름).

## 12-26 엉뚱한 뜻 확인 마~차 (uk 전달, 사용자 결정)
- 회화 메모(💡) 가운데 그 줄 문장에 없는 표현이던 7개를 문장에 맞게 고치고 20개 언어로 옮김. 편 끝의 표현 목록에서 문장에 없던 5개(tv_06·tv_08·tv_09·r3_work_b2)를 실제 문장 표현으로 바꿈. 서버 rev 37.
- 청크 검색이 화면 언어로 보이는 뜻에서도 찾음, 칩의 짧은 뜻(`shortGloss`)이 괄호 안에서 잘리지 않음, 메모·제목을 옮긴 뒤 이어 붙임(문장 카드·편 화면·문법 시험·말하기·주제별 낱말·청크 검색) — **다음 빌드부터**. 시험 `test/meaning_search_test.dart`, `test/word_gloss_test.dart`.

## 12-26 이상한 낱말 7개·엉뚱한 뜻 확인 (uk 전달, 사용자 결정)
- 단어표 1,881 → **1,879**: पूछ(पूछना 의 어간)·हाँक(드문 말) 뺌. पूछ 를 누르면 पूछना 가 열린다(`_variants`). 읽기: पहुँचना 파훈치나, 자음 앞 च 은 회화 독음(`rd_hi.py`)처럼 「치」로 맞춤(बचना·बेचना·खींचना·सूचना). पूछना 푸치나는 회화와 같아 둠. राम 은 새 그림을 기다리므로 둠.
- 회화에서 낱말을 누르면 표면형으로 단어장을 찾는다. 회화 문장 1,790개를 모두 보고(Opus 5.6) 문장과 다른 뜻만 나오던 낱말 28개에 뜻을 더함(बस 버스, खाता 먹는다, चावल 밥, हंस 웃다 …). 첫 뜻은 그림·카드 때문에 그대로.
- 화면 문구 번역을 빌려 쓰던 낱말 뜻 61개도 `word_tr` 로 옮김 → 이제 단어표·여행 낱말 뜻은 모두 `c` 칸. 시험 `test/word_gloss_test.dart`(모든 화면 언어, 두 번 옮기지 않는지도).
- 뜻풀이 묶음은 서버에 올림, 단어표(csv)는 다음 빌드부터. 되돌림용 `~/talkverse/READY/backup_hi_i18n_content_20261226c`. 기기 확인·빌드 안 함.

## 12-26 낱말 뜻 20개 언어 번역·확인, 이름 틀이 영어로 나오던 것 (uk 전달, 사용자 결정)
- 단어표 1,881개 뜻을 20개 화면 언어로 모두 번역(Opus 5.6) → `data/i18n/word_tr` → 서버 `c` 칸. 옮긴 것과 다른 Opus 5.6 호출이 언어마다 표 전체(여행 낱말 40개 포함 1,908줄)를 다시 보고 틀린 것 124개를 고침. 두 번째 확인은 고친 뜻 위주로만 함. **원어민·제미나이 검수 없음.**
- 한국어 뜻이 모호해 틀리던 낱말 10개는 뜻을 가름(통지받은·실제의·흥미로운·우주(전체)·우주(공간)·위험(부담)·물건·상품·통화·대부분의·농장). 벵골 글자가 섞인 अस्तित्व 철자 고침. 모두 `tools/freq/fix_words_20261226.py` 에 있음. 깔린 앱이 쓰는 옛 뜻은 `pack_content.py` `SHIPPED_WORDS` 로 남김.
- 여행 낱말 카드·낱말 퀴즈·주제별 낱말도 `UiLang.trWord`(c 먼저)로 찾게 함 — **다음 빌드부터**(깔린 앱의 이 화면들은 전처럼 화면 문구 번역을 씀).
- 이름이 든 문장 틀 47개: 영어 말고 19개 언어에서 영어로 나오던 것. `ui_lang.dart` 틀 차례를 화면 문구 → 고른 언어 → 영어로. 깔린 앱용으로 `pack_ui.py` 가 같은 틀을 화면 문구 묶음 `t` 에도 싣는다(rev 36). 시험 `test/ui_lang_template_test.dart`.
- 되돌림용 뜻풀이 묶음 사본 `~/talkverse/READY/backup_hi_i18n_content_20261226b`. 기기에서는 확인하지 않음. 빌드 안 함.

## 12-26 단어표 철자·읽기·겹침 고치고 거친 말 뺌 (uk 전달, 사용자 결정)
- `assets/data/freq/hi_words.csv` 1,904 → **1,881**. 철자 250(누크타·찬드라빈두 — 표 전체를 회화 표기에 맞춤, 목록 밖의 것도), 읽기 84(श·ष = sh 등), 뜻 9, 철자만 다른 겹친 낱말 20개 뺌, 거친 말 3개 뺌(कमबख़्त·भाड़·लानत). 순위 번호 그대로. DB 번호 7. 도구 `tools/freq/fix_words_20261226.py`, 바뀐 낱말 `~/talkverse/READY/hints_run/renamed/hi.tsv`.
- 회화 낱말 → 단어장, 그림 → 낱말은 점을 뗀 글자로 견준다(`wordKey`, `ArtService._byNorm`). 뺀 옛 표기를 눌러도 남긴 낱말이 열린다(`_variants`).
- **글자가 같은 뜻(uk HOMOGRAPH 12-26)**: 낱말 뜻 전용 번역 자리 `data/i18n/word_tr/<코드>.json` 을 만들었다 → `pack_content.py` 가 묶음의 `c` 칸에 싣고 앱은 그것을 먼저 쓴다(깔린 앱에도 바로 듣는다). 「무기」=무기음, 「와」=이리 와, 「토요일」=Sat 처럼 틀리게 나오던 뜻 16개를 20개 언어로 새로 적어 서버에 올림(원어민 검수 없음). **단어표 번역은 앞으로 모두 word_tr 에.** 서로 다른 낱말이 같은 뜻 글자를 쓰던 주장·부족·손님은 괄호로 가름(7낱말). 되돌림용 사본 `~/talkverse/READY/backup_hi_i18n_content_20261226`.
- 안 고침: 읽기 मैं 메·कौन 카운·मरना 마르나(긴 아 구별)는 앱 회화 독음과 같은 방식이라 그대로. राम 은 새 그림을 기다리므로 둠. बेवकूफ़·मूर्ख(바보)는 가벼운 말로 보고 둠.
- 번역이 없던 1,818개는 같은 날 저녁 모두 번역했다(아래 「낱말 뜻 20개 언어」).
- 시험 `test/word_table_test.dart`. 빌드 안 함.

## 12-26 업데이트 때 학습 기록 지키기 (uk 전달, 사용자 결정 「모두 고치기」)
- 전에는 회화 턴을 처음 한 번만 넣어서 기록은 남지만 **고친 대사가 이미 깐 폰의 DB 에 들어가지 않았다**. 이제 `version.json` 의 `db` 가 바뀌면 턴도 갱신한다.
- 본보기(pt: 지우고 되붙이기)와 달리 **턴 id 를 그대로 두고 내용만 고친다**(`seed_loader.dart` `_seedTurns`). `user_progress` 말고 말하기 단계(Prefs `speak_best_<턴 id>`)도 턴 id 에 묶여 있기 때문. 없어진 턴의 기록만 지운다. 전부 한 트랜잭션.
- 낱말 외움·틀린 낱말·동사 기록은 낱말 글자로 저장 — 문제 없음. 문장 카드 순서는 id 순 → 단계·편·번호 순.
- 시험 `test/seed_progress_test.dart` 3개. DB 번호는 올리지 않음(6), 빌드 안 함. 다음에 `db` 번호를 올릴 때 적용된다.

## 12-25 23:20 그림 내려받기: 먼저 묻기 (uk 전달, 빌드 안 함)

- 첫 실행의 내려받기 화면이 남은 그림 수·크기와 와이파이 권장 글을 보이고 「지금 받기 / 나중에」를 묻는다. 누르기 전에는 받지 않는다. 그림 버전이 바뀌었을 때도 같다.
- 「나중에」·「그만 받고 앱 열기」 = 새로 받지 않음(그때 받고 있던 최대 6장은 마저 끝남). 같은 그림 버전은 켤 때 다시 묻지 않고, 프로필의 설정 「그림 내려받기」에서 이어 받는다(다시 누르면 멈춤).
- 새 문구 14개를 20개 언어로 번역해 앱 안 묶음에 넣었다. 서버에도 올림(rev 35, uk 요청). 되돌림용 rev 34 사본 = `~/talkverse/READY/backup_hi_script_rev34_20261225`.
- 옛 빌드가 쓰는 문구 3개는 `tools/i18n/extract_ui.py` 의 `SHIPPED` 로 묶음에 남긴다(빼면 빌드 59 에 한국어가 나온다).
- 덧고침(NOTICES 23:50): 멈춘 횟수(`_stops`)로 받기를 구분해 받기·멈춤을 빨리 눌러도 마지막에 누른 대로 되고, 멈추면 표시도 바로 바뀐다. 크기는 서버 파일을 모두 재서 맞춤(폰 약 23MB·태블릿 약 32MB). 그림을 크게 바꾸면 `remaining` 의 장당 KB 를 다시 잴 것.
- 시험 `test/sync_screen_test.dart`. 실제 폰에서는 확인하지 않음.

## 12-25 20:50 켤 때 로고에 멈추던 것 고침 — 다음 빌드부터(빌드 안 함)
- 전: 서버 원고(4초까지) → 그림 목록(8초까지)을 차례로 기다린 뒤에야 첫 화면. 지금: `StartScreen`(हिन्दी + 도는 표시)을 바로 그리고, 낱말 채우기·원고(3초까지)·그림 목록(첫 설치 8초, 그 뒤 3초까지)을 나란히(`lib/embed.dart` `_startupWork`). 원고가 늦으면 앱을 연 뒤 받아 회화 목록과 번역 묶음을 다시 읽음.
- `ScriptSync`: 파일마다 새로 연결하지 않고 한 연결로, `init()` 은 나란히 불려도 다 읽을 때까지 기다림. 낱말 저장은 전부터 한 묶음.
- 덧고침(NOTICES 20:45 ④~⑧): 번역 묶음은 다 읽은 뒤 한꺼번에 바꿈(한국어가 비치지 않게) · 늦게 온 원고를 홈의 다음 편 카드·편 목록·커리큘럼도 듣고 다시 그림 · 통합 앱에서 L0 지도 그림 경로(`assetPath`) 고침, 빼먹으면 걸리는 시험 `test/embed_asset_path_test.dart`. ⑥ 은 위에서 이미 고침, ⑧(스토어 가격 기다림)은 해당 없음.
- 시험 `test/startup_test.dart`(embedded 포함, 서버가 답하지 않을 때). 임시 통합 앱으로도 확인: 시작 화면 → 언어 고르기, 낱말 1,904·필수 회화 10편·rev 34. **기기에서 걸리는 시간은 재지 않음 — 다음 빌드 뒤 새로 설치해 볼 것.**

## 12-25 18:20 필수 회화 1편 전화번호 끝자리를 말하지 않게 — rev 34 (빌드 없음)
- 사용자 결정(NOTICES 12-25 17:40 ②). tv_01 의 6·7·9·10턴과 장면 설명: 여덟 자리만 부르고 끝 두 자리는 프리야가 A 의 휴대폰에 직접 눌러 줌. 0~9 는 편 안에서 모두 들림. 대사 Fable, 제미나이 검수 `data/review/gemini/tv_01_number_*_20261225.txt`(9턴 「आठ नंबर」 제안만 안 받음 — नंबर 가 이 편에서 전화번호라는 뜻), 20개 언어 번역 c14(Opus 5.6).
- 빌드 59·TestFlight 2612251805 안에는 옛 대사가 들어 있고, 앱이 서버 원고를 받으면 새 대사로 바뀜.
- 다시 녹음할 줄 4개를 `READY/rerecord/hi.tsv` 에 더함. 되돌릴 사본 `~/talkverse/READY/backup_hi_script_rev33_20261225/`.

## 12-25 17:05 안드로이드 빌드 59 — Zealot 올림(커밋 e5ddd48), world 계정에서 재개함
- 설치 https://apps.talkverse.uk/Bt9EU/1534 · 서명은 `tools/zealot_push.sh` 가 SHA-1 확인 뒤 올림. 폰에서 켜 본 것은 아님.
- **아이폰도 같은 앱 내용으로 올림**: TestFlight 2612251805(18:08 업로드 성공, 애플 처리 뒤 보임). PC 백업 생략(PC 재개 전). 심사 제출 안 함. 빌드 방법 `LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8 IOS_BACKUP_HOST=none ~/talkverse/READY/build_turn.sh hi bash tools/ios_release.sh`.
- 번호 주의: CI(release.yml) 실행 번호는 58 에서 멈춤 — 다음 CI 빌드도 59 가 되어 겹친다. CI 로 빌드하려면 번호를 먼저 맞출 것.
- 남은 확인: 안드로이드 구독 바꾸기 실구매. 「힌디어 필수 회화」 아티팩트는 12-25 debug 계정에서 열리지 않음(새로 만들지 사용자 답 없음).
- 곧 지원이 끝난다는 빌드 경고: Gradle 9.3.1→9.5.0, AGP 9.1.1→9.3.1, Kotlin 2.4.10→2.4.20 이상. 지금 빌드에는 문제 없음.

## 12-25 문화 점검 — 회화 8편 고침 rev 33, 낱말 5개 숨김, 그림 숨김 (빌드 없음)
- 목록 `~/talkverse/READY/culture/hi.md`(상 3·중 23·하 42). 사용자 결정(고르는 창): r3_life_b1 남녀판 모두 고치기 · 거친 낱말 5개 숨기기 · 중은 대사만 고치고 그림은 hi 에서 빼기 · 남녀 동거 설정 12편은 그대로.
- 고친 편: r3_life_b1 r1_culture_a1 r3_love_b2 r1_love_b1 r1_love_a2(여성판) r3_work_b2 r3_study_b2 r2_friends_b1(여성판 한국어). 제미나이 검수(`data/review/gemini/culture_*_20261225.txt`)·20개 언어 번역(c13) 끝. 다시 녹음할 17줄 `READY/rerecord/hi.tsv`(지금 앱은 회화를 기기 음성으로 읽어 어긋남 없음).
- 낱말 그림 16개·r0_love_c2 장면은 uk 가 hi 목록에서 숨김. राम·बदसूरत 새 그림은 uk 가 모아 그림.
- 다음 빌드에 들어갈 것: 낱말 숨김(DB 6) · 조연 이름 한글 표기 · 안드로이드 구독 바꾸기(`test/purchase_replace_test.dart`, 스토어 실구매 확인 남음).
- 되돌릴 사본: `~/talkverse/READY/backup_hi_script_rev32_20261225/`.

## 12-25 조연 이름 — 33편, rev 32 (빌드 없음)
- 역할로만 적힌 조연에게 힌디어권 흔한 이름(`tools/name_extras.py` 의 표가 정본). `speakers` = 로마자(깔린 앱도 바로 보임), 새 칸 `speaker_names` = 한글·데바나가리(다음 빌드부터 한국어 화면은 한글). 대사·성별·음성은 그대로. 고양이(r0_life_a5)는 역할 이름 그대로.
- 되돌릴 사본: `~/talkverse/READY/backup_hi_script_rev31_20261225/`.

## 12-25 필수 회화 tv_01~10 Fable 판 서버 올림 — rev 31 (빌드 없음)
- 제미나이 검수(M6 9226) → Opus 5.6 이 30줄 고름·29건 안 받음(`data/review/gemini/tv_0{1,6}_{prompt,answer,edits}_20261225.*`) → 20개 언어 번역(`content_tr/*/c12.json`, 352줄, Opus 5.6) → tv_01~05 바꿈·tv_06~10 새로 올림. 서버에서 다시 받아 50개 파일 대조 일치. 회화 126편.
- 되돌릴 사본: `~/talkverse/READY/backup_hi_script_rev30_20261225/`(원고 5편·index·번역 묶음).
- 원고 정본은 이제 `assets/data/dialogues/R1/`, `data/newdlg/TV/` 는 같은 내용 + `why`.
- गुड़िया 이름표는 rev 32 에서 Gudiya 로 바꿔 지금 앱에서도 읽힘. 그림·음성은 10편 모두 없음.
- 남긴 길이 경고: tv_02 15번·tv_06 9번(14낱말), tv_09 6번(13낱말).
- 아래 12-21 절의 「서버는 옛 판」「검수 못 함」은 이것으로 끝남.

## 12-21 필수 회화 tv_06~10 원고 (서버·빌드·번역·음성·그림 없음)
- 새 5편(Fable 작성): `data/newdlg/TV/tv_06~10.json` — 가족 호칭 · आप/तुम/तू · 성 · 시제 1(कल) · 시제 2(ने 완료). 앱 에셋이 아닌 `data/newdlg` 에만 있음 — 사용자가 말하면 `assets/data/dialogues/R1/` 로 옮기고 서버 원고를 올린다(그때 usage_catalog·테스트 편 수도 같이).
- tv_01~05 도 Fable 이 다시 씀(12-21 밤 사용자 「필수회화 작성은 fable로」): `data/newdlg/TV/tv_01~05.json`. **앱 에셋·서버의 tv_01~05 는 아직 옛 Opus 판** — 사용자가 말하면 newdlg 판으로 바꿔 서버 원고를 올린다. 옛 판을 견준 메모 `tv_01_05_notes.md`.
- 아티팩트 「힌디어 필수 회화」 https://claude.ai/artifact/CRFDxmhxsp3wF1iJz6irKi (10편, 만드는 스크립트는 세션 임시 폴더라 없어질 수 있음 — 원고에서 다시 만들면 됨).
- 제미나이 검수 못 함(M4 힌디어 창 로그아웃). 보낼 글은 `data/review/gemini/tv_06_10_prompt_20261221.md`. hi `gemini_send.py` 는 `GEMINI_ANY=1` 로 꼴 검사를 끈다.
- 회화 장면 그림 계획 37편: `~/talkverse/grammar-anim/anim/conv_new/plans_1221/hi.json`(uk 에 보고함).

## 지금 상태 (2026-12-14, uk TV_ESSENTIAL_ROLLOUT_20261214 처리 끝 — 대기)

- **커밋 b6470af · 빌드 58**(CI — 첫 시도는 Maven 429 로 실패, 다시 돌려 성공) → Zealot https://apps.talkverse.uk/Bt9EU/1452, PC 백업 `-latest`·`-b58.apk`, BUILD_DONE.tsv, 서명 9cc4bc93…476b. 서버 원고 **rev 30**. flutter clean 함 → 다음 작업 전 `flutter pub get`.
- **토크버스 필수 회화 5편** `assets/data/dialogues/R1/{friends,life,survival}/tv_01~05.json`(R1, 14~15줄, free, `"series": "토크버스 필수 회화"`): ① 숫자 · 번호 좀 알려 줘(डबल तीन, 친구 아빠가 받음) ② 시간 읽기 · 6시 15분 전에 만나(पौने·सवा·साढ़े·डेढ़, 멈춘 시계) ③ 요일 · 내일이라더니(재단사의 कल) ④ 돈 · 망고 1킬로에 얼마예요(90루피·छुट्टे·UPI 900) ⑤ 큰 숫자 · 월세 2만 5천 루피(डेढ़ करोड़ = 150 लाख). 원고 원본 `/private/tmp/…/tv/src.py` 는 임시 — 파일이 원본.
- **12-14 uk 답(NOTICES 12:00): Fable 재작성 대기** — 필수 회화 원고는 Fable 하위 에이전트만 쓴다(Opus 대작 금지). 12-14 Fable 호출이 한도로 실패(「resets Dec 19 at 1pm」), 쓴 것 없음. Opus 판 5편은 서버에 그대로(숨기지 않음). **12-19 13:00 뒤** 같은 Fable 에이전트를 이어 돌려 다시 쓴 뒤 → 검사(`check_dialogues.py --fix-rd`) → 서버 원고만 올림(빌드 안 함) → 제미나이 검수는 Opus 하위 에이전트 → 그림 요청서 첫 줄 「Fable 작성 원고」 → uk 에 「hi 필수 회화 Fable 재작성 끝」. Opus 기준 그림 요청서는 보내지 않는다. 에이전트 결과 파일 = scratchpad `tv/fable_eps.json`(세션이 바뀌면 새 Fable 에이전트에 같은 요청 — 요청 전문은 이 세션 기록).
- **제미나이 검수 못 함**(M4 `~/chrome-gemini-hi` 9266 로그아웃 — 사용자가 그 창에서 로그인해야 함, 쿠키 복사 금지). 프롬프트는 TV_GEMINI_REVIEW_PROMPT 꼴로 써 둠(다시 만들려면 5편 파일에서). **그림 요청서는 검수 뒤로 보류**(규칙: 검수 끝난 편만). 음성 없음(GPU 차례 때).
- 앱: `Dialogue.series`·`essential`, `DialogueService.essentials`·`listPlain`(주제 줄에서 필수 편 뺌), `dialogue_screen.dart` `_EssentialRow`(맨 위 가로 카드, 「★ 필수 N」). 편 id 는 코드에 없음 → 서버 원고 series 만 바꿔 더하고 뺌. 확인 컷 `~/talkverse/READY/shots/hi/essential_20261214/`(01 맨 위 줄 · 02 series 뺀 판), 테스트 `test/essential_series_test.dart`, `integration_test/essential_shots_test.dart`.
- **번역 남음**(사용자 12-14 「말하기 전에는 번역하지 말 것」): 5편 제목·장면·뜻·낱말 풀이, 역할 이름 아빠·재단사·부동산 중개인. 「필수」「토크버스 필수 회화」만 vi b8ba227d 그대로(vi 화면은 el 앱 번역).
- `tools/gemini_send.py` 답 읽기 식 = vi eadf1a5d. `tools/check_dialogues.py` 는 series 편 10~16줄 허용.

## 이전 상태 (2026-12-13, uk RELAY_from_uk_20261213 처리 끝 — 대기)

- **커밋 a00368d · 빌드 57**(CI, Flutter 3.50.1·Gradle 9.3.1 첫 성공) → Zealot https://apps.talkverse.uk/Bt9EU/1388, PC 백업 `talkverse-hi-latest.apk`·`-b57.apk`, BUILD_DONE.tsv. 서명 SHA-1 9cc4bc93…476b, APK 에 REQUEST_INSTALL_PACKAGES 없음 확인. 서버 원고 **rev 29**.
- 빌드 산출물(build·.dart_tool·ios/Pods·android/.gradle) 지움 → 다음 작업 전 `flutter pub get`.
- 외부 리뷰(`READY/app_review_26_20261213.md`) 고친 것: 구매·복원 예외/30초, 영수증 400 만 버림, 끝난 구독 알림, 공용 이용권 합쳐 저장·계정 'all', 결제창 닫기(X)·빈 상품 숨김·해지 안내·혜택 줄·환불 문구, 이메일 로그인 「심사·테스트용」, 이용 기록 로그인 때만+로그아웃·탈퇴 때 비움(공용 usage_log), 로그인·탈퇴 20초, 탈퇴 창 구독 안내, 시작 대기 4초/8초, 뒤로 가면 소리·마이크 멈춤, 두 화면 여백(`core/display_feature_inset.dart`), 🔥 실제 연속 일수, 시험 뒤로 가기 확인(`widgets/leave_guard.dart`), 실제 버전 표시, 말하기 판정 누크타·찬드라빈두·숫자 맞춤, 3편 미만 단계 숨김(`CurriculumService.minStageDialogues`), 앱 안 업데이트·설치 권한 삭제, Gradle 9.3.1·AGP 9.1.1·Kotlin 2.4.0, 키 없으면 릴리스 빌드 멈춤.
- **남김 4**: 기기 쪽 구독 기한 계산·안드로이드 구독 변경 값(서버 필요, ko·vi 도 남김) / 첫 실행 묻지 않고 내려받기(11-04 사용자 지시) / 글꼴 미포함(ko 와 같음) / PrivacyInfo.xcprivacy(iOS 통합 앱 = uk). **해당 없음 1**: 스토어 데이터 안전 문서(hi 에 없음).
- **L0 동네 지도**: 장소 10·묶음 17(`assets/data/map_places.json`, `assets/data/sentences/hi_l0_bundles.json`, `lib/screens/l0_map.dart`), 서버 그림 `assets/images/map/l0_town.jpg`(병원 초록 십자 판으로 다시 받음 — 집 정면에 읽히지 않는 장식 글자 모양 있음, 문제면 이 jpg 만 지우면 코드 지도). 좁은 폰은 지도가 옆으로 넘겨짐. 옛 진도는 `l0_bundle_mig_v1` 로 한 번 옮김.
- `extract_ui.py` 가 지도 장소 이름·묶음 제목(JSON)도 뽑음. `tools/pane_shots.py` 는 Flutter 3.50 에서 flutter drive 가 print 를 안 넘겨 시뮬레이터 기기 로그에서도 SHOT: 을 읽음. 확인 컷 테스트 `integration_test/review_fix_shots_test.dart`. 옛 시뮬레이터 F31F852B… 는 없어짐 — 지금은 TV-Duo `500B59CE…`.
- 옛 저장소 `talkverselab/talkverse-hindi` 삭제는 여전히 사용자 승인 대기(토큰에 delete_repo 없음).

## 이전 상태 (2026-12-10, uk 지시로 세션 닫음 — 화면 리뷰 통과)

- **uk 화면 리뷰 통과**(12-09, `~/talkverse/READY/shots/hi/REVIEW.md`·`READY/hi.md`). 마지막 컷 = 4차(빌드 50 코드), `READY/shots/hi/` 34장 + `sheet_1~3.jpg` + `README.md`.
- **최종 빌드 56**(Zealot 「힌디어유니버스」, BUILD_DONE.tsv 참조; PC 백업은 PC 이전 중이라 빌드 53 까지만 — NOTICES 14:05), `~/talkverse/BUILD_DONE.tsv` 에 적음. 서명 SHA-1 9cc4bc93…476b 확인.
- **서버 원고 rev 27**(`assets/data/script_rev.json` 커밋됨). 화면 문구 20개 언어 `assets/data/i18n/*.json`, 뜻풀이 20개 언어 R2 `script/hi/i18n_content/<code>.json`(3,157문장, 빈 값 없음 — 영어 3개 옛 표시 문구만 일부러 비움).
- 작업 트리의 수정 표시는 빌드 도구 잡음뿐(analysis_options·android/gradle.properties·ios/·linux/·macos/·windows/ — 건드리지 말 것). `flutter clean` 함 → 다음 빌드 전 `flutter pub get`.
- iOS 단독 빌드는 하지 않음(uk 가 통합 앱으로 빌드).

### 12-10 영어 화면 네 곳 점검(uk EN_SCREEN_CHECK, 빌드 55·56, rev 27)
- 언어감각 회차 꼬리표 「Lesson 1」「Reference」가 줄바꿈되던 것 → 넓히고 한 줄로 줄여 그림 + 간격.
- 문법 목록 부제(lesson 의 subtitle)·「패턴 N · 예문 N」 번역. 이 앱에는 어근·접사·동사 활용 메뉴가 없음.
- `tools/i18n/extract_ui.py` 가 `'${tr('…')}'` 처럼 문자열 안에 끼운 문구를 못 뽑아 10개(구매·탭해서 변경·지난 시험 N점·N줄·버전 N · 빌드 N 등)가 모든 화면 언어에서 한국어였음 → 식 안 문자열도 뽑게 고치고 자매 앱 번역으로 20개 언어 채움.
- 영어 단수 규칙(`l10n.dart` `_one`)에 session·lesson·line 등 추가. 점검 컷 테스트 `integration_test/en_check_test.dart`.

### 12-10 다시 연 뒤 바꾼 것(빌드 52·53)
- 로그인 화면 아래 동의 문구 + 이용약관·개인정보처리방침 링크(20개 언어, 문구는 tr 앱 번역을 가져옴).
- 언어감각 화면: 단계 제목·요령·메모·각주·예문 뜻·말한 사람이 번역을 거치게(`sense_course_screen.dart`).
- 이용권: 창을 열 때 상품을 아직 못 받았으면 받기 시작, 받는 중이면 겹치지 않음, 스토어 확인+상품 받기 10초 한 번(`purchase.dart`).
- 앱 소개 「Talkverse 19개 언어」→「모든 언어」.
- 커리큘럼 단계 제목 「1단계」→ 화면 언어 틀(`levelTitle`), 단계 설명 4개는 `content_tr/<코드>/extra.json`(뜻풀이 묶음, 서버 반영).
- 번역 누락 점검: 뜻풀이·화면 문구·문법·언어감각·글자 발음 설명 모두 20개 언어 빠진 것 0(정규식·기록용 틀만 남음).

### 12-08~10 에 바꾼 것(요약)
- 첫 실행 = 내려받기 → 화면 언어 → 홈(`lib/embed.dart`). 처음 고른 언어의 뜻풀이를 받은 뒤 홈으로(`UiLang.set`).
- 학습 탭 = 검수된 회화 목록, 홈 카드 = 무료 회화 첫 편. 옛 L1 스타터 5편은 화면에서 뺌.
- 화면 문구의 힌디어·로마자 곁말·R0 표시 뺌, 영어 단수형(`trf` 의 1 episode·every month), 성과 카드 넘침.
- 학습자 이름 빈칸: 이름 없으면 एलेक्स/알렉스/Alex(여성 스텔라), {country}·{city} = 한국·서울(화면 언어로) — `LearnerPrefs.fill`. 심사 화면에 ○○ 없음.
- 말한 사람 꼬리표: 데바나가리 → 화면 언어 글자(프리야/Priya), 역할 이름 22개 20개 언어(`dialogue_service.dart` `_speakerLabel`).
- 장면 설명 「A」→ you(20개 언어 42문장씩), 낱말 뜻 「나」 덮임(`UiLang.trWord`, 묶음 키 `c`), 언어감각 표기 S1~S10(기준), 이용권 혜택에서 문법 줄 뺌(강의 1개).
- 도구: `tools/i18n/check_shift.py`(밀린 줄 찾기), `pack_content.py`(이름·나라·도시 자리는 틀로), `tools/pane_shots.py` 의 `SHOT_DISPLAY`(iPhone Duo 는 `SHOT_DISPLAY=1`), `integration_test/review_shots_test.dart`(34컷).

## 다시 열면 할 일
1. **남은 작은 것**
   - 문장 카드·청크 검색이 아직 옛 스타터 5편 문장(DB `turns`)을 쓴다 → 검수된 회화로 바꾸기.
   - r2_love_b2 설명의 「한 글자 차이」 표현이 정확하지 않음(원문·20개 언어).
   - 번역 에이전트가 남긴 메모: fr·it 22번 장면의 남성형(rentré/arrivato), th 3·20번의 남성 존칭 ครับ, uz·kk 인용 명령형 반말 — 원어민 검수 때 보기.
   - 역할 이름·나라/도시·혜택 문구 20개 언어는 Claude 가 직접 씀(원어민 검수 없음).
   - 동사 활용 메뉴는 자료가 없어 숨김.
2. **사용자 승인 대기 — 옛 저장소 삭제(사용자 12-10 「옛 저장소 지워. 권한 허용해줄게」)**: `talkverselab/talkverse-hindi`(비공개). 권한 요청 `gh auth refresh -h github.com -s delete_repo` 를 띄웠으나(기기 코드 방식) 닫을 때까지 승인이 안 들어옴 → 토큰에 `delete_repo` 가 생기면 `gh repo delete talkverselab/talkverse-hindi --yes`.
3. 시뮬레이터 컷은 줄(`~/talkverse/READY/shots/wait_turn.sh hi` → 끝나면 시뮬레이터 끄고 `wait_turn.sh hi done`).
4. 빌드 흐름: push(`[skip ci]` 없이) → CI 「Release APK」(빌드 번호 = 실행 번호) → `gh release download latest -p '*.apk' -p latest.json` → apksigner SHA-1 확인 → `~/bin/zealot-upload <apk> "힌디어유니버스" -c "…"` → PC 백업 → `BUILD_DONE.tsv` 한 줄.

## 옛 기록 (2026-11-09 ~ 11-22)

### 다음에 할 일 (2026-11-09 세션 종료 당시)

현재(2026-11-22): 안드로이드 빌드 18(`fd5d999`, Zealot https://apps.talkverse.uk/Bt9EU/535, APK 에 회화 66편·script_rev.json 들어 있음 확인)과 iOS TestFlight 2611221548 이 같은 내용. 서버 원고 rev 1. 작업 트리의 수정 표시는 빌드 도구 잡음뿐(아래 「주의」).

11-09 한 일(uk 전달 사용자 지시):
- 가격 확정 `5a07353`(uk 작성) 푸시 — 상품 lang_hi_1m·3m·1y·life·all_1y·all_life, 결제 시트 정가 취소선.
- 통합 앱 연결점 `aa51e0a`(EMBED_GUIDE 8단계): `lib/embed.dart`(embedInit·embedApp), `core/embed_env.dart`(storePrefix `hi_`, assetPath, dataDir), `core/prefs.dart`(설정 키 접두, 단독 앱은 옛 키 한 번 이동), DB `hi_hindi_universe`(옛 `hindi_universe` 한 번 이동), 통합 앱이면 clientId `talkverse`·로그아웃은 tv_ 키만·결제 스트림은 공용(`Purchase.ownStream`·`onPurchaseUpdates`), 프로필에 「다른 언어 배우기」. 통합 앱 연결은 uk 가 한다(패키지 `hindi_universe`, 콜백 `talkverse.hi://auth`).
- 스토어 차별화 `docs/STORE_PRODUCTS.md`(설명 첫 줄·전용 도구·실측 숫자·심사 메모·스크린샷 순서). 출시 전 채울 것도 거기 적음.
- ⚠ 통합 앱 연결 코드는 위젯 테스트 15개·analyze 통과, **아이패드 스크린샷은 메모리 부족으로 중단되어 다시 못 돌렸다** — 다음 세션 첫 일: `python3 tools/pane_shots.py <UDID> <폴더>` 로 14장 확인(폰에서 업데이트 뒤 기존 학습 기록이 남는지도).

1. **사용자 답 대기 — 굴절어 전략(`~/talkverse/INFLECTED_LANG_STRATEGY.md`) 4개 항목**(11-08 알림):
   - A4 존댓말: 힌디어는 낯선 사이에 आप 가 기본 → R1 에 통문장으로 두는 ②안 제안.
   - B15 레벨별 한 편: 사용자 지시로 이미 150편 → 유지 제안.
   - A1 레벨 = 문법 단계: 지금 R(빈도 절벽) 유지 + 문법 단계는 태그 제안.
   - A11 단어 상한: 2,000(94.6%) 유지 제안.
   - 답을 받으면 `docs/DIALOGUE_RULES_hi.md` 에 결정과 A-빈칸 표를 적는다.
2. 음성 생성에 시간창은 없다(사용자 2026-12-02 uk 창 — 「새벽에만」 규칙을 지움. 3090 순서는 짐프리 → 문법 영상 → 음성). **음성 시험 3편 사용자 청취 대기**(리뷰 페이지 맨 위, https://talkverse.uk/talkverse/review/hi/). 150편 전체는 Grok·Gemini 뒤에, PC 는 uk 의 "지금 시작" 뒤에만. 그 전에 `tools/tts/qa.py` 에 숫자 표기 맞춤(दो सौ ↔ 200)을 넣는다.
0-1. **2026-11-18 iOS 심사 준비 — 일본어앱 수준 맞추기(일본어앱 세션 전달, 사용자 지시)**: 전달문 `~/talkverse/ja/docs/RELAY_2026-11-18_ja_parity.md`(규격 `CONTENT_SYNC.md` §6). 기준 = 회화 30%를 급마다(R0 14·R1 21·R2 17·R3 13·R4 1, 합 66) + 단어 그림은 공용 DB + 장면 컷 10장 + 회화 원고 서버 받기(`script_sync.dart`, `/art/script/hi/…`).
   - **사용자 결정(2026-11-18, 이 세션 질문에 답)**: 「검수부터 마치기」 — 66편은 Grok 재작성 → Gemini 검수를 끝낸 뒤에 앱에 넣는다(초안을 먼저 넣지 않음).
   - 걸림: 지금 앱은 옛 L1 5편만 읽는다(`DialogueService` 가 `L1.json`). R 폴더 편을 읽는 구조부터 일본어앱처럼 옮겨야 서버 받기가 붙는다. R0(0편)·R4(0편)는 새로 써야 한다(14편·1편).
   - Grok 3분 제한 결정 대기는 전달문 §4 「Grok 은 빠른 모드(사용자 지시 11-18)」로 풀림 → 빠른 모드로 재개. `~/talkverse-uk/tools/grok_mode.py` 는 전문가 전용이라 빠른 모드 전환은 화면 또는 이 저장소 도구로.
   - **진행(11-18 오후)**: ① 끝 — 목록 `data/review/write/ios_pick_hi.json`, R4 초안 `assets/data/dialogues/R4/love/r4_love_b1.json`. ② Grok 빠른 모드 일괄 중(새 방 `grok.com/c/bfb2214f-…`, 이전 방은 다른 계정이라 접근 불가) — 재개 `GROK_CDP_PORT=9246 GROK_TMP=<임시> python3 -u tools/grok_batch.py --only <ios_pick 의 id들>`(PC 크롬 → `ssh -fN -L 9246:127.0.0.1:9246 pc` → 로그아웃이면 M4 에서 `ssh -fN -L 9346:127.0.0.1:9246 Administrator@PC` 후 `grok_cookie_sync.py 9231 9346`). 빠른 모드는 대사를 그대로 두는 일이 있어 「초안과 같은 줄」이면 「모든 줄 새로」 재요청. 3분 초과로 실패한 편은 다시 돌리면 이어서 한다. r4_love_b1 은 목록 뒤에 따로. ③ Gemini 도구 `tools/gemini_prompts_hi.py`·`gemini_batch.py`·`gemini_send.py`(M4 9226, vi·hu 와 같이 씀) → `data/review/gemini/<id>.md`. ⑤ 코드 일부 끝: `DialogueService` 가 R0~R4 파일을 읽고(없으면 옛 L1), 학습자 여성판(tl_f·speakers_f), `ScriptSync`(서버 원고), 장면 설명 A→이름. **pubspec 에 R 폴더는 아직 등록 안 함** — 검수 끝난 66편만 `assets/data/dialogues/R*/` 에 남기고(나머지 초안은 다른 폴더로) 등록, 그다음 `tools/script_publish.py --init`·`script_rev.json` 에셋 등록·`turn_lock.py --write`. **〔12-02 uk: 이 줄의 M4 9226 기록은 무효 — 9226(~/chrome-grok-vi)과 그 터널은 베트남어 세션 전용, 쓰지도 끄지도 말 것〕**
   - 순서: ① 66편 고르기(R1·R2·R3 는 plan 에서 주제 고르게) + R0 14·R4 1 초안 ② Grok(빠른) 재작성 ③ Gemini 검수 ④ 사용자 리뷰 ⑤ 앱 회화 구조를 R 폴더로 + `ScriptSync` ⑥ 장면 컷 10장 ⑦ Android·iOS 빌드 → uk 에 커밋·패키지·의존성·rev 보고. 언어감각·외국어 단어 퀴즈·〇〇→이름(전달문 §2)은 ⑤와 함께.
0. **2026-11-10 정리 후 종료(허브 지시, M6 디스크 꽉 참)**: `flutter clean`·android/.gradle·ios/Pods·`__pycache__`·`.wrangler` 삭제(약 1.1GB). 다음 빌드 전 `flutter pub get`·`cd ios && pod install`.
   - **자산 DB 올리기(uk 전달 사용자 지시 "모든 자산 db 에")** — 디스크 문제로 못 함, 올린 것 0. D1 `talkverse-db` 확인: `audio_lines` hi 0줄(시험 3편 mp4 는 R2 에만), `art_words` hi 1,557(uk 담당), `art_scenes` 0. 할 일: `python3 tools/tts/pack.py ~/tts_work/hi/<…> r1_survival_s1 r1_friends_a1 r1_love_a1 --upload` 로 D1 줄 넣기(새 음성 생성 아님). 회화·문장은 D1 에 받을 표가 없음 → uk 에 위치 확인.
   - **지울 후보(지우지 않음)**: `~/tts_work/hi`(23MB, 시험 3편 wav — D1 넣기에 필요).
3. **Grok 일괄 재작성 — 2026-11-10 새벽 멈춤(사용자 지시 "작업 끄고 대기", uk 전달)**: `tools/grok_batch.py`(plan 순서, 방당 10편, 한 줄 전송, 자동 검사 후 1회 재요청, 이어받기) — 끝난 것 4편(`data/review/grok/out/`: r1_love_a1·r1_friends_a1·r1_survival_s1·r1_survival_s2). **사용자 지시 "Grok 답은 3분까지만, 넘으면 중지"**(grok_text 기본 --wait 180, 넘으면 중지 단추→코드 4) 뒤로 전문가 모드가 3분 안에 못 끝내 r1_survival_s3·r1_friends_a2 가 중지됨 → **사용자 결정 대기**: ①편을 4~5줄씩 나눠 보내기 ②재작성만 7분 허용 ③빠른 모델. 방 `grok.com/c/e8381173-…`(state `data/review/grok/batch_state.json`). 재개 `GROK_CDP_PORT=9246 GROK_TMP=<임시> python3 -u tools/grok_batch.py`(크롬은 PC `Start-ScheduledTask Grok-Chrome-hi-9246` → 터널·쿠키 동기화).
4. **Grok 회화 재작성(배경)**: 11월 9일 13:30 재개(uk 공지), 사용자 지시 뒤 시작. 편 1개씩 「전문가」·모든 줄 새로 쓰기, 그다음 **Gemini 검수**(사용자 지시 — 힌디어 필요). 재작성본을 넣을 때 턴마다 `emotion`(+`segs`)을 채우고 `tools/tts/make_plan.py` 로 음성 계획을 만든다. 자신 없는 표현 목록 `data/review/write/draft_doubts_hi.md`.
   - **Grok 쓰는 법 바뀜(2026-11-09 공지 `~/logs/rc/RELAY_grok_20261109.md`)**: 한자 세션은 더 이상 대행하지 않는다. 자기 크롬을 켜고 M4 에서 `ssh macmini4 /usr/bin/python3 ~/talkverse-uk/tools/grok_cookie_sync.py 9231 <자기 포트>` 로 쿠키를 맞춘 뒤 직접 보낸다. 도구는 M6 `~/Hanja/tools/grok_req.py`·`grok_cdp.py` 를 이 저장소로 복사. uk 의 방(9231)은 건드리지 않는다.
   - **Grok 은 PC 에서(2026-11-09 사용자 지시 "소수언어들에게 pc에서 그록 켜서 집필 그림 작업 하라고 해", uk 전달)** — 위의 M6/M4 크롬 방식 대신: PC(`ssh Administrator@100.127.143.37`)에서 크롬을 `--remote-debugging-port` 로 띄움(작업 스케줄러로 — SSH 직접 실행은 세션과 함께 죽음) → M4 에서 `ssh -N -L <M4포트>:127.0.0.1:<PC포트> Administrator@100.127.143.37` → M4 `/usr/bin/python3 ~/talkverse-uk/tools/grok_cookie_sync.py 9231 <M4포트>`(uk 9231 과 같은 계정, 값은 안 남음). 쓰는 포트는 `~/talkverse-uk/docs/GROK_CHROME_PORTS.md` 에 적는다. 한도는 공유 — 회차를 작게.
   - **2026-11-09 PC 집필 준비(사용자 지시 "집필 시작안한세션은 pc에서 시작")**: 포트 9246 배정(포트 표에 등록). 도구 `tools/grok_text.py`·`grok_cdp.py`(헝가리어앱판, 포트 9246·첨부 `D:\grok_att\hi\`), 원고 `tools/grok_src.py` → `data/review/grok/src/<id>.txt`(150편, ♀ 줄 = 여성판), 규칙 `tools/prompts/rewrite_grok_hi.md`(방 첫 메시지에 첨부). **PC 예약 작업 `Grok-Chrome-hi-9246` 등록됨(2026-11-09 사용자 「허용」; 헝가리어 `Grok-Chrome-hu-9247` 복제, 사용자 john, 프로필 `D:\chrome-grok-hi`, 트리거 없음 — 필요할 때 `Start-ScheduledTask`).** 쿠키 49개 동기화·전문가 설정 완료. 방 = `https://grok.com/c/e8381173-853c-4250-aa38-874e95045200`(첫 메시지에 규칙 첨부·한 줄 약속), 답 `data/review/grok/out/<id>.md`. 순서: 터널 → 쿠키 동기화 → 전문가 확인 → 샘플 2편(r1_love_a1·r1_friends_a1) → 사용자 통과 → 방당 10편쯤.
   - **Grok 모델은 「전문가」(2026-11-09 사용자 지시)**: 크롬을 켜면 먼저 `/usr/bin/python3 ~/talkverse-uk/tools/grok_mode.py <포트> --check`(M4), 아니면 `--check` 없이 실행하거나 입력창 옆 모델 단추 → 전문가.
   - **Grok 프롬프트 최소화(2026-11-09 사용자 지시, uk 전달)**: 규칙은 저장소 문서에 한 번만 쓴다. 방 첫 메시지에서 「앞으로 파일 이름 한 줄만 보낸다」고 약속하고, 이후 채팅은 한 줄만 보낸다. 그림이 처음과 달라지면 최초로 통과한 그림을 기준으로 한다(이미 만든 그림은 그대로).
   - 감정 열은 이미 규칙에 들어가 있다(`tools/prompts/dialogue_hi.md` §감정 — 턴마다 `emotion`, 바뀌면 `segs`).
   - **일상 안에서 점검(2026-11-09 사용자 지시, 「반전을 줄이라」는 취소됨)**: 반전·러브·플러팅은 비율 그대로 두고, 초안 150편 중 일상과 동떨어진 비현실적 설정만 실제 일상 장면·표현 흐름 안으로 옮긴다. Grok 재작성 전에. 규칙 `tools/prompts/dialogue_hi.md` §일상 안에서 터지게.
4. 리뷰 통과 뒤: `DialogueService` 를 R 구조로, pubspec 에 R 폴더, `tools/add_lemmas.py` 를 `tl` 칸에 맞춤.
5. 사용자 몫(그대로): 유료 범위·가격, App ID 의 Sign in with Apple, 스토어 인앱 상품 등록. 조음 그림은 출시 전에 Grok 그림으로 교체.


## 2026-11-07 회화 초안 150편

- 사용자 지시로 회화 작성 제한 해제. **힌디어 흐름 = Claude 초안 → Grok 재작성 → Gemini 검수 → 사용자 리뷰 → DB**(Gemini 는 사용자가 힌디어에도 필요하다고 지시, uk 전달보다 우선).
- 초안 끝: `assets/data/dialogues/R1|R2|R3/<주제>/<편id>.json` 150편·1,509턴(R1 83·R2 42·R3 25, 카오스 50편 33%), 검사기 오류 0. 계획 `data/review/write/plan_hi.json`, 규칙 `tools/prompts/dialogue_hi.md`, 검사 `tools/check_dialogues.py --fix-rd`, 독음 `tools/rd_hi.py`, 자신 없는 표현 `data/review/write/draft_doubts_hi.md`.
- 앱은 아직 `L1.json` 만 읽는다(pubspec 은 `assets/data/dialogues/` 바로 아래만 묶는다). 리뷰 통과 뒤 `DialogueService` 를 R 구조로 바꾸고 pubspec 에 폴더를 넣고 `tools/add_lemmas.py` 를 새 칸(`tl`)에 맞춘다.
- 여성 학습자판은 턴의 `tl_f`·`rd_f`·`ko_f`(255턴), 사랑 편의 여성판 상대는 `speakers_f`(아르준). 다음은 Grok(11-10 까지 주간 한도)·음성(uk 순서)·리뷰 페이지.

## 2026-11-08 데바나가리와 발음 · 수정 2건

- 홈 「기초」 첫 줄 「데바나가리와 발음」(`lib/screens/devanagari_chart_screen.dart`, `lib/widgets/devanagari_sound_sheet.dart`, 데이터 `lib/services/devanagari_phonetics.dart`): 묶음 칩 9개 · 자음은 무기/유기/유성/유성 유기/비음 칸 · 로마자 토글 · 글자 탭 = 1초 뒤 자동 재생·IPA·소리나는 곳·내는 방식·한국어 비교.
- 조음 위치·모음 그림(`assets/images/ipa/`, 일본어앱에서 복사)은 **임시** — 출처 표기 없음, 출시 전에 Grok 그림으로 바꾼다(사용자 지시).
- 고침: 절벽 단어 타일이 데바나가리 높이에 넘치던 것(타일 높이 고정·칸 수는 실제 칸 너비), 레일 「앱 소개」가 오른쪽 칸이 아니라 전체 화면으로 열리던 것. 아이패드 스크린샷 14장 넘침 0.

## 음성 시험(2026-11-08)

- 예시 3편(`r1_survival_s1`·`r1_friends_a1`·`r1_love_a1`)을 MOSS 로 생성해 R2 에 올렸다. D1 에는 넣지 않았다(사용자가 듣고 판단한 뒤). 도구 `tools/tts/`(터키어앱판 이식), 작업 폴더 `~/tts_work/hi`, 말 속도 기준 10.5 글자/초, whisper 는 `~/tts_work/it/venv`.
- 받아쓰기 44조각 중 31 합격, 13 미달. 미달 대부분은 숫자 표기(दो सौ → 200)·철자 차이라 측정 쪽이고, 실제로 들어 볼 것은 `r1_love_a1` 턴2 चाय(चाहिए 로 들림), af 음량이 낮은 조각(-20dB)이다. 전편 전에 `qa.py` 에 숫자 표기 맞춤을 넣을 것.
- 감정 계획은 `tools/tts/make_plan.py`(회화의 `emotion`·`segs`). 나머지 147편은 Grok 재작성 때 감정 칸을 채운다.

## 2026-11-07 단어·메뉴 개편(일본어앱 `docs/MENU_WORDS_2026-11-07.md` §1·3~6, §2 는 해당 없음)

- 앱을 고치면 Zealot·TestFlight 를 항상 함께 올린다(사용자 지시).
- **iOS 는 이 개편분이 아직 안 올라갔다.** Xcode 27.2 와 CoreSimulator 불일치로 허브가 iOS 작업을 멈춰 둠(`~/logs/rc/RELAY_xcode_20261107.md`). CoreSimulator 1174.21 이상이 되면 `bash tools/ios_release.sh`. 시뮬레이터 화면 확인(`integration_test`, 12장)도 그때 — 지금은 `test/menu_words_test.dart`(기기 없는 위젯 시험)만 통과.
- 단어장: 2,000위까지 확장(1,909행 = 2,000위 안 1,902 + 회화 단어 7, DB 번호 5). 말뭉치를 다시 세어 경계·기존 순위가 그대로임을 확인(R1 28·R2 39·R3 84·R4 226, 2,000위 누적 94.6%). 1,566~2,000위의 뜻·독음은 이 세션이 쓴 초안이고 `picturable` 은 전부 N — 검수 전. 그림 저장소 `hi.csv` 는 그대로(1,511).
- 「앱 업데이트」 타일 제거 → 폰 업데이트는 Zealot 으로. CLAUDE.md §2 의 앱 안 업데이트 설명은 아직 옛 내용이고, `update_screen.dart` 코드는 남아 있다.
- 일본어앱의 「학습 기록 초기화」·프로필 안 성과 칸은 힌디어앱에 없던 것이라 넣지 않았다(성과는 「진행」 탭). 단어 검색칸은 일본어앱과 같이 없앴다.

## 상태

| 항목 | 상태 |
|---|---|
| Android | CI 빌드 15(`aa51e0a`) · Zealot https://apps.talkverse.uk/Bt9EU/423 · PC 백업 `D:\OneDrive\app project\talkverse-hi\` |
| iOS | TestFlight 빌드 `2611091212`(`aa51e0a`, Android 15 와 같은 내용) 업로드 성공(번들 `com.talkverse.hindiUniverse`) · IPA 백업 `D:\OneDrive\app project\hindi_universe\ios\` |
| 서명 | `android/app/signing-key.jks` = 폰과 같은 키 SHA-1 `9C:C4:…:47:6B`. Doppler `SIGNKEY_*` + PC `D:\backup\signing_keys\talkverse-hi\` 에 백업. M6 `~/.android/debug.keystore` 는 **다른 키** — CLAUDE.md §1 의 `cp` 금지 |
| 캐릭터 | 2026-11-03 사용자 통과 — `data/review/art/chars_hi_v1.jpg`, 특징 `data/review/uxui/CHARACTERS.md`(프리야·아난야·로한·아르준·학습자 남/여) |
| UX/UI | 2026-11-03 사용자 통과 — 글 `data/review/uxui/sian_hi_01.md`, 그림 `sian_hi_01.jpg`(적용 전 태그 `pre-grok-uxui`) |
| 로그인·결제 | Talkverse ID(client_id `hi`, 딥링크 `talkverse.hi://auth`) + 평생 이용권(iOS `com.talkverse.hindiUniverse.lifetime` / Android `lang_hi`). **잠그는 콘텐츠 없음** |
| 회화 | 앱은 옛 초안(L1 5편×8턴). 새 초안 150편은 저장소에 있고 앱에는 아직 안 들어감(아래 참조) |
| Supabase | 사용 없음(`docs/CLOUDFLARE_MIGRATION.md`) |
| 저작권 | 교재 이름·변환 스크립트를 파일·이력에서 삭제(2026-11-02 filter-repo + 강제 push) |

## 이번에 만든 것(2026-11-02~03)
- 아이패드 두 화면(레일 + 왼쪽 칸 | 오른쪽 칸) + 만화책 읽기형 회화 리더 + 그림 카드 + 성과 데스크 + 학습자 이름·성별. 프랑스어앱 `95f181a` 를 따라 옮겼다.
- UX 시안 01:
  - 회화 리더에서 낱말을 누르면 **글자 풀이**(`lib/services/devanagari.dart` — 유니코드 분해 + 독음 표기표).
  - **말투 꼬리표**(존댓말 आप / 반말 तुम / 아주 가까움 तू, 남성형·여성형).
  - **홈 메뉴 3묶음**.
- 스크린샷 흐름: `python3 tools/pane_shots.py <UDID> <스크래치> integration_test/dialogue_pane_test.dart`.
  - 이 앱 전용 시뮬레이터는 `hi-shots iPad Air 11`(`D1313F9E-…`)이고, 끝나면 shutdown.
  - 2026-11-03 실행 결과 10장, 넘침 0.
- 회화 원칙의 힌디어 특이점: `docs/DIALOGUE_NOTES.md`(변이·성별판·독음 표기표·턴 길이 — 초안).

## 2026-11-04 일본어앱 9962316 변경 옮김(`6992414`·`9bd96b9`, Zealot 빌드 11 https://apps.talkverse.uk/Bt9EU/254)
- 회화 그림 위 말풍선을 없앴다. 「오늘의 컷」은 그림 아래 띠로, 재생 화면은 아래 문장 칸으로 대사를 보인다.
- 그림 카드 앞면에 한국어 뜻을 크게 보인다.
- **문장 레마 칩**:
  - `tools/add_lemmas.py` 가 턴마다 `lemmas` 를 넣는다(스크래치 venv 의 stanza 힌디어 모델).
  - 회화를 `build_content.py` 로 다시 만들면 이 스크립트도 다시 돌린다.
  - 단어장에 없는 레마는 `data/review/write/missing_lemmas.csv` 에 모아 uk 세션에 넘긴다.
- **단어장** `assets/data/freq/hi_words.csv`:
  - 1,511개 = 절벽 1,500 + uk 가 추가한 11개(3001~3011). DB `words` 에 들어가 「빈도 단어」 메뉴에도 보인다.
  - 칸 대응: region = 구간, cefr = 한글 독음.
- **DB 업데이트 번호** `assets/data/version.json`(지금 db=4):
  - 단어장을 바꾸면 이 번호만 올린다.
  - 회화 턴은 학습 기록 보존을 위해 처음 한 번만 넣는다.
- 그림 기기 내려받기(`lib/services/content_sync.dart`·`lib/screens/sync_screen.dart`)와 `artProvider` 를 붙였다.
- 장면 컷 조회(`ArtService.sceneCut`)는 학습자가 여자면 `<편id>_f` 컷을 먼저 찾는다.
- `{name}` 대사가 있는 회화를 열 때 이름이 비어 있으면 이름·성별 창을 띄운다. 지금 회화는 민준 고정이라 해당 없음.
- **보류**: 조연 캐릭터 시트(Grok 대기 지시).

## 사용자 결정 대기
1. **평생 이용권으로 무엇을 잠글지 + 가격** — "나중에"(2026-11-03). 그전에는 잠그지 않는다. 스토어 심사 전에 꼭 정해야 한다.
2. **개발자 포털 App ID `com.talkverse.hindiUniverse` 에 Sign in with Apple 켜기**(사용자 몫). 지금 IPA 에는 `applesignin` 이 없어 iOS 의 Apple 로그인만 동작하지 않는다. 켠 뒤 `bash tools/ios_release.sh` 로 다시 올린다.
3. 스토어 인앱 상품 등록(iOS `com.talkverse.hindiUniverse.lifetime`, Play `lang_hi`) — 사용자 몫.

## 다음 할 일
1. **절벽 구간·단어 그림 리스트 — 말뭉치로 재산정해 올림(2026-11-03, `talkverselab/talkversehanja` 최종 `4cf3f29` "words/hi: 단어·음식 리스트")**
   - **말뭉치**: PC `D:\datasets` 의 공개 영화·드라마 자막(힌디어).
     - 공개 저장소·사이트에는 말뭉치 이름을 쓰지 않는다.
   - **자국 원작만 고르려던 시도**: 작품 번호를 공개 영화 정보의 「원어 = 힌디어」 목록과 대조했다.
     - 92편이 나왔지만 88편은 모음 부호·띄어쓰기가 빠진 **깨진 글자**였다(예: आ गयन ज़ंदवपस).
     - 깨끗한 것은 4편(약 5만 토큰)뿐이라 쓸 수 없었다.
   - **사용자 결정(2026-11-03)**: 깨끗한 자막 전부로 센다.
     - 대상: 80편(자국 원작 4 · 인도 타 언어 원작 8 · 외국 작품 번역 68), 약 62만 토큰. 번역체가 섞인 빈도다.
     - 깨끗함의 기준: 일반 힌디어 낱말 비율 85% 이상.
   - **처리**:
     - 누크타 제거·찬드라빈두 → 아누스바라로 정규화한 뒤 형태소 분석기로 **레마 단위**로 셌다(verb = -ना 형). 레마 13,342개.
     - 고유명사로 태깅된 것 중 일반어가 아닌 인물·지명은 뺐다.
     - 분석기가 만든 가짜 레마(हैंना·चलोना 등)·이름 57개는 목록에서 뺐다. 순위는 말뭉치 순위 그대로라 빈칸이 있다. 1,500을 채우려고 1,503~1,566위를 더했다.
   - **R 경계 — 일본어 방식 새 산정(2026-11-03 사용자 지시, `4cf3f29`)**: R1 1~28(55%) · R2 29~39(60%) · R3 40~84(70%) · R4 85~226(80%, 참고).
     - 1,500개 93.2% · 2,500개 95.7%, 650,841 토큰. 227위부터는 level `R5`.
     - 세는 방식:
       - 후치사(ने·को·से·में·का)를 각각 한 토큰으로 센다. 대명사 융합형도 나눈다(मुझे=मैं+को, मेरा=मैं+का, तुमने=तुम+ने 등 31,638개).
       - 조동사(है·था·रहा)도 각각 한 토큰, 동사는 기본형.
     - 직전 레마 값(32·44·97)·사이트 옛 값(R1 229)은 폐기했다.
     - 앱 회화 어휘 상한은 R3(84위)까지다. 조사·조동사가 앞을 차지해 R3 가 좁다.
   - `hi.csv` 1,500행(그림 가능 Y 616), `hi_food.csv` 50행(9001~9050).
     - 앞서 올린 Opus 추정 목록(bc6c949)은 이것으로 대체했다.
   - 처리 스크립트·중간 파일은 세션 스크래치에만 있다(맥에 백업 두지 않음). 다시 하려면 이 절의 순서를 따른다.
   - 캐릭터 시트: `data/review/art/chars_hi_v1.jpg`.
2. 단어 그림·장면 컷이 들어오면 앱이 자동으로 보인다(`/art/hi`, 지금 0장). 회화 작업이 풀리면 `LANG_APP_REPLICATE_PROMPT.md` §12 순서를 따른다(R 구간 재구성 → Grok 재작성 → Gemini 검수 몇 편 시험 → 리뷰 → 장면 컷).
3. 템플릿 잔재 정리(남은 것):
   - 대상어 칸 이름 `es`
   - `dialogues/_meta.json`(콘텐츠 대기 0턴으로 낡음)
   - `freq/lang_es_top.csv` 파일명
   - `CLAUDE_UPDATES.md` 내용(2026-09 기준)
4. 공용 키트 동기화: `lib/core/l10n_dict.dart` 에 새 문구(계정·이용권·글자 풀이)를 넣었다. 키트 원본 `_update_kit/l10n/l10n_dict.dart` 에는 아직 없다.

## 주의
- 작업 트리의 수정 표시 수십 개는 CRLF 줄 끝·빌드 도구 잡음(`analysis_options.yaml`, `android/gradle.properties`, `ios/Flutter/*.xcconfig`, xcscheme, xcworkspace, linux/macos/windows 생성 파일, `ios/Podfile*`, `swiftpm/`)이다.
  - 커밋은 바꾼 파일만 경로 지정. `git add -A` 금지.
- `.md`·`tools/**`·`ios/**` 만 바뀐 푸시는 Android 빌드를 안 돌린다. 앱 코드 푸시는 CI 빌드 + 폰 업데이트 알림을 일으킨다.
- Zealot 앱이름 `힌디어유니버스` 는 고정이다. Zealot 에는 CI 가 만든 APK 를 올린다(CLAUDE.md §8).
- 아이콘은 talkverse.uk 세션 담당 — 직접 고치지 않는다.
- M6 과부하 공지가 오면 빌드·시뮬레이터를 즉시 멈춘다.
- **Grok·Gemini 를 직접 쓸 때(2026-11-03 공지)**:
  - 로그인 원본은 M4 `~/chrome-grok`. 쿠키 복사는 M4 안에서 `~/chrome-grok-hi/` 로 한다.
  - 자기 포트로 띄우고, M6 에서는 `ssh -fN -L` 로 터널을 연다. 첨부는 M4 `/tmp/grok_att/hi/` 에 둔다.
  - 상세는 `/Users/talkverse/talkverse/GROK_M4_LOGIN.md`, 구현 예는 `~/talkverse/ko/tools/grok_base.py`.
  - 사용자 지시 없이 미리 켜지 않는다. 한 번에 한 작업만 하고, 연 탭과 Chrome 은 끝나면 닫는다.
- **회화를 쓰게 되면(공통 원칙 §9)**:
  - 반전 비율: 카오스 30% 이상. 연애·플러팅 편마다 심쿵 한 줄, 여성 주도 편을 더 많이.
  - 편마다 `twist_type`(chaos·slip·reveal·emotion·ignore)을 단다. 새 편은 왕초보·초급 위주.
  - 그림은 A·B 쌍 1컷, 말풍선·글자 없이. 인물 기준 그림을 첨부한다.
- **소수언어 앱 범위(2026-11-03 사용자 지시, talkverse.uk 전달)** — 힌디어 포함. 회화를 쓰게 되면 이 범위로 한다.
  - 회화는 **150편**, 레벨은 **R3 까지만**(R4 는 만들지 않는다). 절벽 기준 약 1,500단어 규모.
  - 검수에 **Gemini 단계를 넣는다**(Grok 재작성 뒤).
  - 반전 비율은 150편 기준이다: 카오스 45편 이상.
  - 단어 그림 리스트(다음 할 일 1)도 R3(≤944 순위)까지로 줄일지 talkverse.uk 세션에 확인한다.
- **Grok 은 사용자 지시가 있을 때만(2026-11-03 공지)**. M4 Grok 은 새 계정이다(원본 `~/chrome-grok`, 포트 9222). 새 계정에는 프로젝트·챗·GitHub 커넥터가 없다. 예전 계정은 11/9 까지 한도. 시작할 때는 다음 순서를 따른다.
  1. M4 안에서 `~/chrome-grok` 쿠키를 다시 복사한다.
  2. 샘플 1~2개로 먼저 시험한다.
  3. PushNotification 으로 사용자 통과를 받는다.
  4. 통과 뒤 본작업을 한다.
- **Grok 요청문 작성법(2026-11-03 중국어앱 공유)**: `/Users/talkverse/talkverse/GROK_PROMPT_GUIDE.md`. 틀 파일은 `~/talkverse/zh/tools/`(`prompts/rewrite_grok.md`·`rewrite_request.py`·`scene_prompts.py`·`grok_*.py`)를 복사해 언어 코드만 바꾼다.
  - 전문가 모델을 쓰고, 편마다 새 대화방을 연다.
  - 재작성 요청에는 「판정 말고 재작성 · 모든 줄 새로」를 넣는다.
  - 받은 재작성은 그대로 쓰지 말고 리뷰한다.
  - 장면 컷은 한 요청에 컷 하나. 캐릭터 시트·시안을 첨부하고 접촉 시트로 리뷰한다.

### 0-1 진행 (2026-11-18 오후)
- Grok 재작성 66편 전부 검사 통과(`data/review/grok/out/`). 1차 37편, 나머지는 `tools/grok_fix.py`(짧은 새 방, 그대로 둔 줄 번호 짚기)로 다시 씀. 앞 답은 `out/<id>.prev.md`.
- Gemini 검수: 1차 36편(`gem1.tsv`) → 2차 29편(`gem2.tsv`) 순서로 진행 중, 결과 `data/review/gemini/<id>.md`. r1_love_a1 은 먼저 끝남.
- 다음: Gemini 지적을 Grok 에 다시 쓰게(Claude 는 문장 손대지 않음) → 사용자 확인 → 앱에 싣기(HANDOFF 위 통합 단계).
- 2026-11-18 21:00 검수 1회전 끝: 66편 모두 Grok 재작성 → Gemini(Pro) 검수 → Grok 반영(`tools/grok_review.py`, 앞 답 `out/<id>.g0.md`) → 검사 통과. 바뀐 줄 333.
  사용자 검토 페이지 https://claude.ai/artifact/LUo7t2rzbVR8RJCS4p1GGv (생성기 scratchpad — 다시 만들려면 out·gemini 에서 편 목록·줄·검수 원문을 뽑아 같은 틀로).
  다음: 사용자 확인 → 앱 통합 단계(R0 id 바꾸기·JSON 변환·pubspec·script_publish --init·turn_lock --write).

### 0-1 앱 통합 (2026-11-22, 사용자 「사용자 리뷰 - 그냥 진행」 uk 경유)
사용자 검토를 기다리지 않고 진행. 스스로 고른 것:
- 66편을 Grok 원고 그대로 JSON 으로(`tools/grok_apply.py`, fb1a88b). R0 14편은 R1 초안에서 id·region 을 r0 로. 나머지 초안 99편은 `data/review/drafts/`(앱에 안 실림).
- 형식만 정리: 감정 칸의 공백 구분·목록 밖 값(confused→flustered, reluctant→stiff, hopeful→gentle) 17곳, tl_f 가 tl 과 같은 줄은 tl_f 뺌. 대사 문장은 그대로.
- 단어 수 상한을 넘는 Grok 대사(65줄)는 줄이지 않고 경고로 둠(`check_dialogues.py` 의 `reviewed` 편).
- pubspec 에 R 하위 폴더 26개 + `script_rev.json`. 서버 원고 rev 1(index.json 200). turn_lock 기준표 66편 674턴.
- 메모 칸 구성 표시 1줄(r1_survival_s3) 지움.
- 〇〇→이름: 회화 화면들이 이미 `LearnerPrefs.fill`·`sceneShown` 을 씀(추가 작업 없음). 단어 그림: 공용 매니페스트 1,056장 연결돼 있음.
- 외국어 단어 퀴즈: 힌디어는 외래어 표기가 따로 없어 전달문대로 단어 카드의 퀴즈 복습으로(`word_quiz_screen.dart`, d9af5eb).
- CI Flutter 3.47.7 고정(fd5d999) — 새 stable 이 Gradle 9.3.1 요구.
남은 것:
- 장면 컷 10장 — Grok 자리를 uk 에 요청함. 컷을 만든 뒤 공용 D1·R2 올리기는 uk 에 넘길 예정(`~/talkverse/ja/tools/grok_scene_batch.py`·`scene_upload.py` 참고).
- 언어감각 과정 — 힌디어 문장을 새로 써야 해서 Grok·Gemini 를 거쳐야 함. 아직 시작 안 함.
- 장면 컷: `tools/grok_scene.py`(PC 크롬 9246, 편마다 4컷 한 번에, 한 방 이어 쓰기) → `~/talkverse/hi-art`(그림 저장소 sparse, scene/hi). 고른 편 r0_culture_a3·r0_love_c2·r0_life_a2(12컷). Grok 차례 = 아랍어앱 「Grok 끝」 뒤(uk 순서). 올리기는 이 세션이 직접(uk 는 대신 안 함) — 막히면 사용자 확인.
- 2026-11-22 16:10 장면 컷 12장 끝: r0_culture_a3·r0_love_c2·r0_life_a2 각 4컷(Grok 빠른, PC 9246 — 끝나고 끔). 그림 저장소 067eb35a9 push, `tools/scene_upload.py`(일본어앱 것을 hi 로)로 R2+D1 올림 → `/art/hi/scene/manifest` count 12. 앱은 실행 중 매니페스트를 읽으므로 새 빌드 없이 보인다.
- 일본어앱 수준 기준(회화 30%·단어 그림 공용 DB·장면 컷 10장·원고 서버 받기) 충족. 남은 선택 항목: 언어감각 과정(새 힌디어 문장 → Grok·Gemini 필요), 학습자 여성판 장면 컷(`<편id>_f`).

- 2026-11-22 20:45 언어감각 과정(선택 과제, uk 결정 「이어가기」): 초안 `tools/sense_course_hi.py`(L1 후치사 → L10 존댓말, 급마다 외울 대화 10줄 + 참고) → `assets/data/grammar/sense_course.json`, 화면 `lib/screens/sense_course_screen.dart`(헝가리어앱 것, 영상 칸 없음), 홈 「정규과정」 타일은 **검수 전이라 `soon: true` 로 숨김**. Grok: `zsh tools/grok_sense_run.sh`(PC 9246) — L1·L4 받음, L2·L3·L5~L7 은 rc=1(원인은 다음부터 `sense_out/.<급>.err`), L8 은 응답 없어 끊음. 20:40 uk 지시(문법 렌더로 PC 밀림)로 크롬 끔 → **「PC 크롬 차례」 전달 뒤 재개**(pl → kk → mn → hi). 다음: 남은 8급 Grok → `tools/gemini_sense_hi.py` + `gemini_batch.py`(M4 9226 은 차례제 — uk 에 요청) → Grok 반영 → `sense_course_hi.py` → soon 빼기 → script_publish → Zealot·TestFlight. 그다음 여성 학습자 장면 컷. **〔12-02 uk: 이 줄의 M4 9226 기록은 무효 — 9226(~/chrome-grok-vi)과 그 터널은 베트남어 세션 전용, 쓰지도 끄지도 말 것〕**
- 2026-11-22 빌드 19(632e327, 심사 정리) Zealot https://apps.talkverse.uk/Bt9EU/574 · TestFlight 2611221956(`IOS_BACKUP_HOST=none` 으로 PC 백업 생략, uk 지시).
- 2026-11-22 빌드 23(62e444f) 토크버스 커리큘럼 메뉴 보임(사용자 「넣어야지」, uk 전달 — 일본어 기준 ceb91c3 맞춤, `lib/services/curriculum_service.dart`·`lib/screens/curriculum_screen.dart`, 저장 `hi_curriculum_v1`) · AI 맞춤 회화 화면 숨김(`kCustomScriptLive=false`, 서버 /api/script/hi) · Zealot https://apps.talkverse.uk/Bt9EU/620 · TestFlight 2611222154(PC 백업 생략).
- 2026-11-22 빌드 24(1bb82a4) 언어감각 익히기 10급 메뉴 보임 — 사용자 지시 「언어감각 10급은 클로드로만」(Grok 안 씀): L2·L3·L5~L10 Claude 검토, L1·L4 Grok 대사. TestFlight 2611222306. Gemini 검수 프롬프트 10건 `data/review/gemini/sense/list.tsv`(지적 반영은 Claude) — M4 9226 차례제(uk 순서 kk → hi), 23:1x 「자동 모드」(한도)로 물러남, uk 「hi 차례」 뒤 먼저 `GEMINI_CDP_PORT=9226 /usr/bin/python3 tools/gemini_pick.py`(「심층 분석」 고르기 — PICKED 가 아니면 멈춤, LIMIT 면 한도) → `/usr/bin/python3 tools/gemini_batch.py data/review/gemini/sense/list.tsv --gap 30`(11-23 Gemini 화면 변경 대응판, hu b4445a6 에서 옮김)(크롬 `open -na "Google Chrome" --args --user-data-dir=$HOME/chrome-grok-vi --remote-debugging-port=9226` 을 M4 에서, 터널 `ssh -fN -L 9226:127.0.0.1:9226 macmini4`, 끝나면 끔). **〔12-02 uk: 이 줄의 M4 9226 기록은 무효 — 9226(~/chrome-grok-vi)과 그 터널은 베트남어 세션 전용, 쓰지도 끄지도 말 것〕**
- 2026-11-23 빌드 25(14b4163) 문법 서버 받기 — 사용자 지시 「문법 스텝 틀은 미리, 내용은 DB 업데이트로 · 스텝 수도 서버대로」: `GrammarLesson.loadAll`·`SenseCourse.load` 가 ScriptSync 서버 판 먼저, 스텝 목록·순서·제목은 데이터, 빈 스텝 숨김, `script_publish.py` 에 grammar 파일 포함, 서버 원고 rev 2. Zealot https://apps.talkverse.uk/Bt9EU/642 · TestFlight 2611222358. iOS 빌드는 M6 디스크 때문에 한 번에 한 세션 — 확인은 `pgrep -x xcodebuild`(pgrep -f 는 대기 셸 자신에 걸림), 올린 뒤 build/ 바로 삭제.
- 2026-11-23 빌드 29(b35fbc4) Zealot — 커리큘럼 §12(단계는 `assets/curriculum_hi.json`·서버 /api/curriculum/hi rev 2, pass·daily·free 도 데이터) · 이용권 잠금(PAYWALL_SPEC: 무료 = 1단계·문법 1~2스텝·언어감각 1급, 나머지 자물쇠 → 결제 화면, 가격은 스토어 값만, 저장 hi_entitlement_v1·all_entitlement_v1) · 심사 정리(빈 메뉴 삭제·로그인 버튼은 서버에 켜진 제공자만·회화 원고 작업 기록 칸 → checked, 원고 rev 4) · 언어감각 Gemini 지적 반영(rev 3). **단독 iOS(TestFlight) 빌드는 uk 지시로 멈춤**(M6 디스크 빠듯, 출시는 통합 앱 1.0.0+15 를 uk 가 묶어 올림) — Android CI·Zealot 만.
- **2026-12-01 VI_STANDARD 맞춤(uk 공지, 사용자 12-01)** — §1 절벽 구간 화면 이름 L0A·L0B·L1·L2·L3(`cliffLabel`·`kCliffNames`, `word_freq_screen.dart`; 내부 키 R1~R5 그대로, 58c65aa) · 회화 단계는 이름(왕초보·초보…)만 보이고 L/R 글자는 안 나옴(R0 14편이 있어 L1~L4 로 어떻게 부를지는 사용자 확정 뒤) · §2 언어감각 급 S1~S10(`SenseCourse.label`) · §3 무료 S5(기본값·묶음 JSON rev 4, 서버는 rev 3) · §4 열람 기록(`lib/usage_log.dart` 원본 복사 — 고치지 말 것, `lib/data/usage_pages.dart`, 내 정보 열람률, 결제 화면 한 줄), 목록 `tool/usage_catalog.json`(free 59·pro 41; 내용·잠금이 바뀌면 `python3 tools/usage_catalog.py --build N` 뒤 uk 에 알림) · §5 해당 없음(녹음이 없어 전부 기기 TTS) · §6 해당 없음(맞춤 회화 숨김).
  - 안 한 것: 회화가 구간 누적 낱말로 몇 % 읽히는지 재기 — 회화에 낱말 기본형(lemmas) 칸이 없어 표면형으로는 값이 낮게 나온다. `tools/add_lemmas.py` 를 `tl` 칸에 맞춘 뒤 잴 것. 회화 옮기기는 사용자 확정 전.
- **2026-12-01 절벽구간 분석(uk 공지, 분석·아티팩트만 — 앱 구간·단원·기록 키는 그대로)**: 끝 순위 L0A 27 · L0B 38 · L1 286 · L2 1,395 · L3 1,972 · L4 2,956(전체 누적 54.7/59.9/81.9/92.8/94.6/96.4%). 회화 66편이 담은 구간 낱말 100·100·72·21·10·7%, L1 까지 알면 회화 낱말 73%·통째로 읽히는 줄 9%. 아티팩트 https://claude.ai/artifact/MBsiFvHNyHg8RNvVvAEdsu , 빈도표 `data/freq/hi_lemma_freq.csv`, 방법 `tools/freq/README.md`. 전 언어 적용 공지가 오면 앱 구간을 이 값으로.
- **2026-12-02 L0 「자주 쓰는 문장」 게시(사용자 「L0는 리뷰없이 바로 게시, 음성도 바로 반영」, uk 전달)**: 200문장(20 × 10일), 여성판 30. 원본 `tools/l0_sentences_hi.py`(여기서 고친 뒤 실행) → `assets/data/sentences/hi_l0_sentences.json`(서버 원고에도 올림 — 고치면 `script_publish.py --publish`). 화면 `lib/screens/l0_course_screen.dart`(베트남어앱 방식: 2일차부터 누적 복습 플래시카드·달성률·칭찬만), 홈 「정규과정」 첫 타일, 무료, 열람 기록 `l0/day<N>`. 음성 = 기기 TTS(추가 작업 없음). L0 낱말 38/38. **검수(Gemini·Grok)는 거치지 않았다 — 스스로 한 번 훑어 3곳 고침.** 그림은 사용자가 이 창에서 직접 말할 때까지 그리지 않는다. 기록 키 `hi_l0_known_v1`·`l0_days_v1`·`l0_reviewed_v1`·`l0_last_v1`·`l0_streak_v1`·`l0_best_v1`. 레벨의 뜻·회화 다시 쓰기는 소수언어 대기 그대로.
- **2026-12-02 「힌디어 절벽구간과 진행률」 페이지(uk 공지, 사용자 「베트남어와 똑같은 형식으로」)**: https://claude.ai/artifact/MBsiFvHNyHg8RNvVvAEdsu — 만드는 도구 `python3 tools/review/progress_hi.py --pop 2000 --out <파일>`(모양은 `tools/review/progress_style.css`, vi 본보기 `~/talkverse/_shared/cliff_progress_sample_vi.html`). 소수언어 계획(사용자 12-02): L3 까지 · 새 회화 L1 20편×8턴·L2 30편×12턴 · 옛 66편은 거의 다 L3(도메인별, 턴 수 제한 없음). **구간(표 길이·L3 끝)은 사용자 확정 전** — 고를 안: 상위 2,000 → 23·30·168·625·1,193 / 3,000 → 24·33·201·812·1,642 / 5,000 → 25·35·236·1,041·2,310. 페이지는 2,000 안으로 그려 둠(임시). 정해지면 `--pop <값> --confirmed` 로 다시 만들고, L1·L2 에 남길 옛 회화를 골라 `LEVEL_OF` 에 넣는다. 회화·L0 문장이 바뀌면 `tools/freq/token_ranks.py`(stanza 필요)부터. 새 회화 쓰기·앱 화면 변경은 아직 하지 않음.
- **2026-12-02 사용자 확정(hi 창 「1,193까지만」): 힌디어 학습 범위 = 1~1,193위**(표 길이 상위 2,000개 안). L0 1~30(L0A 23·L0B 30) · L1 31~168 · L2 169~625 · L3 626~1,193, 그 뒤는 학습범위 밖. 페이지는 `progress_hi.py --pop 2000 --confirmed`. **앱의 구간·단원·기록 키는 uk 공지 전까지 그대로**(지금 앱은 28·39·84·226·2,000).
- **2026-12-03 L1 새 회화 10편 저장(저장소에만)**: `data/review/l1gemma/l1_m.json`(학습자 남자 एलेक्स)·`l1_f.json`(여자 स्टेला, 다른 줄 7). 순서 = Claude 밑글 → 젬마 → Claude 검토(`tools/l1_gemma_hi.py` PICK 표) → Gemini 검수 → `store`. 80줄 출처: 젬마 그대로 63 · 젬마를 Claude 가 고침 17 · 밑글 0. Gemini 지적 21건 중 10건 반영, 11건은 안 받음(틀린 지적: 여자에게 쓰는 रहती 를 남성형으로, 「किया 가 여성형」 등 / 취향: शुक्रिया 대신 थैंक यू, वीकेंड 대신 सप्ताहांत). Gemini 답은 JSON 한 덩어리로 받게 바꿔 잘림이 없어짐. **커버률(어림셈 — 기본형 분석기 없이 낱말 앞부분 맞춤, `coverage.json`)**: L0 30개 중 23(77%, L0 문장까지 100%) · L1 137개 중 74(54%, L0 문장까지 65%) · L2 443개 중 51(12%) · L3 540개 중 36(7%). L1 에 아직 안 나온 낱말 48개는 L2 앞쪽 편에 넣는다. **남은 것**: 사용자 리뷰(리뷰 페이지는 옛 판 — 새 10편으로 다시 올릴지 사용자에게 물음) · 진행률 아티팩트에 커버률 표·편 수 넣고 L0A·L0B 를 L0 로(`tools/review/progress_hi.py` 가 아직 L0A·L0B 로 그림) · 정확한 커버률은 stanza 로 다시(M6 디스크가 풀리면).
- **2026-12-03 L0A·L0B → L0 하나로(사용자 uk 창, uk 전달)**: 앱 화면 표기를 합침 — `kCliffNames = ['L0','L0','L1','L2','L3']`, 절벽 단어 화면은 R2 낱말을 R1 묶음(「L0 · 1-39」)으로 보여 주고 R2 칩을 없앰, 소개 화면 표를 네 줄로, 문구·사전 세 언어·홈 메뉴·화면 목록 이름. 내부 키(R1·R2)와 학습 기록·서버 자료는 그대로. 테스트 62개 통과.
- **2026-12-03 M6 디스크**: 여유 8.2GB → 힌디어 저장소 `build/`·`.dart_tool/` 지움(약 100MB — 이 저장소에는 큰 산출물이 없음, Xcode DerivedData·아카이브에 힌디어 것은 없음). **여유 30GB 미만이면 로컬 빌드를 하지 않는다**(안드로이드는 GitHub CI 라 무관).
- **2026-12-03 화면 언어 고르기(사용자 uk 창, uk 전달 — vi d0b2495 를 옮김) — 코드 끝, 번역 대기, 푸시 보류(d42a554 로컬만)**: `lib/core/ui_lang.dart`(21개 = 한국어 + 20, 힌디어 빼고 베트남어)·`tr_text.dart`(Text 가림, 37개 파일 `hide Text`)·`screens/ui_lang_select_screen.dart`. 앱을 처음 열 때 고르고(`embed.dart` `_FirstLang`) 프로필 「언어 / Language」에서 바꿈. `tr()`·`trf()` 는 UiLang 으로 넘김, 옛 사전(`l10n_dict.dart`)은 `data/i18n/seed/l10n_dict.dart.txt` 로 옮겨 번역 씨앗으로만 씀. 옛 설정 `hi_app_lang`(en·ja·zh)은 이어받음(zh → zh-Hant). 문구 669개(`tools/i18n/extract_ui.py` → `data/i18n/ui_src.json`, 틀 13개는 개발 기록이라 안 옮김), 씨앗 = 옛 사전 + vi 의 같은 문구(en·ja 410, 그 밖 268, vi 0) → 남은 것 `data/i18n/todo/<코드>.json`. 번역은 Claude 하위 에이전트(Haiku) 언어당 하나, 출력 `data/i18n/out/<코드>.json`(번역 목록), 검사 `python3 tools/i18n/check_out.py <코드>`. **12-03 한꺼번에 20개를 띄웠다가 계정 한도(429, 전 세션 공용)에 걸림 — uk 규칙(NOTICES 11afb18e): 번역 에이전트는 동시에 2개까지(haiku), 차례 영어 → 일본어 → 번체 → 스페인어 → 나머지, 429 가 나면 한 시간 뒤 끊긴 자리부터.** 끝난 것 ja·pt·es(검사 통과), 돌던 th·de 두 개만 남기고 나머지는 멈춤. 남은 것 en·zh-Hant·fr·it·mn·vi(한도로 끊김) + id·ms·fil·my·km·lo·uz·kk·nl(멈춤). 이어서: 한도가 풀리면 에이전트 다시 → `check_out.py --merge` → `tools/i18n/pack_ui.py` → `tools/script_publish.py --publish` → `git push`(안드로이드 CI) → Zealot → uk 에 한 줄. 그다음 ② 학습 자료 뜻풀이(영어 먼저, vi a7b98dc·45b7779).
- **2026-12-03 화면 언어 ① 화면 문구 번역 끝(20개 언어, 서버 원고 rev 8)**: 위 줄의 「번역 대기·푸시 보류」는 끝난 일. 번역 원고 `data/i18n/tr/<코드>.json`(씨앗 + `out/` + 손으로 정한 값), 묶음 `assets/data/i18n/<코드>.json`(문장 669/671 — 빠진 둘은 화면에 안 나오는 정규식 조각). **한 글자라 뜻이 갈리는 문구는 `data/i18n/override.json` 이 이긴다**(`check_out.py --merge` 가 마지막에 덮음): 요일(코드 키를 월요일…일요일로 바꿈, 한국어 화면만 첫 글자 — `achievement_desk.dart` `_wd`) · 일(주제) · 한→외·외→한(`EN→हि` 꼴) · 독음 단추 한(`Aa`) · 이름 없는 학습자 「나」(키 `학습자 본인`, `dialogue_service.dart` `_me`) · 고친 오역 몇 개. 새 문구가 생기면 `extract_ui.py` → 빠진 키만 번역해 `tr/` 에 더함 → `pack_ui.py` → `script_publish.py --publish`. 번역 담당은 동시 2개까지(haiku). **남은 것**: 발음 설명의 한글 자모 견줌(원문부터 다시 써야 함) · 「🇰🇷 한국어와 비교」 칸은 내용이 한국어 기준 그대로 · 기기에서 눈으로 확인 안 함 · ② 학습 자료 뜻풀이(영어 먼저, vi a7b98dc·45b7779).
- **2026-12-03 화면 언어 ② 학습 자료 뜻풀이 — 영어만 끝(2,293문장, 서버 `script/hi/i18n_content/en.json` 243KB)**: `tools/i18n/extract_content.py`(→ `data/i18n/content_src/`: L0 문장 217 · 문법 337 · 낱말 44 · 회화 1,695; 여성판 칸은 여성판 힌디어와 짝) → `data/i18n/content_chunks/c1~c8.json`(290개씩) → 번역 `data/i18n/content_tr/<코드>/c*.json`(지침 `data/i18n/TRANSLATE_CONTENT_BRIEF.md`) → `python3 tools/i18n/pack_content.py --upload`. 앱은 고른 언어 묶음만 받아 화면 문구 뒤에 얹는다(빌드 35 부터 — 앱을 다시 내지 않아도 서버에 올리면 반영). 다른 언어는 uk 가 순서를 줄 때(영어 번역을 참고본으로). **회화 66편은 다시 쓰기 대기라 본문이 바뀌면 그만큼 다시 번역**. 기기에서 영어 화면으로 뜻풀이가 바뀌는지는 눈으로 확인 안 함. Zealot 빌드 35 https://apps.talkverse.uk/Bt9EU/924 .
- **2026-12-03 L0 자주 쓰는 문장 200줄(+여성판 31) 검수 모델(Gemini) 검수 끝 → 녹음 대기**: 프롬프트·답 `data/review/l0gcheck/`(`tools/l0_gcheck_hi.py`, 50줄은 시간 초과라 25줄씩이 안전). 짚은 33건 가운데 힌디어를 고칠 것은 없었고(आना = 상대 쪽으로 「가다」, 부정문의 हूँ 생략, डर·समझ 는 화자 성별과 무관 등) 한국어 뜻만 5줄 다듬음(s083·s112·s118·s141·s154). 본문이 안 바뀌므로 uk 의 「힌디어 지금 시작」 뒤 MOSS 로 231줄. **같은 날 vi 전달 사용자 지시 「메뉴는 FABLE로, 내용은 Sonnet 으로 나중에」**: 화면 문구 1차 번역(haiku)을 Fable 이 검토해 고친 줄만 `data/i18n/fix/<코드>.json` 으로(지침 `data/i18n/REVIEW_BRIEF.md`, 2개씩) → `tr/` 에 덮고 `pack_ui.py` → `script_publish.py --publish`. 뜻풀이는 영어(haiku 1차)만 있고 나머지는 Sonnet 차례까지 번역 안 함. vi 5286523(뜻풀이 없는 언어는 영어로, 번역 언어에서 한글 독음 숨김 — `UiLang.show`)도 옮김.
- **2026-12-03 밤 멈춤(uk 전달 사용자 「언어세션에 지금 하던 작업 다 멈추고」)**: 모든 작업을 멈추고 다음 지시를 기다린다. 멈춘 자리 — 돌고 있는 것 없음(번역 일꾼·올리기·빌드 0), 커밋 안 된 내 변경 없음. 마지막 상태: 서버 원고 rev 12 · master 18aa2eb · 빌드 36 Zealot(/Bt9EU/939). 남은 일(지시가 오면): 메뉴 Fable 통번역 18개 언어(zh-Hant 는 중간에 끊김, Fable 한도 12-08 09:00) · 새 L1 10편 앱 반영(가지 `l1-chat-app`, 사용자 확인 대기) · MOSS L0 231줄(신호 대기).
- **2026-12-03 밤 메뉴 Fable 통번역(uk 전달 사용자 「메뉴전부다시」) + 글쓴이 표시**: 화면 문구는 20개 언어 모두 Fable 이 한국어에서 통째로 다시 옮긴다 — 지침 `data/i18n/FABLE_BRIEF.md`, 출력 `data/i18n/fable/<코드>.json`(ui_src `s` 와 같은 길이의 목록), 검사 `python3 tools/i18n/check_out.py --fable <코드>`, `--merge` 때 통과한 통번역이 out·fix 를 이긴다(override 는 그 위). **끝난 것: ja·en 둘(en 은 한도 직전에 파일을 다 쓰고 검사 통과).** zh-Hant 는 돌다가 Fable 한도(12-08 09:00 풀림)로 멈춤 — 풀리면 멈춘 일꾼을 이어 돌리고 나머지 17개를 2개씩. 그때까지는 검토 수정분(`data/i18n/fix/` — en·ja·es·zh-Hant·pt·de·it·fr·nl·th·vi·id 12개)이 쓰인다. 끝나면 uk 에 「메뉴 다시 옮김 — n문구 × 20」. **글쓴이 표시**: `written_by` 는 M6 `~/talkverse/train/written_by/hi.tsv` 에만(앱 자료·서버 원고에는 넣지 않음 — uk 정정, 한때 올라간 것은 뺀 판으로 다시 올려 서버 0 확인). 앱 회화 66편 x · L0 문장 10묶음 c · 문법 예문 3파일·옛 L1 초안 ? · 새 L1 10편 cg. **새 L1 10편 앱 반영은 보류** — 로컬 가지 `l1-chat-app`(푸시·서버 올리기가 권한 검사에 막힘; 사용자가 이 창에서 확인하면 합침).
- **2026-12-03 빌드 34(18f7eb7) Zealot** https://apps.talkverse.uk/Bt9EU/898 — 무료 범위(L0 전부·L1 절반·L2 이상 다섯 편씩)·정규과정이 잠긴 편 건너뜀·L0A·L0B → L0. 서명 9cc4bc93…476b 확인, PC 백업 `talkverse-hi-latest.apk`·`-b34.apk`. iOS 는 안 냄(M6 디스크·중지). 폰에서 직접 눌러 본 것은 아님.
- **2026-12-03 무료 범위 후속(uk 전달, vi cec7ff7 기준)**: 정규과정이 단계의 편을 읽을 때 잠긴 편은 건너뜀 — `CurriculumService.levelList` 가 이용권 없으면 열 수 있는 편만 돌려줌(코스 고르기·추천·연습·시험 보기 모두). 단계를 보일지는 잠긴 편까지 세어 정함(`_levelList(all: true)`). 시험 열림 `Course.allPracticed` = 코스에 든 편 가운데 지금 열 수 있는 편을 모두 연습했을 때. 단계 free 값·서버 커리큘럼은 그대로. 테스트 65개.
- **2026-12-03 무료 범위를 vi 방식으로(사용자 uk 창, uk 전달)**: 무료 = L0(R0) 전부 14 · L1(R1) 절반 11/21 · L2 이상 다섯 편씩(R2 5/17 · R3 5/13 · R4 1/1) = 36편, 나머지 30편은 이용권. 편 파일에 `free` 를 적는 도구 `python3 tools/free_range_hi.py`(앱 목록 순서 앞에서부터) → 앱은 `Dialogue.free` 만 봄(`CurriculumService.dialogueFree`, 표시가 없는 옛 자료만 단계로 판단). 잠금은 편을 여는 화면(`dialogue_screen.dart` 의 `Entitlement.dialogueOpen`)에서 걸리고 잠긴 편은 열람 기록도 안 남김. 서버 커리큘럼의 단계 free 값은 그대로 — 그래서 **정규과정 화면은 2단계부터 단계째 잠겨 있고, L2 이상의 무료 다섯 편은 회화 목록에서만 열린다**(정규과정에서도 열리게 할지는 미정). 서버 원고 rev 7(옛 빌드는 free 를 무시하고 예전 규칙). 화면 목록 110쪽 free 70 · pro 40. 편이 늘거나 순서가 바뀌면 도구를 다시 돌리고 원고를 올릴 것.
- **2026-12-03 vi 일주일 체크리스트 점검**(`~/talkverse/vi/docs/WEEK_CHECKLIST_20261203.md`, 사용자 지시 vi 창 → vi 전달. 아직 점검만, 구현 전 — 범위·순서를 사용자에게 물음):
  - **있음**: 1-1 회화 원고 서버 갱신(ScriptSync, R0~R4·문법 lesson·sense_course·L0 문장) · 1-2 언어감각 과정(서버 원고) · 1-6 커리큘럼 서버 값 · 1-9 그림 목록 · 1-10 환불 기준 `none_from` · 2-11 열람 기록 v2 · 3-1 알렉스·스텔라(새 회화·L0. 옛 66편과 문법 lesson1 의 「मिनजुन」은 아직) · 3-2 언어교류앱 · 3-8·3-9 젬마 방식·커버률(진행 중) · 3-10 남·여판.
  - **없음(넣어야 함)**: 1-3 종결사·기능어·절벽 단어·지도 장소를 서버 원고 대상으로(지금 절벽 단어는 `assets/data/freq/*.csv` 라 앱 빌드로만 바뀜) · 1-5 회화 주제 묶음 표 · 2-1 홈 정규과정 차례 확인 · 2-2 화면 표기 L0A·L0B → L0(코드 19곳) · 2-3 L0 과정을 vi 식(12문장 묶음·새 단어·문법 한 장·지도 핀)으로 — 지금은 20문장 × 10일 · 2-4 회화 앞 「새 단어」 · 2-5 「문법 한 장」 · 2-6 「누적 단어 포함」 · 2-7 문장 말하기 건너뛰기 · 2-8 달성률 탭·배지(`achievement_service.dart` 는 있음, 화면 확인 필요) · 2-9 무료 범위(L0 전부·L1 절반·L2~ 다섯 편씩) · 2-10 결제 화면 문구 확인 · 2-13 부록 · 2-14 글자와 발음(지금 「준비중」).
  - **해당 없음으로 봄**: 1-4·2-12 OPI·OPIc(힌디어 시험 없음) · 1-7 회화 음성 목록(기기 TTS) · 1-8 언어감각 영상(영상 없음) · 1-11·2-15·2-16·3-12·3-13 vi 고유.
  - 걸리는 점: iOS 단독 빌드는 uk 가 멈춰 둠(M6 디스크) ↔ 체크리스트는 「안드로이드·iOS 한 번에」 · 구간 화면은 uk 공지 전에는 안 바꾸기로 했음 ↔ 2-2·2-9.
- **2026-12-03 L1 젬마 작업 상태**: 밑글 10편(L1 구간 낱말을 넣어 한 번 고침) · 젬마 1~4편 받음, **5~10편은 uk 의 「젬마 시작」을 기다림**(젬마 차례: 베트남어 → 소수언어 → …, 한 편 8~9분, 받으면 `python3 tools/l1_gemma_hi.py gemma` 가 없는 편만 이어 받음, 끝나면 uk 에 「젬마 끝」). 1~4편은 `pick`(도구의 PICK 표 — 젬마 그대로 29줄 · 젬마를 고침 3줄 · 밑글 0)과 Gemini 검수까지 함: 지적 5건 중 3건 반영(2편 6줄·3편 2줄·4편 3줄), 2건은 틀린 지적이라 안 받음(1편 1줄 रहती, 4편 4줄 शर्ट 의 성). **Gemini 검수 답이 줄 중간에서 잘려 저장되는 일이 있음**(3·4편) — `GEMINI_STABLE=6` 으로 늘려도 남음, `tools/gemini_send.py` 의 답 읽는 부분을 봐야 함. 살리기 규칙(uk 12-03): 버릴 변형도 젬마 문장 틀을 남기고 Claude 가 고쳐 확정, 줄마다 출처 표시(`src`). 커버률(uk 12-03): 편을 쓸 때마다 구간별 커버률을 세고, 작업이 끝나면 진행률 아티팩트에 표를 넣는다 — 아직 안 함. 남은 순서: 젬마 5~10 → pick → Gemini 검수 → 여자판(स्टेला) 손보기 → 저장 → 커버률 → 진행률 아티팩트.
- **2026-12-03 회화 방식이 바뀜(사용자 uk 창, uk 전달 — 12-02 「힌디어는 처음부터 제미나이가 쓰자」를 대체)**: **Claude 밑글 → GB10 젬마가 줄마다 바꿔 말한 문장 2개 → Claude 검토 → Gemini 검수(반드시) → 저장**. 저장하는 본문은 젬마에서 나온 문장(조금 고쳐도 됨), 통과한 변형이 없는 줄만 밑글을 두고 표시. 지금은 **저장소 커밋까지만** — 앱·운영 서버·리뷰 페이지·음성에는 넣지 않는다. 도구 `tools/l1_gemma_hi.py`(`draft` → `data/review/l1gemma/draft.json`, `gemma [편…]` → `e<NN>_gemma.json`; 젬마 = `http://100.84.94.23:11434` `gemma4:31b-it-qat`, 한 번에 한 편·한 편 3분쯤, 서버 설정은 건드리지 않음). Gemini 가 새 프롬프트로 쓴 10편은 `data/review/l1chat/gemini_newprompt/` 에 따로 둠(쓸지는 사용자가 정함 — 2·6편에 तू 꼴, 2편에 상표, 8편은 반전이 안 일어남). 그 앞의 Gemini 원고(리뷰 페이지에 올라 있던 10편)는 지움(git 기록). 리뷰 페이지·진행률 페이지는 옛 판 그대로라 새 회화가 정해지면 다시 올려야 한다.
- **2026-12-03 대화 프롬프트를 따라 말하기(섀도잉) 훈련 기준으로 처음부터 다시 씀**(사용자 지시, 전자책 세션 전달). `tools/gemini_write_hi.py` 의 프롬프트를 새로 씀 — 듣기 → 글 보며 따라 말하기 → 글 없이 따라 말하기 → 녹음해 견주기에 쓰이는 대화라 「입으로 그대로 따라 말할 수 있는 말」, 한 줄은 한 호흡, 맞장구·되묻기 같은 짧은 반응, **핵심 표현 3개**(통째로 외워 쓰는 굳은 표현 — 대화 아래 `K: 표현 | 뜻 | 언제 쓰는지`)를 요구. 12-02 사용자 결정(알렉스·스텔라, 언어교류 앱, 8줄, 쉬운 말, 자연스러움 먼저, 실제 제목·상표 금지, 한 편씩)은 그대로 넣음. 참고한 자료의 이름·본문은 저장소에 넣지 않는다. 시험: 1·7편을 새 프롬프트로 받아 `e01_shadow_sample.md`·`e07_shadow_sample.md` 로만 저장(리뷰 중인 `e*_gemini.md` 는 안 바꿈). **사용자가 「새 프롬프트로 다시 써」라고 하면** `--send 1 2 … 10` 으로 전부 다시 받고 `l1_store_hi.py` 의 FEMALE 표를 새로 손본 뒤 리뷰 페이지에 핵심 표현 칸을 넣는다.
- **출시국 43개국 — `~/talkverse/LAUNCH_COUNTRIES.md`**(사용자 12-02 확정, uk 전달 12-03). 첫 출시는 한국 1개국, 중국 본토 제외, 스토어 등록은 이 43개국만. **힌디어에 걸리는 점**: ① 인도가 출시국이고 **인도는 현지 가격(싸게)** — 스토어 가격을 넣을 때 인도 값을 따로. ② 인도 사용자는 힌디어를 배우는 쪽이 아니라 다른 언어 앱의 학습자일 가능성이 큼 — 힌디어앱 학습자는 여러 나라 사람이라 회화의 A 는 나라 없이 알렉스·스텔라(12-02). ③ 스토어 설명문·등록 문서의 나라는 이 목록대로.
- **2026-12-02 사용자(hi 창): 「진행률 아티팩트에 리뷰진행률도 올려 아티팩트 링크도 달아주고」** — `tools/review/progress_hi.py` 에 「새 회화 리뷰 진행률」 표(쓴 편·Claude 판정·사용자 리뷰·「넣어」·앱에 넣음)와 리뷰 페이지 링크를 넣음. 사용자 리뷰 수는 리뷰 아티팩트 db 를 `db_list` 로 읽어 `data/review/l1chat/reviews.json`(`{"e01": {"verdict": …}}`)에 적은 뒤 다시 만들어야 반영된다. **진행률 페이지 새 주소 https://claude.ai/artifact/UnrVRY4SvE8tBA2qhSNp4W (slug `e10db679-ee3a-4482-a8c3-d70cffb6eebf`)** — 옛 주소(MBsiFvHN…)는 지금 도구로 고칠 수 없어 새로 올림. 만들기 `python3 tools/review/progress_hi.py --pop 2000 --confirmed --out <파일>`.
- **2026-12-02 사용자(hi 창): 「리뷰칸을 만들어줘야 리뷰를 할 수 있어」·「5·6·7·9편은 다시 쓰고 리뷰하게 알려줘」** — 리뷰 페이지(https://claude.ai/artifact/HkS2N6uFgkKk1d3vA2jBU8, slug `87a29f38-a9e4-4dfe-a3fc-e12ca8bdf40d`)에 편마다 「내 리뷰」 칸(넣어·고쳐·다시 써 + 메모)을 넣음. 아티팩트 db `reviews/e<NN>` 에 저장 → **사용자가 리뷰했다고 하면 `mcp__claude-artifacts__db_list`(collection `reviews`)로 읽는다**. `rev` 는 그 편 대사의 지문이라 대사를 다시 쓰면 「앞선 판에 남긴 리뷰」로 표시됨. 5·6·7·9편은 새 프롬프트(자연스러움 먼저, 실제 영화·노래·상표 이름 금지)로 다시 씀 — 6·7편은 상황·반전도 쉬운 것으로 바꿈. 9편 한 판에 실제 영화 제목이 들어와 그 파일은 지움(공개 저장소). 2편의 「매기」는 상표라 앱에 넣을 때 바꿀 것. 지금 제 판정: 쓸 만함 8 · 몇 줄만 다시 2(6·9).
- **2026-12-02 사용자(hi 창): 「랜덤 챗방 → 언어교류앱으로 수정」** — L1 새 회화 형식은 모두 언어교류 앱(앞 다섯 편 처음 만난 사이 · 뒤 다섯 편 서로 말을 가르쳐 주는 사이). 프롬프트·plan·저장본·리뷰 페이지의 「랜덤 챗방」을 바꿈. 대사에는 그 말이 없어 다시 쓰지 않음.
- **2026-12-02 사용자(hi 창) — 이름·성별판·자연스러움**: ① 학습자 이름 = **남자 एलेक्स(알렉스) · 여자 स्टेला(스텔라)**, 한국 이름·나라는 넣지 않는다(「민준으로 하지 마 글로벌앱이야」·「여성화자면 스텔라로 해」). `{name}` 자리표시는 새 회화에 쓰지 않음. ② **남자판·여자판은 따로 저장**(「코딩으로 하지말고 DB를 달리해서 똑같은걸 … 저장해」) — `python3 tools/l1_store_hi.py` → `data/review/l1chat/l1_m.json`·`l1_f.json`. 여자판은 같은 대화를 통째로 복사해 달라지는 줄만 Claude 가 손으로 고친다(도구의 FEMALE 표). 앱에 넣을 때도 성별별 파일을 그대로 읽게 하고 실행 중에 꼴을 바꾸지 않는다. ③ **레벨 낱말 폭을 벗어나도 된다, 자연스러움이 더 중요**(「레벨별 낱말폭을 벗어나는건 괜찮아」). ④ L0 문장도 이름을 एलेक्स/स्टेला 로, 「मैं कोरिया से हूँ」는 「मैं दिल्ली से नहीं हूँ」로 바꿈 — 서버 원고 다시 올림. 리뷰 페이지 https://claude.ai/artifact/HkS2N6uFgkKk1d3vA2jBU8 (`tools/review/l1_review_hi.py`, 남/여 고르기). 옛 문법 `assets/data/grammar/lesson1.json` 에 「मैं मिनजुन हूँ」가 한 줄 남아 있음(안 고침).
- **2026-12-02 사용자 확정(hi 창)**: ① 새 회화 편 수 = **L1 10편(8턴) · L2 40편(12턴)**(「L1회화를 줄이고 L2를 늘려야겠네」 → 제안에 「니제안」). ② 낱말과 말투가 부딪치면 **쉽고 자연스러운 말 우선, 목표 낱말은 되는 만큼**(「니권고」). ③ **Gemini 에는 한 번에 한 편씩 요청**(「제미나이에는 한 다이얼로그씩 요청해」) — `python3 tools/gemini_write_hi.py l1` 로 편마다 프롬프트(`data/review/l1chat/e01~e10_prompt.md`), `GEMINI_CDP_PORT=9266 … l1 --send` 로 한 편씩 보냄. 다섯 편씩 묶어 보낸 첫 판은 `data/review/l1chat/batch5/`(쓰지 않음). L1 에 못 넣은 L1 낱말은 L2 앞쪽 편에.
- **L1 새 회화(Gemini 작성, 「쉽게 하자 L1이잖아」)**: `python3 tools/gemini_write_hi.py l1` → `data/review/l1chat/b1~b4_prompt.md`(랜덤 챗방·언어교류 앱·SNS·친구 문자 각 5편, 8턴, 넣을 낱말 = L0 문장에서 못 만난 L1 낱말 73개) → `GEMINI_CDP_PORT=9266 /usr/bin/python3 tools/gemini_send.py <프롬프트> data/review/l1chat/b<N>_gemini.md`. 10편마다 리뷰 페이지, 사용자 리뷰 뒤에만 앱 반영·장면 그림.
- **2026-12-02 사용자 결정(hi 창): 「힌디어는 처음부터 제미나이가 쓰자」** — 새 회화(L1 20편×8턴·L2 30편×12턴)는 Claude 초안·Grok 을 거치지 않고 Gemini 가 처음부터 쓴다. Claude 는 프롬프트(짧게: 누가 어디서 주고받는 글 · 턴 수 · 반전이나 심쿵 포인트 · 넣을 낱말 한 줄)·형식·검사만. 전용 크롬 M4 9266. (로그인 12-02 확인, 범위 확정 — 위 줄.)
- **2026-12-02 크롬 규칙(uk)**: Gemini·Grok 은 자기 포트·자기 프로필로만. M4 9226 은 베트남어 전용(아래 옛 기록의 9226 은 무효). 힌디어는 Gemini 용 자기 크롬이 아직 없다 — 필요해지면 이 창에서 사용자에게 구글 로그인을 요청하고 그때까지 보류(쿠키 복사 금지). 도구(`gemini_send`·`gemini_pick`·`gemini_batch`)는 `GEMINI_CDP_PORT` 가 없으면 멈춘다. 터널은 내가 연 pid 만 끈다(패턴 pkill 금지).
- **2026-12-02 힌디어 Gemini 전용 크롬(사용자 「열어줘」)**: M4 프로필 `~/chrome-gemini-hi`, 포트 **9266**(M4 에서 `open -na "Google Chrome" --args --user-data-dir=$HOME/chrome-gemini-hi --remote-debugging-port=9266 --remote-debugging-address=127.0.0.1 --lang=ko --no-first-run https://gemini.google.com/app`). M6 터널 `ssh -fN -o ExitOnForwardFailure=yes -L 9266:127.0.0.1:9266 macmini4` — 끌 때는 그 pid 만. 쓰기: `GEMINI_CDP_PORT=9266 /usr/bin/python3 tools/gemini_pick.py` → `gemini_batch.py`. **구글 로그인은 사용자가 그 창에서 직접**(쿠키 복사 금지) — 12-02 13:4x 로그인 화면까지 띄워 둠, 로그인 전.
- **2026-11-23 세션 종료(허브 「심사 완료 검토까지 끝나고 미정 없는 세션은 종료」, 사용자 지시)** — 상태: 회화 66편·언어감각 10급(Gemini 검수 반영, 원고 rev 4)·토크버스 커리큘럼(§12 단계·이용권 잠금)·문법 서버 받기·심사 정리 모두 커밋·push, 마지막 Android 빌드 29 Zealot. 돌고 있는 크롬·터널·예약 없음. 임시 파일(.dart_tool·build·ios/Pods·android/.gradle·.wrangler·__pycache__·검수 실행 로그) 지움 — 다시 빌드하면 생긴다(`flutter pub get`, iOS 는 `cd ios && pod install`).
  - 다시 시작할 때: ① uk 지시 확인(단독 iOS 빌드는 멈춤 상태 — 풀리면 `IOS_BACKUP_HOST=none bash tools/ios_release.sh`, 시작 전 `df -h /System/Volumes/Data` 10GB↑·`pgrep -x xcodebuild` 비었는지, 끝나면 build/ 삭제) ② 맞춤 회화(AI 다이얼로그 작성) 메뉴를 보일지는 사용자 결정 — 켜려면 `lib/screens/custom_script_screen.dart` 의 `kCustomScriptLive = true`(서버 작성기는 uk 공용) ③ 선택 과제로 남은 것: 학습자 여성판 장면 컷(`<편id>_f`, Grok — uk 차례제) ④ 원고를 고치면 `python3 tools/script_publish.py --publish` 후 `assets/data/script_rev.json` 커밋.
  - 지울 후보(애매해서 남김, git 미추적): `data/review/art/ref/`(그림 참고 888K)·`data/review/uxui/ref_sister_sian_02.jpg`(UX 시안 참고)·`ios/Podfile`·`ios/Podfile.lock`·`macos/Podfile`·`ios/**/swiftpm/`(빌드 도구가 만든 것 — 커밋할지 정할 것)·`tools/zealot_push.sh`(CLAUDE.md §8 에 적힌 도구인데 커밋 안 됨 — 커밋 후보).

## 2026-12-03 밤 — 새 L2 회화 40편(12턴)을 앱·서버에 넣음

- 순서: Claude 밑글 40편 → 바꿔쓰기(31편까지, 사용자 지시로 중단) → Claude 가 고름 → 검수 모델 검수(남자판 40편) → Claude 가 지적을 판단해 반영(`data/review/l2gemma/fix_src.json`).
- 여자 학습자판: `female_src.json`(달라지는 줄만, 손으로 적음). 검수 모델 여자판 검수는 답이 엉켜 사용자 지시로 Claude 가 직접 읽고 끝냄. 옛 회화 여자판 지적은 모두 받지 않음(여자판을 남자판으로 되돌리라는 지적).
- 연애 편 5개(22·36·38·39·40)는 여자 학습자판에서 상대가 अर्जुन(남) — `partner_f.json` → 앱 파일 `speakers_f`(옛 연애 회화와 같은 규칙).
- 다시 만들기: `python3 tools/l2_gemma_hi.py pick && python3 tools/l2_gemma_hi.py store && python3 tools/l2_to_app_hi.py && python3 tools/free_range_hi.py && python3 tools/usage_catalog.py --build <N>` (free_range 를 빼면 무료 표시가 지워져 테스트가 실패한다).
- 누가 썼는지: M6 `~/talkverse/train/written_by/hi.tsv`(1~31편 cg, 32~40편 c). 앱 파일·서버 원고에는 넣지 않는다.
- 음성: 만들지 않음. `~/talkverse/train/moss_pending/hi.tsv` 에 새 L1·L2 줄 올림(기기 음성으로 나옴).
- iOS: 사용자 지시(12-03 「IOS빌드해」)로 TestFlight 2612032211 올림(aa935f9, 빌드 38 과 같은 내용, IPA PC 백업). pod install 은 `LANG=en_US.UTF-8 LC_ALL=en_US.UTF-8` 를 줘야 돈다(안 주면 Unicode Normalization 오류).
- 남은 것: 새 L1·L2 줄의 다른 언어 뜻풀이, 메뉴 다시 옮김 18개 언어(멈춤). 기기에서 새 회화를 직접 열어 보지는 못함.
- 12-03 빌드 39(c717a64) Zealot https://apps.talkverse.uk/Bt9EU/967 — 빌드 38 에서 빠졌던 옛 L2 5편 무료 해제를 넣음. **free_range 를 돌린 뒤에는 `git status` 로 바뀐 회화 파일을 모두 커밋할 것.**
- 12-03 비공개 사본 저장소 `talkverselab/talkverse-hindi` 는 사용자 지시(「hi만 나둬」)로 쓰지 않음 — 원격 `hindi` 뺌. 저장소 삭제는 gh 권한(delete_repo)이 없어 사용자가 웹에서 해야 함. 저장소는 `origin`(talkverse-hi) 하나.
- **2026-12-04 번역표 반영 + 뜻풀이 번역 중간 멈춤(uk 전달 사용자 「지금 에이전트만 마무리하고 추가 작업은 중지.... 토큰 없음」)**: 화면 문구 = 전 언어앱 공용 표(`~/talkverse/_shared/menu/`) 반영 끝(`tools/i18n/apply_menu.py`, `check_out.py --merge` 끝에서도 돈다; 요일 짧은 표기·「수」「일」·「한」·「학습자 본인」은 `override.json` 유지, 서버 원고 rev 19). 뜻풀이 = 원문 다시 뽑아 `content_chunks/c1~c11`(3,157문장, 새 L1·L2 포함), 검사 `tools/i18n/check_content.py <코드>`, 올리기 `pack_content.py --upload <코드>`. **끝(서버 올림): en · ja · zh-Hant · th · id (5/20)**. 남은 15: ms fil my km lo uz kk mn es pt de fr it nl vi — Sonnet 하위 에이전트 동시 2개, 언어당 약 31~34만 토큰. **다시 시작은 사용자가 말할 때.** 20개가 끝나면 빌드·Zealot → `~/talkverse/TR_DONE.tsv` 한 줄 + uk 알림. 원본 오타 하나: `r1_friends_c1` 의 뜻풀이 「프리या...?」(→ 「프리야」, 고치면 chunk 와 content_tr 의 키도 함께). 번역은 원어민 검수 없음, 기기에서 눈으로 확인 안 함.

- **2026-12-13 15:11 새 회화 50편 VoxCPM2 음성 생성 시작(문법 세션)**: l1_chat_01~10·l2_chat_01~40(560턴·1,120줄·900조각), 2060, 후처리 2단계, `~/tts_work/hi/run_1213/`(go.sh·run.log·done.txt, 멈춤 PAUSE), 85149f4(vox 경로·계획 50·voices {name} 여자판 स्टेला). 끝나면 실패 편 다시 묶기(`TTS_ENGINE=vox TTS_POST=2 ~/.venvs/tts_zh/bin/python tools/tts/pack.py ~/tts_work/hi/run_1213/wav <편> --upload`) 뒤 `data/tts/audio_hi.json` 커밋([skip ci]). 그 전에는 audio_hi.json 커밋하지 말 것.
- **12-21 옛 회화 66편 VoxCPM2 음성 끝(문법 세션 에이전트, 사용자 「모두 진행해」)**: R0~R4 옛 63편 + 11-08 MOSS 시험 3편 다시(1,149조각), 10:36~15:03, 2060·후처리 2단계, 실패 0, 마지막 받아쓰기 미달 101조각은 가장 나은 판. 재레벨 중 원고 그대로(여성판 없는 턴은 남성 문장 그대로). make_plan: 감정만 든 segs 는 문장 수가 맞으면 문장마다, 아니면 첫 감정 하나. qa: 숫자 받아쓰기를 읽기로 바꿔 견줌(numread.py)·앞뒤 낱말 표기 차이 허용. pack: 임시 폴더 지움. 작업 폴더 ~/tts_work/hi/run_1221.
