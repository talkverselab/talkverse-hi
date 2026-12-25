import 'dart:async';
import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:hindi_universe/screens/profile_screen.dart';
import 'package:hindi_universe/screens/sync_screen.dart';
import 'package:hindi_universe/services/content_sync.dart';

/// 그림은 묻기 전에 받지 않는다 — 「지금 받기」를 눌러야 받고, 「나중에」는 멈추고, 설정에서 이어 받는다(12-25).
void main() {
  final dir = Directory.systemTemp.createTempSync('sync'); // dataDir() 가 첫 경로를 기억하므로 하나만 쓴다
  tearDownAll(() => dir.deleteSync(recursive: true));
  late List<String> fetched;
  Completer<void>? gate;

  ContentSync make() => ContentSync.forTest(
        get: (url) async => url.contains('/scene/')
            ? json.encode({'items': <Object>[]})
            : json.encode({'items': [for (var i = 0; i < 40; i++) {'key_512': 'w/$i.webp?v=a'}]}),
        fetchFile: (key) async {
          fetched.add(key);
          await gate?.future;
          return true;
        },
      );

  setUp(() {
    for (final e in dir.listSync()) {
      e.deleteSync(recursive: true);
    }
    fetched = [];
    gate = null;
    SharedPreferences.setMockInitialValues({});
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger.setMockMethodCallHandler(const MethodChannel('plugins.flutter.io/path_provider'), (_) async => dir.path);
    ContentSync.instance = make();
  });

  /// [until] 을 주면 그렇게 될 때까지 더 기다린다(최대 약 10초) — 다른 빌드가 도는 느린 기계에서도 같은 결과가 나오게.
  Future<void> settle(WidgetTester t, [bool Function()? until]) async {
    for (var i = 0; i < 20 || (until != null && i < 320 && !until()); i++) {
      await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 30)));
      await t.pump(const Duration(milliseconds: 200));
    }
  }

  Future<void> open(WidgetTester t) async {
    expect(await t.runAsync(() => ContentSync.instance.init()), isTrue);
    await t.pumpWidget(const MaterialApp(home: SyncScreen(next: Scaffold(body: Text('HOME')))));
    await settle(t);
  }

  testWidgets('누르기 전에는 한 장도 받지 않고 개수·크기를 보인다', (t) async {
    await open(t);
    expect(fetched, isEmpty);
    expect(find.text('그림 40장 · 약 1MB'), findsOneWidget);
    expect(find.text('지금 받기'), findsOneWidget);
    expect(find.text('나중에'), findsOneWidget);
  });

  testWidgets('「나중에」 → 받지 않고 앱을 열고, 같은 버전은 다시 묻지 않는다', (t) async {
    await open(t);
    await t.tap(find.text('나중에'));
    await settle(t, () => find.text('HOME').evaluate().isNotEmpty);
    expect(find.text('HOME'), findsOneWidget);
    expect(fetched, isEmpty);
    ContentSync.instance = make();
    expect(await t.runAsync(() => ContentSync.instance.init()), isFalse);
    expect(ContentSync.instance.remaining.$1, 40);
  });

  testWidgets('「지금 받기」 → 다 받고 홈으로', (t) async {
    await open(t);
    await t.tap(find.text('지금 받기'));
    await settle(t, () => find.text('HOME').evaluate().isNotEmpty);
    expect(fetched.length, 40);
    expect(find.text('HOME'), findsOneWidget);
  });

  testWidgets('받는 중에 그만 받기 → 멈추고, 멈추는 중에 다시 눌러도 설정에서 끝까지 이어 받는다', (t) async {
    gate = Completer<void>();
    await open(t);
    await t.tap(find.text('지금 받기'));
    await settle(t, () => fetched.length == 6);
    expect(fetched.length, 6);
    await t.tap(find.text('그만 받고 앱 열기'));
    await settle(t, () => find.text('HOME').evaluate().isNotEmpty);
    expect(find.text('HOME'), findsOneWidget);
    final again = ContentSync.instance.download(); // 아직 6장이 받는 중
    ContentSync.instance.later().ignore(); // 다시 멈춤
    gate!.complete();
    gate = null;
    var ended = false;
    again.whenComplete(() => ended = true).ignore();
    await settle(t, () => ended);
    expect(ended, isTrue);
    expect(fetched.length, 6, reason: '멈춘 뒤에는 새로 받지 않는다');

    t.view.physicalSize = const Size(1000, 6000);
    addTearDown(t.view.reset);
    await t.pumpWidget(MaterialApp(key: UniqueKey(), home: const ProfileScreen()));
    await settle(t, () => find.text('그림 내려받기').evaluate().isNotEmpty);
    await t.tap(find.text('그림 내려받기'));
    await settle(t, () => find.text('그림을 모두 받았어요').evaluate().isNotEmpty);
    expect(fetched.toSet().length, 40);
    expect(fetched.length, 40);
    expect(find.text('그림을 모두 받았어요'), findsOneWidget);
  });

  testWidgets('받기·멈춤을 빨리 번갈아 눌러도 마지막에 누른 대로 된다', (t) async {
    final first = gate = Completer<void>();
    expect(await t.runAsync(() => ContentSync.instance.init()), isTrue);
    final sync = ContentSync.instance;
    final running = <bool>[];
    sync.progress.addListener(() => running.add(sync.progress.value.running));

    // 끝이 멈춤 → 받고 있던 6장 말고는 받지 않는다
    for (var i = 0; i < 4; i++) {
      sync.download().ignore();
      await t.pump();
      sync.cancel();
      expect(sync.progress.value.running, isFalse, reason: '멈추면 바로 멈춘 것으로 보인다');
    }
    first.complete();
    gate = null;
    await settle(t, () => !sync.progress.value.running && sync.remaining.$1 == 34);
    expect(fetched.length, 6);
    expect(sync.progress.value.running, isFalse);
    expect(sync.remaining.$1, 34);

    // 끝이 받기 → 끝까지 받고, 앞 받기가 늦게 끝나도 받는 중 표시가 꺼지지 않는다
    final hold = gate = Completer<void>();
    sync.download().ignore();
    await settle(t);
    sync.cancel();
    var ended = false;
    sync.download().whenComplete(() => ended = true).ignore();
    running.clear();
    expect(sync.progress.value.running, isTrue);
    hold.complete();
    gate = null;
    await settle(t, () => ended);
    expect(ended, isTrue);
    expect(running.where((r) => !r).length, 1, reason: '「멈춤」 표시는 다 받은 마지막 한 번만');
    expect(fetched.length, 40);
    expect(sync.progress.value.phase, 'done');
  });

  testWidgets('못 받은 뒤 「다시 받기」 → 받는 동안에는 「받지 못했어요」가 뜨지 않고, 다 받으면 홈으로', (t) async {
    var fail = true;
    Completer<void>? hold;
    ContentSync.instance = ContentSync.forTest(
        get: (u) async => u.contains('/scene/') ? json.encode({'items': <Object>[]}) : json.encode({'items': [for (var i = 0; i < 8; i++) {'key_512': 'w/$i.webp?v=a'}]}),
        fetchFile: (key) async {
          await hold?.future;
          return !(fail && key == 'w/3.webp');
        });
    await open(t);
    await t.tap(find.text('지금 받기'));
    await settle(t, () => find.text('그림 1장을 받지 못했어요.').evaluate().isNotEmpty);
    expect(find.text('그림 1장을 받지 못했어요.'), findsOneWidget);
    fail = false;
    hold = Completer<void>();
    await t.tap(find.text('다시 받기'));
    await settle(t);
    expect(find.textContaining('받지 못했어요'), findsNothing);
    hold.complete();
    await settle(t, () => find.text('HOME').evaluate().isNotEmpty);
    expect(find.text('HOME'), findsOneWidget);
  });
}
