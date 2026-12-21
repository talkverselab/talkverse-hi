import 'package:flutter_test/flutter_test.dart';
import 'package:hindi_universe/services/dialogue_service.dart';

Dialogue _d(String id, String island, {String? series}) => Dialogue.fromJson({
      'id': id,
      'region': 'R1',
      'island': island,
      'title': id,
      'speakers': {'A': '{name}', 'B': 'प्रिया'},
      if (series != null) 'series': series,
      'turns': [
        {'num': 1, 'speaker': 'A', 'tl': 'नमस्ते', 'ko': '안녕'},
      ],
    });

void main() {
  final svc = DialogueService.instance;

  test('서버 원고의 series 가 있는 편만 필수 줄에, 주제 줄에서는 빠짐', () {
    svc.setForTest([_d('tv_02', 'friends', series: '토크버스 필수 회화'), _d('r1_friends_a1', 'friends'), _d('tv_01', 'life', series: '토크버스 필수 회화')]);
    expect(svc.essentials.map((d) => d.id), ['tv_01', 'tv_02']);
    expect(svc.listPlain(region: 'R1', island: 'friends').map((d) => d.id), ['r1_friends_a1']);
    expect(svc.islandsOf('R1'), ['friends']); // life 에는 필수 편뿐 → 주제 줄 없음
  });

  test('series 를 빼면 필수 줄에서 내려가 주제 줄로', () {
    svc.setForTest([_d('tv_01', 'life'), _d('r1_friends_a1', 'friends')]);
    expect(svc.essentials, isEmpty);
    expect(svc.listPlain(region: 'R1', island: 'life').map((d) => d.id), ['tv_01']);
  });

}
