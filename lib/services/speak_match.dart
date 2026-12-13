import 'devanagari.dart';

/// 말하기 판정 — 인식 결과와 목표 문장을 단어 단위로 견준다 (언어 중립).
///
/// - 소문자화 · 문장부호 제거 · 라틴 문자 악센트 제거(é→e, ß→ss, ı→i …)
/// - 단어 단위 LCS 비율 ≥ [threshold] 이면 통과. 3단어 이하 문장은 전부 맞아야 통과.
/// - 라틴 문자가 아닌 언어(힌디어·페르시아어)는 악센트 제거 없이 단어로 견준다.
class SpeakMatch {
  SpeakMatch._();

  static const double threshold = 0.7;

  static const Map<String, String> _fold = {
    'à': 'a', 'á': 'a', 'â': 'a', 'ã': 'a', 'ä': 'a', 'å': 'a',
    'ç': 'c', 'č': 'c',
    'è': 'e', 'é': 'e', 'ê': 'e', 'ë': 'e',
    'ì': 'i', 'í': 'i', 'î': 'i', 'ï': 'i', 'ı': 'i', 'İ': 'i',
    'ñ': 'n',
    'ò': 'o', 'ó': 'o', 'ô': 'o', 'õ': 'o', 'ö': 'o', 'ő': 'o',
    'ù': 'u', 'ú': 'u', 'û': 'u', 'ü': 'u', 'ű': 'u',
    'ğ': 'g', 'ş': 's', 'ß': 'ss', 'œ': 'oe', 'æ': 'ae',
  };

  /// 비교용 단어 목록.
  static List<String> words(String s) {
    var t = s.toLowerCase();
    // 힌디어: 점 찍힌 글자(क़→क)·콧소리 부호(ँ→ं)를 단어장 표기로 맞추고, 숫자는 낱말로 푼다(외부 리뷰 12-13 —
    // 인식기가 「5」로 주거나 누크타를 빼먹어도 같은 말로 본다).
    if (Devanagari.isDevanagari(t) || RegExp(r'[०-९]').hasMatch(t)) {
      t = t.replaceAllMapped(RegExp(r'[०-९]'), (m) => '${m[0]!.codeUnitAt(0) - 0x0966}');
      t = t.replaceAllMapped(RegExp(r'\d+'), (m) {
        final n = int.parse(m[0]!);
        return n < _hiNum.length ? ' ${_hiNum[n]} ' : m[0]!;
      });
      t = Devanagari.normalize(t);
    }
    final b = StringBuffer();
    for (final ch in t.split('')) {
      b.write(_fold[ch] ?? ch);
    }
    t = b.toString();
    // 문장부호·기호 → 공백 (글자·숫자·결합 부호는 남긴다)
    t = t.replaceAll(
        RegExp(r"[^\p{L}\p{M}\p{N}\s]", unicode: true), ' ');
    return t.split(RegExp(r'\s+')).where((w) => w.isNotEmpty).toList();
  }

  /// 0~1. 목표 단어 중 순서대로 맞힌 비율.
  static double score(String target, String heard) {
    final a = words(target);
    final b = words(heard);
    if (a.isEmpty) return 0;
    if (b.isEmpty) return 0;
    return _lcs(a, b) / a.length;
  }

  static bool pass(String target, String heard) {
    final a = words(target);
    final s = score(target, heard);
    if (a.length <= 3) return s >= 0.999;
    return s >= threshold;
  }

  /// 0~100 힌디어 수사(단어장 표기 — 누크타 없음, 찬드라빈두는 normalize 가 아누스바라로 바꾼다).
  static const _hiNum = [
    'शून्य', 'एक', 'दो', 'तीन', 'चार', 'पाँच', 'छह', 'सात', 'आठ', 'नौ',
    'दस', 'ग्यारह', 'बारह', 'तेरह', 'चौदह', 'पंद्रह', 'सोलह', 'सत्रह', 'अठारह', 'उन्नीस',
    'बीस', 'इक्कीस', 'बाईस', 'तेईस', 'चौबीस', 'पच्चीस', 'छब्बीस', 'सत्ताईस', 'अट्ठाईस', 'उनतीस',
    'तीस', 'इकतीस', 'बत्तीस', 'तैंतीस', 'चौंतीस', 'पैंतीस', 'छत्तीस', 'सैंतीस', 'अड़तीस', 'उनतालीस',
    'चालीस', 'इकतालीस', 'बयालीस', 'तैंतालीस', 'चवालीस', 'पैंतालीस', 'छियालीस', 'सैंतालीस', 'अड़तालीस', 'उनचास',
    'पचास', 'इक्यावन', 'बावन', 'तिरपन', 'चौवन', 'पचपन', 'छप्पन', 'सत्तावन', 'अट्ठावन', 'उनसठ',
    'साठ', 'इकसठ', 'बासठ', 'तिरसठ', 'चौंसठ', 'पैंसठ', 'छियासठ', 'सड़सठ', 'अड़सठ', 'उनहत्तर',
    'सत्तर', 'इकहत्तर', 'बहत्तर', 'तिहत्तर', 'चौहत्तर', 'पचहत्तर', 'छिहत्तर', 'सतहत्तर', 'अठहत्तर', 'उनासी',
    'अस्सी', 'इक्यासी', 'बयासी', 'तिरासी', 'चौरासी', 'पचासी', 'छियासी', 'सत्तासी', 'अट्ठासी', 'नवासी',
    'नब्बे', 'इक्यानबे', 'बानबे', 'तिरानबे', 'चौरानबे', 'पचानबे', 'छियानबे', 'सत्तानबे', 'अट्ठानबे', 'निन्यानबे', 'सौ',
  ];

  static int _lcs(List<String> a, List<String> b) {
    final dp = List.generate(a.length + 1, (_) => List<int>.filled(b.length + 1, 0));
    for (var i = 1; i <= a.length; i++) {
      for (var j = 1; j <= b.length; j++) {
        dp[i][j] = a[i - 1] == b[j - 1]
            ? dp[i - 1][j - 1] + 1
            : (dp[i - 1][j] > dp[i][j - 1] ? dp[i - 1][j] : dp[i][j - 1]);
      }
    }
    return dp[a.length][b.length];
  }
}
