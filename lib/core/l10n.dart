import 'ui_lang.dart';

export 'ui_lang.dart';

/// 화면 문구 — 고른 화면 언어(UiLang, 21개)로. 번역 묶음에 없으면 한국어 그대로.
/// (빌드 34까지는 앱 안 사전 세 개(English·日本語·中文)였다 — 2026-12-03 서버 원고 묶음으로 바꿈, 옛 사전은 번역 씨앗으로 data/i18n/seed/ 에.)
String tr(String ko) => UiLang.tr(ko);

/// 보간 문구 — 템플릿의 `{0}`, `{1}`… 자리에 값을 채운다. 틀째로 번역한 뒤 값을 넣는다.
/// 예) trf('{0}단계 · 문장당 {1}초', [stage, sec])
String trf(String template, List<Object?> args) {
  var s = UiLang.tr(template);
  for (var i = 0; i < args.length; i++) {
    s = s.replaceAll('{$i}', '${args[i]}');
  }
  // 영어: 「1 episodes」→「1 episode」(uk 화면 리뷰 12-08)
  if (UiLang.code == 'en' && s.contains('1 ')) {
    s = s.replaceAllMapped(_one, (m) => '${m[1]}1 ${m[2]}');
  }
  return s;
}

final _one = RegExp(r'(^|[^\d.,])1 (episode|turn|item|sentence|word|day|card|pattern|example|month|year|week|time|step|stage|session|lesson|line|minute|hour|letter|point)s\b');
