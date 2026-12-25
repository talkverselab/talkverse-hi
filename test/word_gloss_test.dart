import 'dart:convert';
import 'dart:io';

import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:hindi_universe/core/embed_env.dart';
import 'package:hindi_universe/core/ui_lang.dart';

/// 낱말 뜻은 어느 화면 언어에서나 낱말 뜻 번역(word_tr)으로 나온다 — 화면 문구 번역이 앞서거나 두 번 옮겨지지 않게(12-26).
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final dir = Directory.systemTemp.createTempSync('word_gloss');
  setUpAll(() => TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
      .setMockMethodCallHandler(const MethodChannel('plugins.flutter.io/path_provider'), (_) async => dir.path));
  tearDownAll(() => dir.deleteSync(recursive: true));

  test('단어표 낱말 뜻 = 낱말 뜻 번역, 모든 화면 언어', () async {
    final words = {
      for (final l in const LineSplitter().convert(File('assets/data/freq/hi_words.csv').readAsStringSync()).skip(1)) l.split(',')[3],
    };
    expect(words.length, greaterThan(1600));
    for (final (code, _, _) in UiLang.langs) {
      if (code == 'ko') continue;
      final tr = (json.decode(File('data/i18n/word_tr/$code.json').readAsStringSync()) as Map).cast<String, String>();
      File('${dir.path}/${storePrefix}i18n_content_$code.json').writeAsStringSync(json.encode({'s': {}, 'c': tr, 't': []}));
      SharedPreferences.setMockInitialValues({'${storePrefix}ui_lang': code});
      await UiLang.init();
      for (final ko in words) {
        final shown = UiLang.trWord(ko);
        expect(shown, tr[ko], reason: '$code $ko');
        expect(UiLang.show(shown), shown, reason: '$code $ko 두 번 옮김');
      }
    }
  });

  test('낱말 화면은 모두 낱말 뜻 번역을 쓴다', () {
    for (final f in ['word_freq', 'word_flashcard', 'word_quiz', 'topic_vocab', 'verb']) {
      final s = File('lib/screens/${f}_screen.dart').readAsStringSync();
      expect(s.contains('UiLang.trWord('), isTrue, reason: f);
      expect(RegExp(r'Text\(\s*(w|word|verb)\.(ko|meaningKo)').hasMatch(s), isFalse, reason: f);
    }
  });

  test('메모·제목을 옮기지 않은 채 다른 글자에 이어 붙이지 않는다', () {
    // '✎ ${t.note}' 는 번역 열쇠와 글자가 달라 한국어로 남는다 — '✎ ${tr(t.note)}' 로
    final bad = RegExp(r"(Text|trf)\('[^'\n]*\$\{?[\w.]*\.(ko|title|note|scenario|subtitle)\b!?\}");
    for (final f in Directory('lib').listSync(recursive: true).whereType<File>().where((f) => f.path.endsWith('.dart'))) {
      expect(bad.allMatches(f.readAsStringSync()).map((m) => m[0]), isEmpty, reason: f.path);
    }
  });
}
