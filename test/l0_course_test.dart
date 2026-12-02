import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:hindi_universe/data/usage_pages.dart';
import 'package:hindi_universe/screens/l0_course_screen.dart';

/// L0 「자주 쓰는 문장」 — 자료 꼴, 하루 분량, 성별판, 달성률·칭찬(베트남어앱 과정과 같은 규칙).
void main() {
  final raw = File('assets/data/sentences/hi_l0_sentences.json').readAsStringSync();

  test('자료: 200문장, 번호 겹침 없음, 독음·뜻이 있고 L0 낱말 38개가 모두 나온다', () {
    final all = L0Data.parse(raw);
    expect(all.length, 200);
    expect(all.map((x) => x.id).toSet().length, 200);
    for (final x in all) {
      expect(x.tl.trim(), isNotEmpty, reason: x.id);
      expect(x.rd.trim(), isNotEmpty, reason: x.id);
      expect(x.ko.trim(), isNotEmpty, reason: x.id);
    }
    final meta = (jsonDecode(raw) as Map)['_meta'] as Map;
    expect(meta['l0_covered'], meta['l0_words']);
    expect(meta['l0_words'], 38);
  });

  test('하루 20문장 × 10일, 2일차부터 앞날 문장이 누적 복습', () {
    final all = L0Data.parse(raw);
    expect(L0Data.dayCount(all), 10);
    expect(L0Data.newOf(all, 1).length, 20);
    expect(L0Data.reviewOf(all, 1), isEmpty);
    expect(L0Data.reviewOf(all, 2).length, 20);
    expect(L0Data.reviewOf(all, 10).length, 180);
    expect(L0Data.newOf(all, 10).last.id, all.last.id);
  });

  test('말하는 사람이 여자면 여성판 — 번호는 같다', () {
    final m = L0Data.parse(raw), f = L0Data.parse(raw, female: true);
    expect(f.map((x) => x.id), m.map((x) => x.id));
    final diff = [for (var i = 0; i < m.length; i++) if (m[i].tl != f[i].tl) i];
    expect(diff.length, 30);
    final i = m.indexWhere((x) => x.tl == 'मैं थक गया हूँ।');
    expect(f[i].tl, 'मैं थक गई हूँ।');
    expect(f[i].rd, isNot(m[i].rd));
  });

  test('달성률과 칭찬 — 새 고지를 넘을 때만, 꾸짖는 말 없음', () {
    final all = L0Data.parse(raw).take(20).toList();
    expect(L0Data.rate({all[0].id, all[1].id}, all), 10);
    expect(L0Data.rate({}, all), 0);
    expect(L0Cheer.rate(0, 9), isNull);
    expect(L0Cheer.rate(0, 12), isNotNull);
    expect(L0Cheer.rate(10, 15), isNull);
    expect(L0Cheer.rate(10, 85), contains('80'));
    for (final g in [null, 0, 1, 3, 7, 30]) {
      expect(L0Cheer.gap(g, 2), isNotEmpty);
    }
  });

  test('열람 기록 ID — 날짜마다 l0/day<N>, 목록에 무료로 있다', () {
    final cat = {for (final p in ((jsonDecode(File('tool/usage_catalog.json').readAsStringSync()) as Map)['pages'] as List).cast<Map>()) '${p['page']}': '${p['tier']}'};
    for (var d = 1; d <= 10; d++) {
      expect(cat[UsagePages.l0Day(d)], 'free', reason: 'day $d');
    }
  });

  testWidgets('누적 복습 화면 — 뒤집고, 아는 문장 체크하고, 달성률과 칭찬까지(폰 폭 360)', (t) async {
    SharedPreferences.setMockInitialValues({});
    t.view.physicalSize = const Size(360, 740);
    t.view.devicePixelRatio = 1;
    addTearDown(t.view.reset);
    final items = L0Data.parse(raw).take(2).toList();
    await t.pumpWidget(MaterialApp(home: L0ReviewScreen(day: 2, items: items)));
    expect(find.text('힌디어로 말해 보고, 눌러서 확인해요'), findsOneWidget);
    await t.tap(find.byKey(const ValueKey('l0-know')));
    await t.pump();
    await t.tap(find.byKey(const ValueKey('l0-next')));
    await t.pumpAndSettle();
    await t.tap(find.byKey(const ValueKey('l0-next')));
    await t.pumpAndSettle();
    expect(find.text('2문장 중 1문장을 알아요'), findsOneWidget);
    expect(find.text('달성률 50%'), findsOneWidget);
    expect(find.textContaining('첫 복습'), findsOneWidget);
    expect(t.takeException(), isNull);
    expect(await L0Progress.reviewed(), {'2'});
    expect((await L0Progress.known()).length, 1);
  });
}
