import 'dart:convert';

import 'package:http/http.dart' as http;

import '../usage_log.dart';
import 'account.dart';

/// 화면 열람 기록의 화면 ID와 환불 기준(~/talkverse/_shared/talkverse_usage/USAGE_LOG.md, 한국어앱 a4094fd 를 옮김).
/// ID = 내용에 붙은 고정 이름. 목록 tool/usage_catalog.json(tools/usage_catalog.py)과 글자까지 같아야 센다.
/// 학습 한 단위를 열 때만 기록 — 목록·메뉴·설정은 기록하지 않는다. 무료 화면도 기록한다.
class UsagePages {
  UsagePages._();

  static String dialogue(String id) => 'ep/$id'; // 회화 한 편(회화 화면·커리큘럼 연습 공용)
  static String story(String level, String id) => 'story/$level/$id'; // 옛 L1 이야기(무료)
  static String sense(String lessonId) => 'sense/$lessonId'; // 언어감각 회차(내부 id L<n>-…)
  static String l0Day(int day) => 'l0/day$day'; // L0 자주 쓰는 문장 하루치(무료)
  static String grammar(int step) => 'grammar/$step'; // 문법 스텝(강의·테스트 같은 화면으로 셈)
  static const words = 'words/cliff', vocab = 'words/topic', wordCards = 'words/cards', wordQuiz = 'words/quiz';
  static const sentenceCards = 'sentences/cards', speaking = 'sentences/speaking', devanagari = 'devanagari', chunks = 'chunks';

  static void view(String page) => UsageLog.view(page);
}

/// 환불 기준 — 서버 rule.none_from(비율)이 먼저, 못 받으면 이 값(talkverse.uk/refund/ 와 같은 30%).
class RefundRule {
  RefundRule._();
  static const defaultPct = 30;
  static const url = 'https://talkverse.uk/refund/';
}

/// 「내 정보」 열람률 — GET /v1/usage/summary?lang=hi. 로그인 전·실패면 null.
class UsageSummary {
  final int viewed, total, cutPct;
  const UsageSummary(this.viewed, this.total, this.cutPct);
  int get pct => total == 0 ? 0 : (viewed * 100 / total).floor();

  static UsageSummary? parse(Map<String, dynamic> j) {
    var v = 0, t = 0;
    for (final x in (j['tiers'] as List? ?? const [])) {
      final m = x as Map;
      if (m['tier'] == 'free') continue; // 유료 화면만(힌디어는 exam 없음)
      v += (m['viewed'] as num?)?.toInt() ?? 0;
      t += (m['total'] as num?)?.toInt() ?? 0;
    }
    if (t == 0) return null;
    final rule = j['rule'];
    final cut = rule is Map ? rule['none_from'] : null;
    return UsageSummary(v, t, cut is num && cut > 0 && cut <= 1 ? (cut * 100).round() : RefundRule.defaultPct);
  }

  static Future<UsageSummary?> fetch() async {
    try {
      final tok = await Account.accessToken();
      if (tok == null || tok.isEmpty) return null;
      final r = await http.get(Uri.parse('https://auth.talkverse.uk/v1/usage/summary?lang=hi'),
          headers: {'Authorization': 'Bearer $tok'}).timeout(const Duration(seconds: 10));
      return r.statusCode == 200 ? parse(jsonDecode(r.body) as Map<String, dynamic>) : null;
    } catch (_) {
      return null;
    }
  }
}
