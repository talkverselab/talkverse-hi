import 'dart:io';
import 'dart:ui' show Locale;

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:hindi_universe/core/embed_env.dart';
import 'package:hindi_universe/core/l10n.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final dir = Directory.systemTemp.createTempSync('ui_lang_first');
  setUpAll(() => TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
      .setMockMethodCallHandler(const MethodChannel('plugins.flutter.io/path_provider'), (_) async => dir.path));
  tearDownAll(() => dir.deleteSync(recursive: true));

  test('첫 실행 — 고른 값이 없으면 기기 언어로 짐작하고 고르기 화면은 그대로 나온다', () async {
    SharedPreferences.setMockInitialValues({});
    await UiLang.init();
    expect(UiLang.guess(), 'en'); // 시험 기기 = en_US
    expect(UiLang.code, 'en');
    expect(UiLang.notifier.value, 'en');
    expect(UiLang.chosen, isFalse);
    expect(trf('그림 {0}장 · 약 {1}MB', [120, 45]), isNot(matches(RegExp('[가-힣]'))));
    for (final s in [
      '힌디어유니버스',
      '그림 준비 중',
      '처음 한 번만 그림을 내려받습니다. 다음부터는 바로 열립니다.',
      '나중에 — 앱 먼저 열기(뒤에서 계속 받음)',
      '언어를 골라 주세요',
    ]) {
      expect(UiLang.tr(s), isNot(matches(RegExp('[가-힣]'))), reason: s);
    }
  });

  test('번역 묶음을 다시 읽는 동안에도 한국어가 비치지 않는다', () async {
    SharedPreferences.setMockInitialValues({'${storePrefix}ui_lang': 'en'});
    await UiLang.init();
    final before = UiLang.tr('그림 준비 중');
    expect(before, isNot(matches(RegExp('[가-힣]'))));
    final f = UiLang.reload();
    expect(UiLang.tr('그림 준비 중'), before);
    await Future<void>.delayed(Duration.zero);
    expect(UiLang.tr('그림 준비 중'), before);
    await f;
    expect(UiLang.tr('그림 준비 중'), before);
  });

  test('고른 값이 있으면 기기 언어와 상관없이 그것을 쓴다', () async {
    SharedPreferences.setMockInitialValues({'${storePrefix}ui_lang': 'ko'});
    await UiLang.init();
    expect(UiLang.code, 'ko');
    expect(UiLang.chosen, isTrue);
  });

  test('기기 언어 짐작 — 한국어는 한국어, 없는 말은 영어', () {
    expect(UiLang.guess(const Locale('ko', 'KR')), 'ko');
    expect(UiLang.guess(const Locale('ja', 'JP')), 'ja');
    expect(UiLang.guess(const Locale('zh', 'CN')), 'zh-Hant');
    expect(UiLang.guess(const Locale('hi', 'IN')), 'en');
    expect(UiLang.guess(const Locale('zh', 'TW')), 'zh-Hant');
    expect(UiLang.guess(const Locale('tl', 'PH')), 'fil');
    expect(UiLang.guess(const Locale('sv', 'SE')), 'en');
  });
}
