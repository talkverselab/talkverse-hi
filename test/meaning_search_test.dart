import 'dart:convert';
import 'dart:io';

import 'package:drift/native.dart';
import 'package:flutter/services.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:hindi_universe/core/embed_env.dart';
import 'package:hindi_universe/core/ui_lang.dart';
import 'package:hindi_universe/data/db/app_database.dart';
import 'package:hindi_universe/data/db/seed_loader.dart';
import 'package:hindi_universe/embed.dart';
import 'package:hindi_universe/services/chunk_index_service.dart';
import 'package:hindi_universe/widgets/lemma_chips.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  final dir = Directory.systemTemp.createTempSync('meaning_search');
  setUpAll(() => TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger
      .setMockMethodCallHandler(const MethodChannel('plugins.flutter.io/path_provider'), (_) async => dir.path));
  tearDownAll(() => dir.deleteSync(recursive: true));

  test('청크 검색 — 화면 언어로 보이는 뜻으로도, 한국어·힌디어로도 찾는다', () async {
    const ko = '안녕! 나는 민준이야. 너는?';
    File('${dir.path}/${storePrefix}i18n_content_de.json')
        .writeAsStringSync(json.encode({'s': {ko: 'Hallo! Ich bin Minjun. Und du?'}, 'c': {}, 't': []}));
    SharedPreferences.setMockInitialValues({'${storePrefix}ui_lang': 'de'});
    await UiLang.init();
    appDb = AppDatabase.forTesting(NativeDatabase.memory());
    await SeedLoader(appDb).seedIfNeeded();
    final svc = ChunkIndexService.instance;
    await svc.ensureLoaded();
    expect(svc.search('ich BIN minjun').single.sentences.map((s) => s.ko), contains(ko));
    expect(svc.search('민준').single.sentences.map((s) => s.ko), contains(ko));
    expect(svc.search('नमस्ते'), isNotEmpty);
    expect(svc.search('zzzz'), isEmpty);
    await appDb.close();
  });

  test('칩의 짧은 뜻 — 괄호 설명 안에서 잘리지 않는다', () {
    expect(shortGloss('of (plural/oblique) · having done'), 'of');
    expect(shortGloss('米 · ご飯'), '米');
    expect(shortGloss('(아주 친밀)'), isNotEmpty);
  });
}
