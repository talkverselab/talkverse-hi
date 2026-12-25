import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:hindi_universe/services/dialogue_service.dart';

/// 새 회화 파일(R0~R4) 읽기 — 학습자 여성판(tl_f·speakers_f)과 장면 설명의 「A」 → 이름.
void main() {
  final j = json.decode(File('assets/data/dialogues/R4/love/r4_love_b1.json').readAsStringSync()) as Map<String, dynamic>;

  test('기본판(학습자 남성)', () {
    final d = Dialogue.fromJson(j);
    expect(d.region, 'R4');
    expect(d.speakers['B'], 'अनन्या');
    expect(d.genders['B'], 'female');
    expect(d.turns.first.tl, (j['turns'] as List).first['tl']);
  });

  test('여성판 — tl_f 와 상대(speakers_f)·성별', () {
    final d = Dialogue.fromJson(j, female: true);
    expect(d.speakers['B'], 'अर्जुन');
    expect(d.genders['B'], 'male');
    final ts = (j['turns'] as List).cast<Map<String, dynamic>>();
    final i = ts.indexWhere((t) => t['tl_f'] != null);
    expect(i, isNonNegative);
    expect(d.turns[i].tl, ts[i]['tl_f']);
    final k = ts.indexWhere((t) => t['tl_f'] == null);
    expect(d.turns[k].tl, ts[k]['tl']); // tl_f 없는 턴은 기본판 그대로
  });

  test('조연 이름표 — 역할이 아니라 이름, 화면에서 읽을 수 있는 글자', () {
    expect(Dialogue.fromJson(j).speakerNames['C'], {'ko': '카비타', 'hi': 'कविता'});
    const fixed = {'{name}', 'प्रिया', 'अनन्या', 'रोहन', 'अर्जुन', 'बिल्ली'};
    for (final f in Directory('assets/data/dialogues').listSync(recursive: true).whereType<File>().where((f) => RegExp(r'/R[0-4]/.*\.json$').hasMatch(f.path))) {
      final d = Dialogue.fromJson(json.decode(f.readAsStringSync()) as Map<String, dynamic>);
      for (final e in d.speakers.entries.where((e) => !fixed.contains(e.value))) {
        expect(e.value, matches(RegExp(r'^[A-Z][a-z]+$')), reason: '${d.id} ${e.key}');
        expect(d.speakerNames[e.key]?.keys, containsAll(['ko', 'hi']), reason: d.id);
      }
    }
  });

  test('편 순서 키', () {
    expect(Dialogue.fromJson(j).orderKey, '201');
  });
}
