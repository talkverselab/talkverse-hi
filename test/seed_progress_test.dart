import 'package:drift/drift.dart' hide isNull;
import 'package:drift/native.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hindi_universe/core/prefs.dart';
import 'package:hindi_universe/data/db/app_database.dart';
import 'package:hindi_universe/data/db/seed_loader.dart';
import 'package:shared_preferences/shared_preferences.dart';

/// 업데이트로 자료를 다시 채워도 학습 기록은 같은 문장에 남아야 한다(12-26).
void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  late AppDatabase db;
  setUp(() async {
    SharedPreferences.setMockInitialValues({});
    db = AppDatabase.forTesting(NativeDatabase.memory());
    await SeedLoader(db).seedIfNeeded();
  });
  tearDown(() => db.close());

  Future<void> reseed() async {
    await (await Prefs.getInstance()).setInt('db_version', -1);
    await SeedLoader(db).seedIfNeeded();
  }

  Future<void> learn(int id) => db.into(db.userProgress).insert(UserProgressCompanion.insert(
        turnId: Value(id),
        learned: const Value(true),
        favorite: const Value(true),
        lastReviewed: Value(DateTime(2026, 11, 1)),
        reviewCount: const Value(5),
      ));

  test('다시 채우면 문장은 새 내용이 되고 기록과 턴 id 는 그대로다', () async {
    final turns = await db.select(db.turns).get();
    final t = turns[3];
    await learn(t.id);
    // 옛 버전의 문장이 들어 있던 상황
    await (db.update(db.turns)..where((r) => r.id.equals(t.id))).write(const TurnsCompanion(es: Value('옛 문장')));
    await reseed();

    final after = await db.select(db.turns).get();
    expect(after, turns, reason: '내용·id·개수가 번들과 같다');
    final p = await db.select(db.userProgress).getSingle();
    expect(p.turnId, t.id);
    expect(p.learned, isTrue);
    expect(p.favorite, isTrue);
    expect(p.reviewCount, 5);
    expect(p.lastReviewed, DateTime(2026, 11, 1));
  });

  test('없어진 턴의 기록만 버리고 새로 생긴 턴은 넣는다', () async {
    final turns = await db.select(db.turns).get();
    await learn(turns[0].id);
    await learn(turns[1].id);
    // 번들에 없는 턴(옛 편)과 그 기록, 그리고 폰에 아직 없는 턴
    final oldId = await db.into(db.turns).insert(TurnsCompanion.insert(level: 'L1', episodeId: const Value('ep_old'), num: 1, speaker: 'A', es: 'x'));
    await learn(oldId);
    await (db.delete(db.turns)..where((r) => r.id.equals(turns.last.id))).go();
    await reseed();

    final after = await db.select(db.turns).get();
    expect(after.length, turns.length);
    expect(after.where((r) => r.episodeId == 'ep_old'), isEmpty);
    expect(after.where((r) => r.episodeId == turns.last.episodeId && r.num == turns.last.num), hasLength(1));
    expect({for (final p in await db.select(db.userProgress).get()) p.turnId}, {turns[0].id, turns[1].id});
  });

  test('채우다 실패하면 전부 되돌아가고 기록도 남는다', () async {
    final turns = await db.select(db.turns).get();
    final words = await db.wordsCount();
    await learn(turns[0].id);
    await db.customStatement("CREATE TRIGGER boom BEFORE UPDATE ON turns BEGIN SELECT RAISE(ABORT, 'boom'); END");
    await expectLater(reseed(), throwsA(anything));
    expect(await db.wordsCount(), words);
    expect(await db.select(db.turns).get(), turns);
    expect(await db.select(db.userProgress).get(), hasLength(1));
    expect((await Prefs.getInstance()).getInt('db_version'), -1, reason: '다음에 켤 때 다시 한다');
  });
}

extension on AppDatabase {
  Future<int> wordsCount() => words.count().getSingle();
}
