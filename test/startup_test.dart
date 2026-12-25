import 'dart:async';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:hindi_universe/embed.dart';
import 'package:hindi_universe/screens/ui_lang_select_screen.dart';
import 'package:hindi_universe/services/script_sync.dart';

/// 켤 때 할 일(낱말 채우기·서버 원고·그림 목록)이 끝나지 않아도 첫 화면은 바로 그려지고, 끝나면 넘어간다(12-25).
void main() {
  testWidgets('시작 화면은 아무 준비 없이 그려진다', (t) async {
    await t.pumpWidget(const StartScreen());
    expect(find.text('हिन्दी'), findsOneWidget);
    expect(find.byType(CircularProgressIndicator), findsOneWidget);
    expect(t.takeException(), isNull);
  });

  testWidgets('통합 앱(embedded) — 서버가 답하지 않아도 시작 화면이 바로 나오고 3초 뒤 열린다', (t) async {
    final dir = Directory.systemTemp.createTempSync('startup');
    addTearDown(() => dir.deleteSync(recursive: true));
    t.binding.defaultBinaryMessenger.setMockMethodCallHandler(const MethodChannel('plugins.flutter.io/path_provider'), (_) async => dir.path);
    SharedPreferences.setMockInitialValues({});
    ScriptSync.instance = ScriptSync.forTest(dir: Directory('${dir.path}/script'), fetch: (_) => Completer<String?>().future, baseline: const {'rev': 1, 'files': <String, String>{}});
    final sw = Stopwatch()..start();
    await t.runAsync(embedInit);
    expect(embedded, isTrue);
    expect(sw.elapsed, lessThan(ScriptSync.startupWait), reason: 'embedInit 이 서버를 기다리면 안 된다');
    await t.pumpWidget(embedApp(onSwitchLanguage: () {}));
    expect(find.byType(StartScreen), findsOneWidget);
    expect(find.byType(UiLangSelectScreen), findsNothing);

    await t.runAsync(() => Future<void>.delayed(ScriptSync.startupWait + const Duration(seconds: 2)));
    await t.pump();
    await t.pump(const Duration(seconds: 1));
    expect(find.byType(StartScreen), findsNothing);
    expect(find.byType(UiLangSelectScreen), findsOneWidget);
    await t.pumpWidget(const SizedBox());
  });

  test('서버 원고는 3초까지만 기다린다', () => expect(ScriptSync.startupWait, const Duration(seconds: 3)));
}
