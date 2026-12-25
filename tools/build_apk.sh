#!/bin/bash
# 안드로이드 APK 를 이 맥에서 빌드해 Zealot 에 올리고 정리한다(사용자가 「빌드」라고 할 때만).
#   ~/talkverse/READY/build_turn.sh hi bash tools/build_apk.sh <빌드 번호> "<변경 내용 한 줄>"   (백그라운드로)
# 빌드 번호는 Zealot 의 마지막 번호보다 커야 한다. 서명은 android/key.properties(CLAUDE.md §1) — zealot_push.sh 가 SHA-1 을 확인.
set -euo pipefail
cd "$(dirname "$0")/.."
N="${1:?빌드 번호}"; NOTE="${2:?변경 내용}"
flutter pub get >/dev/null
flutter build apk --release --build-number="$N"
bash tools/zealot_push.sh "$NOTE"
flutter clean >/dev/null
flutter pub get >/dev/null
