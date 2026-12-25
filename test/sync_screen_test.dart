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

  Future<void> settle(WidgetTester t) async {
    for (var i = 0; i < 20; i++) {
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
    expect(find.text('그림 40장 · 약 2MB'), findsOneWidget);
    expect(find.text('지금 받기'), findsOneWidget);
    expect(find.text('나중에'), findsOneWidget);
  });

  testWidgets('「나중에」 → 받지 않고 앱을 열고, 같은 버전은 다시 묻지 않는다', (t) async {
    await open(t);
    await t.tap(find.text('나중에'));
    await settle(t);
    expect(find.text('HOME'), findsOneWidget);
    expect(fetched, isEmpty);
    ContentSync.instance = make();
    expect(await t.runAsync(() => ContentSync.instance.init()), isFalse);
    expect(ContentSync.instance.remaining.$1, 40);
  });

  testWidgets('「지금 받기」 → 다 받고 홈으로', (t) async {
    await open(t);
    await t.tap(find.text('지금 받기'));
    await settle(t);
    expect(fetched.length, 40);
    expect(find.text('HOME'), findsOneWidget);
  });

  testWidgets('받는 중에 그만 받기 → 멈추고, 멈추는 중에 다시 눌러도 설정에서 끝까지 이어 받는다', (t) async {
    gate = Completer<void>();
    await open(t);
    await t.tap(find.text('지금 받기'));
    await settle(t);
    expect(fetched.length, 6);
    await t.tap(find.text('그만 받고 앱 열기'));
    await settle(t);
    expect(find.text('HOME'), findsOneWidget);
    final again = ContentSync.instance.download(); // 아직 6장이 받는 중
    ContentSync.instance.later().ignore(); // 다시 멈춤
    gate!.complete();
    gate = null;
    var ended = false;
    again.whenComplete(() => ended = true).ignore();
    await settle(t);
    expect(ended, isTrue);
    expect(fetched.length, 6, reason: '멈춘 뒤에는 새로 받지 않는다');

    t.view.physicalSize = const Size(1000, 6000);
    addTearDown(t.view.reset);
    await t.pumpWidget(MaterialApp(key: UniqueKey(), home: const ProfileScreen()));
    await settle(t);
    await t.tap(find.text('그림 내려받기'));
    await settle(t);
    expect(fetched.toSet().length, 40);
    expect(fetched.length, 40);
    expect(find.text('그림을 모두 받았어요'), findsOneWidget);
  });
}
