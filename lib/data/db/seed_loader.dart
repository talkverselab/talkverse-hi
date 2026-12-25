import 'dart:convert';
import '../../core/embed_env.dart';

import 'package:csv/csv.dart';
import 'package:drift/drift.dart';
import 'package:flutter/services.dart' show rootBundle;
import '../../core/prefs.dart';

import 'app_database.dart';

class SeedLoader {
  final AppDatabase db;
  SeedLoader(this.db);

  /// 번들 `assets/data/version.json` 의 `db`(업데이트 번호)와 저장된 번호가 다르면 DB 를 전부 다시 채운다(일본어앱 2026-11-04).
  /// 옛 키 `db_seeded_v2` 는 더 쓰지 않는다 — 데이터를 바꿀 때 version.json 의 번호만 올린다.
  static const _kDbVersion = 'db_version';
  Future<void> seedIfNeeded() async {
    final prefs = await Prefs.getInstance();
    final bundled = await bundledVersion();
    if (prefs.getInt(_kDbVersion) == bundled) return;
    // 한 트랜잭션 — 채우는 중에 앱이 꺼지면 전부 되돌아가고 다음에 켤 때 다시 한다(학습 기록이 반만 남지 않게, 12-26).
    await db.transaction(() async {
      await _seedWords();
      await _seedVerbs();
      await _seedTurns();
    });
    await prefs.setInt(_kDbVersion, bundled);
  }

  static Future<int> bundledVersion() async {
    try {
      final j = json.decode(await rootBundle.loadString(assetPath('assets/data/version.json'))) as Map<String, dynamic>;
      return (j['db'] as num).toInt();
    } catch (_) {
      return 0;
    }
  }

  static String? _s(dynamic v) {
    final t = '$v'.trim();
    return t.isEmpty ? null : t;
  }

  Future<void> _seedWords() async {
    final String raw;
    try {
      raw = await rootBundle.loadString(assetPath('assets/data/freq/hi_words.csv'));
    } catch (_) {
      return;
    }
    final rows = const CsvToListConverter(eol: '\n', shouldParseNumbers: false).convert(raw);
    final batch = <Insertable<WordRow>>[];
    // 단어장 1,500(2026-11-03, 영화·드라마 자막 빈도 — HANDOFF.md). header: rank,word,reading,ko,en,pos,level,picturable
    // 칸 대응: region = 절벽 구간(R1~R5), cefr = 한글 독음(작게 표시되는 칸)
    for (var i = 1; i < rows.length; i++) {
      final row = rows[i];
      if (row.length < 8) continue;
      batch.add(WordsCompanion.insert(
        rank: Value(int.tryParse('${row[0]}') ?? 0),
        word: '${row[1]}',
        pos: Value(_s(row[5])),
        meaningKo: Value(_s(row[3])),
        region: Value(_s(row[6])),
        cefr: Value(_s(row[2])),
      ));
    }
    // 낱말 기록(외움·틀린 낱말)은 순위가 아니라 낱말 글자로 저장돼 있어 표를 비우고 다시 넣어도 된다.
    await db.delete(db.words).go();
    await db.batch((b) => b.insertAllOnConflictUpdate(db.words, batch));
  }

  Future<void> _seedVerbs() async {
    final Map<String, dynamic> data;
    try {
      final raw = await rootBundle.loadString(assetPath('assets/data/grammar/verbs_core.json'));
      data = json.decode(raw) as Map<String, dynamic>;
    } catch (_) {
      return;
    }
    final verbs = (data['verbs'] as List?) ?? [];
    final batch = <Insertable<VerbRow>>[];
    for (final v in verbs.whereType<Map>()) {
      batch.add(VerbsCompanion.insert(
        infinitive: v['inf'] as String,
        group: v['group'] as String,
        meaningKo: Value(v['ko'] as String?),
        rank: Value(v['rank'] as int?),
        presentJson: Value(v['present'] != null ? json.encode(v['present']) : null),
        preteriteJson: Value(v['preterite'] != null ? json.encode(v['preterite']) : null),
      ));
    }
    await db.batch((b) => b.insertAllOnConflictUpdate(db.verbs, batch));
  }

  static String _turnKey(String level, String? episodeId, int num) => '$level/$episodeId/$num';

  /// L1~L3 전체 턴 시딩. 'episodes' 또는 'dialogues' 키 사용.
  /// 이미 있는 턴(단계·편·턴 번호가 같은 것)은 **id 를 그대로 두고 내용만 고친다** — 학습 기록(user_progress)과
  /// 말하기 단계(Prefs `speak_best_<턴 id>`)가 턴 id 에 묶여 있어, 지우고 다시 넣으면 기록이 떨어진다(12-26).
  /// 없어진 턴만 그 기록과 함께 지운다. 파일을 읽지 못한 단계는 건드리지 않는다.
  Future<void> _seedTurns() async {
    final batch = <TurnsCompanion>[];
    final loaded = <String>{};
    for (final level in ['L1', 'L2', 'L3']) {
      final Map<String, dynamic> data;
      try {
        final raw = await rootBundle.loadString(assetPath('assets/data/dialogues/$level.json'));
        data = json.decode(raw) as Map<String, dynamic>;
      } catch (_) {
        continue;
      }
      loaded.add(level);
      final variety = (data['variety'] as String?) ?? 'es_ES';
      final units = (data['episodes'] as List?) ?? (data['dialogues'] as List?) ?? [];
      for (final ep in units) {
        final epMap = ep as Map<String, dynamic>;
        final epId = epMap['id'] as String?;
        final turns = (epMap['turns'] as List?) ?? [];
        for (final t in turns) {
          final m = t as Map<String, dynamic>;
          batch.add(TurnsCompanion.insert(
            level: level,
            variety: Value(variety),
            episodeId: Value(epId),
            num: m['num'] as int,
            speaker: m['speaker'] as String,
            es: m['es'] as String,
            rd: Value(m['rd'] as String?),
            ko: Value(m['ko'] as String?),
            note: Value(m['note'] as String?),
            tagsJson: Value(m['tags'] != null ? json.encode(m['tags']) : null),
          ));
        }
      }
    }
    if (batch.isEmpty) return;
    final old = <String, int>{};
    final gone = <int>{};
    for (final t in await db.select(db.turns).get()) {
      if (!loaded.contains(t.level)) continue;
      old[_turnKey(t.level, t.episodeId, t.num)] = t.id;
      gone.add(t.id);
    }
    final fresh = <TurnsCompanion>[];
    final changed = <int, TurnsCompanion>{};
    for (final c in batch) {
      final id = old.remove(_turnKey(c.level.value, c.episodeId.value, c.num.value));
      if (id == null) {
        fresh.add(c);
      } else {
        gone.remove(id);
        changed[id] = c;
      }
    }
    await (db.delete(db.userProgress)..where((p) => p.turnId.isIn(gone))).go();
    await (db.delete(db.turns)..where((t) => t.id.isIn(gone))).go();
    await db.batch((b) {
      changed.forEach((id, c) => b.update(db.turns, c, where: (t) => t.id.equals(id)));
      b.insertAll(db.turns, fresh);
    });
  }

  Future<int> turnCount() => db.turns.count().getSingle();
  Future<int> verbCount() => db.verbs.count().getSingle();
  Future<int> wordCount() => db.words.count().getSingle();
}
