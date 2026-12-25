import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:hindi_universe/data/entitlement.dart';
import 'package:hindi_universe/data/purchase.dart';
import 'package:hindi_universe/data/usage_pages.dart';
import 'package:hindi_universe/screens/sense_course_screen.dart';
import 'package:hindi_universe/services/curriculum_service.dart';
import 'package:hindi_universe/services/dialogue_service.dart';

/// tool/usage_catalog.json(tools/usage_catalog.py)이 앱이 보내는 화면 ID·잠금 기준과 같은가.
void main() {
  Map<String, dynamic> read(String p) => jsonDecode(File(p).readAsStringSync()) as Map<String, dynamic>;
  final cat = {for (final p in (read('tool/usage_catalog.json')['pages'] as List).cast<Map>()) '${p['page']}': '${p['tier']}'};
  final svc = CurriculumService.instance;
  setUp(() {
    Purchase.owned.value = const {};
    final j = read('assets/curriculum_hi.json');
    svc.setStages(CurriculumService.parseStages(j), rev: 4);
  });
  tearDown(() => svc.setStages(null));

  test('회화 126편(필수 회화 10편 포함) — ID·tier 가 잠금과 같다', () {
    final files = Directory('assets/data/dialogues').listSync(recursive: true).whereType<File>().where((f) => RegExp(r'/R[0-4]/[^/]+/[^/]+\.json$').hasMatch(f.path));
    var n = 0;
    for (final f in files) {
      final d = Dialogue.fromJson(read(f.path));
      expect(cat[UsagePages.dialogue(d.id)], Entitlement.dialogueOpen(d) ? 'free' : 'pro', reason: d.id);
      n++;
    }
    expect(n, 126);
  });

  test('언어감각 회차 — S5 까지 free', () {
    final d = SenseCourse.visible(read('assets/data/grammar/sense_course.json'));
    for (final (i, e) in SenseCourse.flat(d).indexed) {
      expect(cat[UsagePages.sense('${e.$2['id']}')], Entitlement.senseLevelOpen(SenseCourse.levelNo(d, i)) ? 'free' : 'pro', reason: '${e.$2['id']}');
    }
    expect(cat['sense/L5-1'], 'free');
    expect(cat['sense/L6-1'], 'pro');
  });

  test('고정 화면·문법·옛 이야기', () {
    for (final p in [UsagePages.words, UsagePages.vocab, UsagePages.wordCards, UsagePages.wordQuiz, UsagePages.sentenceCards, UsagePages.speaking, UsagePages.devanagari, UsagePages.chunks, UsagePages.grammar(1), UsagePages.story('L1', 'ep1')]) {
      expect(cat[p], 'free', reason: p);
    }
  });

  test('열람률 — 유료만 세고 환불 기준은 서버 rule.none_from, 없으면 30', () {
    final s = UsageSummary.parse({
      'tiers': [{'tier': 'free', 'total': 50, 'viewed': 50}, {'tier': 'pro', 'total': 40, 'viewed': 10}],
      'rule': {'none_from': 0.25},
    })!;
    expect((s.viewed, s.total, s.pct, s.cutPct), (10, 40, 25, 25));
    expect(UsageSummary.parse({'tiers': [{'tier': 'pro', 'total': 4, 'viewed': 1}]})!.cutPct, 30);
    expect(UsageSummary.parse({'tiers': []}), isNull);
  });
}
