import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:hindi_universe/data/entitlement.dart';
import 'package:hindi_universe/data/purchase.dart';
import 'package:hindi_universe/services/curriculum_service.dart';
import 'package:hindi_universe/services/dialogue_service.dart';

/// 이용권 잠금 경계(PAYWALL_SPEC §2·§5): 1단계 열림 · 2단계 잠김 · 이용권 있으면 열림.
Dialogue _d(String id, String region) => Dialogue.fromJson({
      'id': id,
      'region': region,
      'island': 'life',
      'turns': [
        {'num': 1, 'speaker': 'A', 'tl': 'नमस्ते', 'ko': '안녕'}
      ],
    });

void main() {
  final svc = CurriculumService.instance;
  setUp(() {
    Purchase.owned.value = const {};
    DialogueService.instance.setForTest([_d('a', 'R1'), _d('b', 'R2')]);
    final j = json.decode(File('assets/curriculum_hi.json').readAsStringSync()) as Map<String, dynamic>;
    // 앱 안 JSON 의 free 값 그대로, 편만 시험용으로
    final st = CurriculumService.parseStages({
      ...j,
      'stages': [
        {...(j['stages'] as List)[0] as Map, 'dialogueIds': ['a']},
        {...(j['stages'] as List)[1] as Map, 'dialogueIds': ['b']},
      ],
    })!;
    svc.setStages(st, rev: (j['rev'] as num).toInt());
  });
  tearDown(() {
    svc.setStages(null);
    Purchase.owned.value = const {};
  });

  test('앱 안 커리큘럼 JSON rev 2 — 1단계만 free, 무료 한도 freeSteps 2·freeSenseLevels 5', () {
    final j = json.decode(File('assets/curriculum_hi.json').readAsStringSync()) as Map<String, dynamic>;
    expect(j['rev'], greaterThanOrEqualTo(2));
    expect([for (final s in j['stages'] as List) (s as Map)['free']], [true, false, false, false]);
    expect(j['freeSteps'], 2);
    expect(j['freeSenseLevels'], 5);
  });

  test('편 파일의 free 표시가 단계보다 먼저 — 무료 단계라도 표시가 false 면 잠기고, 잠긴 단계라도 true 면 열림', () {
    Dialogue f(String id, bool free) => Dialogue.fromJson({'id': id, 'region': 'R1', 'free': free, 'turns': const []});
    DialogueService.instance.setForTest([f('a', false), f('b', true)]);
    expect(Entitlement.dialogueOpen(DialogueService.instance.byId('a')!), isFalse);
    expect(Entitlement.dialogueOpen(DialogueService.instance.byId('b')!), isTrue);
    Purchase.owned.value = {'lang_hi_life': 0};
    expect(Entitlement.dialogueOpen(DialogueService.instance.byId('a')!), isTrue);
  });

  test('앱 회화 자료의 무료 편 수 — L0(R0) 전부 · L1(R1) 절반 · L2 이상 다섯 편까지', () {
    final n = <String, List<int>>{};
    for (final f in Directory('assets/data/dialogues').listSync(recursive: true).whereType<File>().where((f) => RegExp(r'/R[0-4]/').hasMatch(f.path) && f.path.endsWith('.json'))) {
      final j = json.decode(f.readAsStringSync()) as Map;
      if (j['series'] != null) { // 토크버스 필수 회화는 늘 무료 — 단계별 절반 규칙 밖
        expect(j['free'], isTrue, reason: f.path);
        continue;
      }
      final c = n.putIfAbsent('${j['region']}', () => [0, 0]);
      c[1]++;
      if (j['free'] == true) c[0]++;
      expect(j['free'], isA<bool>(), reason: f.path);
    }
    expect(n['R0']![0], n['R0']![1]);
    expect(n['R1']![0], (n['R1']![1] / 2).ceil());
    for (final r in ['R2', 'R3', 'R4']) {
      expect(n[r]![0], n[r]![1] < 5 ? n[r]![1] : 5, reason: r);
    }
  });

  test('이용권 없음: 1단계·그 편 열림, 2단계·그 편 잠김, 문법 3스텝·언어감각 S6 잠김', () {
    expect(Entitlement.premium, isFalse);
    expect(Entitlement.stageOpen('1'), isTrue);
    expect(Entitlement.stageOpen('2'), isFalse);
    expect(Entitlement.dialogueOpen(DialogueService.instance.byId('a')!), isTrue);
    expect(Entitlement.dialogueOpen(DialogueService.instance.byId('b')!), isFalse);
    expect(Entitlement.grammarStepOpen(2), isTrue);
    expect(Entitlement.grammarStepOpen(3), isFalse);
    expect(Entitlement.senseLevelOpen(5), isTrue);
    expect(Entitlement.senseLevelOpen(6), isFalse);
  });

  test('이용권 있음(lang_hi_* 또는 all_*): 모두 열림, 기한 지난 구독은 닫힘', () {
    Purchase.owned.value = {'lang_hi_life': 0};
    expect(Entitlement.stageOpen('2'), isTrue);
    expect(Entitlement.dialogueOpen(DialogueService.instance.byId('b')!), isTrue);
    expect(Entitlement.grammarStepOpen(9), isTrue);
    Purchase.owned.value = {'all_1y': DateTime.now().add(const Duration(days: 30)).millisecondsSinceEpoch};
    expect(Entitlement.senseLevelOpen(6), isTrue);
    Purchase.owned.value = {'lang_hi_1m': DateTime.now().subtract(const Duration(days: 1)).millisecondsSinceEpoch};
    expect(Entitlement.stageOpen('2'), isFalse);
    Purchase.owned.value = {'lang_ja_life': 0}; // 다른 언어 이용권은 안 됨
    expect(Entitlement.stageOpen('2'), isFalse);
  });

  test('단계 JSON 이 없으면 옛 레벨 기준: R0·R1 무료', () {
    svc.setStages(null);
    expect(Entitlement.dialogueOpen(DialogueService.instance.byId('a')!), isTrue);
    expect(Entitlement.dialogueOpen(DialogueService.instance.byId('b')!), isFalse);
  });
}
