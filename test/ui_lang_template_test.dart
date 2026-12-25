import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:hindi_universe/core/embed_env.dart';
import 'package:hindi_universe/core/ui_lang.dart';

/// 이름이 든 문장은 영어가 아니라 고른 화면 언어로 나온다(12-26).
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final dir = Directory.systemTemp.createTempSync('ui_lang_tpl');
  setUpAll(() => TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
      .setMockMethodCallHandler(const MethodChannel('plugins.flutter.io/path_provider'), (_) async => dir.path));
  tearDownAll(() => dir.deleteSync(recursive: true));

  void content(String code, Map<String, Object> j) =>
      File('${dir.path}/${storePrefix}i18n_content_$code.json').writeAsStringSync(json.encode({'s': {}, 'c': {}, 't': [], ...j}));

  test('앱 안 묶음 — 모든 화면 언어에서 이름 틀 47개가 그 언어로', () async {
    for (final (code, _, _) in UiLang.langs) {
      if (code == 'ko') continue;
      final t = (json.decode(File('assets/data/i18n/$code.json').readAsStringSync()) as Map)['t'] as List;
      expect(t.length, greaterThanOrEqualTo(47), reason: code);
      content('en', {'t': [for (final e in t) [e[0], 'ENGLISH']]});
      content(code, {'t': t});
      SharedPreferences.setMockInitialValues({'${storePrefix}ui_lang': code});
      await UiLang.init();
      for (final e in t) {
        final ko = (e[0] as String).replaceAll('{0}', 'Alex');
        expect(UiLang.tr(ko), (e[1] as String).replaceAll('{0}', 'Alex'), reason: '$code $ko');
      }
    }
  });

  test('화면 문구 묶음에 없는 틀도 고른 언어가 영어보다 먼저', () async {
    content('en', {'t': [['{0}의 새 방', "{0}'s new room"], ['{0}만 영어', 'only {0}']]});
    content('de', {'t': [['{0}의 새 방', 'Neues Zimmer von {0}']]});
    SharedPreferences.setMockInitialValues({'${storePrefix}ui_lang': 'de'});
    await UiLang.init();
    expect(UiLang.tr('Alex의 새 방'), 'Neues Zimmer von Alex');
    expect(UiLang.tr('Alex만 영어'), 'only Alex'); // 아직 번역이 없으면 영어라도
  });
}
