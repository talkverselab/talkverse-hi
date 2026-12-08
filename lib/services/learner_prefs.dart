import 'package:flutter/foundation.dart';
import '../core/prefs.dart';
import '../core/ui_lang.dart';

/// 학습자 프로필(「나」) — 2026-11-02 사용자 지시 "성별이 정해지면 나가 나오는 거니까".
/// 회화의 화자 A = 학습자. 성별 → A 의 목소리(나중엔 장면 그림의 A 도), 이름 → `{name}` 자리.
class LearnerPrefs {
  LearnerPrefs._();
  static const _kName = 'learner_name';
  static const _kGender = 'learner_gender'; // male | female

  static final ValueNotifier<String> name = ValueNotifier('');
  static final ValueNotifier<String> gender = ValueNotifier('male');

  static Future<void> load() async {
    final p = await Prefs.getInstance();
    name.value = p.getString(_kName) ?? '';
    gender.value = p.getString(_kGender) ?? 'male';
  }

  static Future<void> setName(String v) async {
    name.value = v.trim();
    (await Prefs.getInstance()).setString(_kName, name.value);
  }

  static Future<void> setGender(String v) async {
    gender.value = v == 'female' ? 'female' : 'male';
    (await Prefs.getInstance()).setString(_kGender, gender.value);
  }

  static bool get isFemale => gender.value == 'female';

  /// 화자 코드 → 목소리 성별. A = 학습자(프로필), C = 남성 조연, 그 밖(B·D) = 여성.
  static String voiceGender(String speaker) => speaker == 'A' ? gender.value : (speaker == 'C' ? 'male' : 'female');

  static final _deva = RegExp(r'[\u0900-\u097F]');

  /// 이름을 안 넣은 학습자의 기본 이름 — 빈칸 기호(○○) 대신 보인다(uk 화면 리뷰 12-09).
  /// 힌디어 줄은 데바나가리, 한국어 화면의 한국어 줄은 한글, 그 밖(번역 줄)은 로마자.
  static String defaultName({bool deva = false, bool hangul = false}) {
    final f = isFemale;
    if (deva) return f ? 'स्टेला' : 'एलेक्स';
    if (hangul) return f ? '스텔라' : '알렉스';
    return f ? 'Stella' : 'Alex';
  }

  /// 본문의 `{name}` 치환. 이름이 없으면 기본 이름.
  static String fill(String text, {bool ko = false}) {
    if (!text.contains('{')) return text;
    final hangul = ko && UiLang.code == 'ko';
    final n = name.value.isNotEmpty ? name.value : defaultName(deva: !ko && _deva.hasMatch(text), hangul: hangul);
    var out = text.replaceAll('{name}', n);
    if (hangul && n.isNotEmpty) {
      // 받침 없는 이름 뒤의 「이에요·이야」 → 「예요·야」
      final c = n.codeUnitAt(n.length - 1);
      if (c >= 0xAC00 && c <= 0xD7A3 && (c - 0xAC00) % 28 == 0) {
        out = out.replaceAll('$n이에요', '$n예요').replaceAll('$n이야', '$n야');
      }
    }
    // 나라·도시 자리 — 기본값 「한국·서울」(uk 12-09, 프로필에서 고르게 되면 바꾼다). 심사 화면에 ○○ 를 남기지 않는다.
    if (!out.contains('{')) return out;
    final deva = !ko && _deva.hasMatch(text);
    String place(String koWord, String t, String hi, String en) {
      if (deva) return hi;
      if (hangul) return koWord;
      return t == koWord ? en : t;
    }
    return out.replaceAll('{country}', place('한국', UiLang.tr('한국'), 'कोरिया', 'Korea')).replaceAll('{city}', place('서울', UiLang.tr('서울'), 'सियोल', 'Seoul')).replaceAll(RegExp(r'\{[a-z_]+\}'), '');
  }
}
