import 'package:drift/native.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hindi_universe/data/db/app_database.dart';
import 'package:hindi_universe/data/db/seed_loader.dart';
import 'package:hindi_universe/services/devanagari.dart';
import 'package:hindi_universe/widgets/lemma_chips.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// 단어장은 바른 철자로 적고, 회화 낱말은 점(누크타)이 있든 없든 단어장 낱말로 이어진다(12-26).
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();
  late AppDatabase db;
  setUpAll(() async {
    SharedPreferences.setMockInitialValues({});
    db = AppDatabase.forTesting(NativeDatabase.memory());
    await SeedLoader(db).seedIfNeeded();
  });
  tearDownAll(() => db.close());

  Future<String?> find(String w) async => (await wordsByKeys(db, {wordKey(w)}))[wordKey(w)]?.word;

  test('회화 표기·옛 표기·미리 합친 글자 모두 같은 낱말을 찾는다', () async {
    for (final w in ['लड़की', 'लडकी', 'लड\u093Cकी', 'ल\u095Cकी']) {
      expect(Devanagari.normalize((await find(w))!), 'लडकी', reason: w);
      expect((await find(w))!.contains('\u093C'), isTrue);
    }
    expect(await find('हाँ'), 'हाँ');
    expect(await find('माँ'), 'माँ');
    expect(await find('ज़रूरत'), await find('जरुरत'));
    expect(await find('शुरु'), 'शुरू');
    expect(await find('चाहिये'), 'चाहिए');
    expect(await find('है'), 'है');
    expect(await find('पूछ'), 'पूछना');
    expect(await find('हँस'), 'हँसना'); // 웃다의 어간
    expect(await find('हंस'), 'हंस'); // 백조
    expect(await find('बिलकुल'), 'बिल्कुल');
    expect(await find('सुन्दर'), 'सुंदर');
    expect(await find('वक्त'), 'वक़्त');
  });

  test('겹친 낱말이 없고 거친 말이 없다', () async {
    final words = [for (final w in await db.select(db.words).get()) w.word];
    expect(words.length, 1874);
    final keys = words.map(wordKey).toList();
    expect(keys.toSet().length, keys.length);
    for (final w in ['भाड', 'कमबख्त', 'लानत', 'हम्म', 'सेक्स', 'यौन', 'आत्महत्या']) {
      expect(keys, isNot(contains(w)));
    }
  });
}
