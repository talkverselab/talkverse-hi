import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:integration_test/integration_test.dart';
import 'package:hindi_universe/core/l10n.dart';
import 'package:hindi_universe/embed.dart';
import 'package:hindi_universe/screens/dialogue_screen.dart';
import 'package:hindi_universe/services/dialogue_service.dart';

// 토크버스 필수 회화 확인 컷(12-14): 회화 목록 맨 위 줄 + series 를 뺀 판
void main() {
  IntegrationTestWidgetsFlutterBinding.ensureInitialized();
  Future<void> wait(WidgetTester t, int ms) async {
    for (var i = 0; i < ms ~/ 100; i++) {
      await t.pump(const Duration(milliseconds: 100));
    }
  }

  testWidgets('essential row', timeout: const Timeout(Duration(minutes: 10)), (t) async {
    await embedInit(standalone: true);
    await UiLang.set('ko');
    final svc = DialogueService.instance;
    await svc.ensureLoaded();
    await t.pumpWidget(MaterialApp(home: const DialogueHomeScreen()));
    await wait(t, 4000);
    print('SHOT:01_essential_ko');
    await wait(t, 2500);
    // 서버 원고에서 series 를 뺀 것과 같은 상태: 같은 편을 series 없이 다시 끼운다
    final plain = [for (final d in svc.all) Dialogue(id: d.id, region: d.region, island: d.island, title: d.title, emoji: d.emoji, scene: d.scene, speakers: d.speakers, genders: d.genders, expressions: d.expressions, turns: d.turns, art: d.art, free: d.free)];
    svc.setForTest(plain);
    await t.pumpWidget(const SizedBox());
    await t.pumpWidget(MaterialApp(home: const DialogueHomeScreen()));
    await wait(t, 3000);
    print('SHOT:02_no_series_ko');
    await wait(t, 2500);
    expect(svc.essentials, isEmpty);
  });
}
