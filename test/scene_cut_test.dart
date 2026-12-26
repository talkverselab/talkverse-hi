import 'package:flutter_test/flutter_test.dart';
import 'package:hindi_universe/services/art_service.dart';
import 'package:hindi_universe/services/content_sync.dart';
import 'package:hindi_universe/services/learner_prefs.dart';

/// 회화 그림은 대사보다 앞서가지 않는다 — 편 전체 줄을 컷 수로 고르게 나눈다(12-26).
void main() {
  List<int> cuts(int total, int c) => [for (var t = 1; t <= total; t++) ArtService.cutNo(t, total, c)];

  test('줄 → 컷: 고르게 나눈다', () {
    expect(cuts(8, 4), [1, 1, 2, 2, 3, 3, 4, 4]);
    expect(cuts(10, 4), [1, 1, 1, 2, 2, 3, 3, 3, 4, 4]);
    expect(cuts(12, 4), [1, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 4]);
    expect(cuts(14, 4), [1, 1, 1, 1, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4]);
    expect(cuts(10, 5), [for (var t = 1; t <= 10; t++) (t + 1) ~/ 2]); // 컷이 줄의 반이면 옛 방식과 같다
  });

  test('빠진 컷은 가까운 컷, 여자판은 여자판 컷 수로', () async {
    ContentSync.instance.sceneIndex = {
      'x': {1: 'a1', 2: 'a2', 4: 'a4'},
      'x_f': {1: 'f1', 2: 'f2'},
    };
    addTearDown(() {
      ContentSync.instance.sceneIndex = {};
      LearnerPrefs.gender.value = 'male';
    });
    Future<String> at(int n) async => (await ArtService.instance.sceneCut('x', n, total: 12))!.split('/').last;
    LearnerPrefs.gender.value = 'male';
    expect([for (final n in [1, 4, 7, 12]) await at(n)], ['a1', 'a2', 'a2', 'a4']);
    LearnerPrefs.gender.value = 'female';
    expect([for (final n in [1, 6, 7, 12]) await at(n)], ['f1', 'f1', 'f2', 'f2']);
  });
}
