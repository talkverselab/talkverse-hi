import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:hindi_universe/data/usage_pages.dart';
import 'package:hindi_universe/core/prefs.dart';
import 'package:hindi_universe/screens/l0_course_screen.dart';
import 'package:hindi_universe/screens/l0_map.dart';

/// L0 「자주 쓰는 문장」 — 자료 꼴, 상황 묶음·동네 지도, 옛 기록 옮기기, 성별판, 달성률·칭찬(베트남어앱 과정과 같은 규칙).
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

  final bundlesRaw = File('assets/data/sentences/hi_l0_bundles.json').readAsStringSync();
  final placesRaw = File('assets/data/map_places.json').readAsStringSync();

  test('상황 묶음 17개 — 200문장을 한 번씩, 묶음마다 12문장 안팎, 장소는 지도에 있는 id', () {
    final all = L0Data.parse(raw), table = L0Data.parseBundles(bundlesRaw);
    final ids = [for (final b in table) ...b.ids];
    expect(ids.length, 200);
    expect(ids.toSet(), all.map((x) => x.id).toSet());
    final places = {for (final p in L0Place.parse(placesRaw)) p.id};
    expect(places.length, 10);
    for (final b in table) {
      expect(b.ids.length, inInclusiveRange(8, 16), reason: b.id);
      expect(places, contains(b.place), reason: b.id);
      expect(b.title, isNotEmpty);
    }
    expect({for (final b in table) b.place}, places); // 모든 장소에 묶음이 있다
    final arranged = L0Data.arrange(all, table);
    expect(L0Data.dayCount(arranged), 17);
    expect(L0Data.newOf(arranged, 1).map((x) => x.id), table.first.ids);
    expect(L0Data.reviewOf(arranged, 1), isEmpty);
    expect(L0Data.reviewOf(arranged, 2).length, table.first.ids.length);
    expect(L0Data.reviewOf(arranged, 17).length + L0Data.newOf(arranged, 17).length, 200);
  });

  test('장소 자리 = 한국어앱과 같은 배치(ix·iy), 0~1 안', () {
    for (final p in L0Place.parse(placesRaw)) {
      expect(p.x, inInclusiveRange(0, 1));
      expect(p.y, inInclusiveRange(0, 1));
    }
  });

  test('옛 일차 기록 → 묶음 기록', () async {
    SharedPreferences.setMockInitialValues({});
    final p = await Prefs.getInstance();
    await p.setStringList('l0_days_v1', ['1', '2', '3']);
    await p.setStringList('l0_reviewed_v1', ['2', '3']);
    await p.setStringList('l0_known_v1', ['s001']);
    final all = L0Data.parse(raw), table = L0Data.parseBundles(bundlesRaw);
    L0Data.arrange(all, table);
    await L0Progress.migrate(all, L0Data.bundles);
    final seen = await L0Progress.days(), rev = await L0Progress.reviewed();
    expect(seen, contains('greet')); // s001~s010·s018·s019 = 옛 1일차
    expect(seen, isNot(contains('howareyou'))); // s089·s090 은 옛 5일차
    expect(rev, isNot(contains('greet'))); // 첫 묶음은 누적 복습이 없다
    expect(rev, contains('questions')); // 앞 묶음(greet) 문장이 모두 옛 복습 범위(1~2일차) 안
    expect(await L0Progress.known(), {'s001'});
    // 한 번만 옮긴다
    await p.setStringList('l0_days_v1', ['5']);
    await L0Progress.migrate(all, L0Data.bundles);
    expect(await L0Progress.days(), seen);
  });

  test('말하는 사람이 여자면 여성판 — 번호는 같다', () {
    final m = L0Data.parse(raw), f = L0Data.parse(raw, female: true);
    expect(f.map((x) => x.id), m.map((x) => x.id));
    final diff = [for (var i = 0; i < m.length; i++) if (m[i].tl != f[i].tl) i];
    expect(diff.length, 31);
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

  test('열람 기록 ID — 묶음마다 l0/day<N>, 목록에 무료로 있다', () {
    final cat = {for (final p in ((jsonDecode(File('tool/usage_catalog.json').readAsStringSync()) as Map)['pages'] as List).cast<Map>()) '${p['page']}': '${p['tier']}'};
    for (var d = 1; d <= 17; d++) {
      expect(cat[UsagePages.l0Day(d)], 'free', reason: 'day $d');
    }
  });

  testWidgets('누적 복습 화면 — 뒤집고, 아는 문장 체크하고, 달성률과 칭찬까지(폰 폭 360)', (t) async {
    SharedPreferences.setMockInitialValues({});
    t.view.physicalSize = const Size(360, 740);
    t.view.devicePixelRatio = 1;
    addTearDown(t.view.reset);
    final items = L0Data.parse(raw).take(2).toList();
    await t.pumpWidget(MaterialApp(home: L0ReviewScreen(bundle: 'questions', items: items)));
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
    expect(await L0Progress.reviewed(), {'questions'});
    expect((await L0Progress.known()).length, 1);
  });

  // 긴 이름(이탈리아어 「버스 정류장」 정도)으로도 겹치지 않는지 — 이름은 tr() 에 없으면 그대로 나온다.
  for (final (width, long) in [(360.0, false), (360.0, true), (800.0, true), (1200.0, true)]) {
    testWidgets('동네 지도 — 핀 44pt 이상, 핀·이름표가 서로 겹치지 않고, 누르면 그 장소(폭 $width, 긴 이름 $long)', (t) async {
      t.view.physicalSize = Size(width, 900);
      t.view.devicePixelRatio = 1;
      addTearDown(t.view.reset);
      final places = [
        for (final p in L0Place.parse(placesRaw)) L0Place(p.id, long ? "Fermata dell'autobus" : p.name, p.emoji, p.x, p.y),
      ];
      String? tapped;
      await t.pumpWidget(MaterialApp(
        home: Scaffold(
          body: ListView(padding: const EdgeInsets.all(16), children: [
            L0PlaceMap(places: places, done: {for (final p in places) p.id: 0}, total: {for (final p in places) p.id: 2}, onTap: (p) => tapped = p.id),
          ]),
        ),
      ));
      await t.pump();
      expect(t.takeException(), isNull);
      final drawn = <String, List<Rect>>{};
      for (final p in places) {
        final pin = find.byKey(ValueKey('l0-pin-${p.id}'));
        expect(pin, findsOneWidget);
        final circle = t.getRect(find.ancestor(of: find.descendant(of: pin, matching: find.text(p.emoji)), matching: find.byType(Container)).first);
        expect(circle.width, greaterThanOrEqualTo(44), reason: p.id);
        expect(circle.height, greaterThanOrEqualTo(44), reason: p.id);
        final label = t.getRect(find.descendant(of: pin, matching: find.byType(FittedBox)));
        drawn[p.id] = [circle, label];
      }
      final ids = drawn.keys.toList();
      for (var i = 0; i < ids.length; i++) {
        for (var j = i + 1; j < ids.length; j++) {
          for (final a in drawn[ids[i]]!) {
            for (final b in drawn[ids[j]]!) {
              expect(a.overlaps(b), isFalse, reason: '${ids[i]} $a · ${ids[j]} $b');
            }
          }
        }
      }
      await t.tap(find.byKey(const ValueKey('l0-pin-store')), warnIfMissed: false);
      expect(tapped, 'store');
    });
  }

  testWidgets('과정 화면 — 지도가 붙고, 핀을 누르면 그 장소의 묶음(폰 폭 360)', (t) async {
    SharedPreferences.setMockInitialValues({});
    t.view.physicalSize = const Size(360, 1600);
    t.view.devicePixelRatio = 1;
    addTearDown(t.view.reset);
    L0Place.clear();
    await t.pumpWidget(const MaterialApp(home: L0CourseScreen()));
    for (var i = 0; i < 20 && find.byKey(const ValueKey('l0-pin-park')).evaluate().isEmpty; i++) {
      await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 50)));
      await t.pump();
    }
    expect(find.byKey(const ValueKey('l0-map')), findsOneWidget);
    expect(find.text('0/3'), findsOneWidget); // 공원 = 첫 인사·안부 묻기·마음 전하기
    await t.tap(find.byKey(const ValueKey('l0-pin-park')), warnIfMissed: false);
    await t.pumpAndSettle();
    expect(find.byKey(const ValueKey('l0-map-day-1')), findsOneWidget);
    expect(find.byKey(const ValueKey('l0-map-day-3')), findsOneWidget);
    expect(find.byKey(const ValueKey('l0-map-day-17')), findsOneWidget);
    expect(t.takeException(), isNull);
  });
}
