// 심사 화면 캡처(uk 12-08 공지 「앱 화면을 화면별로 찍어」) — 한국어 화면 + 영어 화면 몇 장.
// 실행: python3 tools/pane_shots.py <아이폰 UDID> <출력폴더> integration_test/review_shots_test.dart
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hindi_universe/core/l10n.dart';
import 'package:hindi_universe/embed.dart';
import 'package:hindi_universe/screens/grammar_lesson_screen.dart';
import 'package:hindi_universe/screens/curriculum_screen.dart';
import 'package:hindi_universe/screens/devanagari_chart_screen.dart';
import 'package:hindi_universe/screens/main_screen.dart';
import 'package:hindi_universe/screens/sense_course_screen.dart';
import 'package:hindi_universe/screens/ui_lang_select_screen.dart';
import 'package:hindi_universe/services/dialogue_service.dart';
import 'package:integration_test/integration_test.dart';

void main() {
  final binding = IntegrationTestWidgetsFlutterBinding.ensureInitialized();
  binding.framePolicy = LiveTestWidgetsFlutterBindingFramePolicy.fullyLive;

  Future<void> wait(WidgetTester t, int ms) async {
    final end = DateTime.now().add(Duration(milliseconds: ms));
    while (DateTime.now().isBefore(end)) {
      await t.pump(const Duration(milliseconds: 100));
      await Future<void>.delayed(const Duration(milliseconds: 100));
    }
  }

  var n = 0;
  var lang = 'ko';
  Future<void> shot(WidgetTester t, String name) async {
    await wait(t, 2500);
    n++;
    // ignore: avoid_print
    print('SHOT:${n.toString().padLeft(2, '0')}_${name}_$lang');
    await wait(t, 2500);
  }

  NavigatorState nav(WidgetTester t) => Navigator.of(t.element(find.byType(MainScreen, skipOffstage: false).first), rootNavigator: true);
  Future<void> home(WidgetTester t) async {
    nav(t).popUntil((r) => r.isFirst);
    await wait(t, 1200);
  }

  Future<void> push(WidgetTester t, String name, Widget w) async {
    try {
      nav(t).push(MaterialPageRoute<void>(builder: (_) => w));
      await wait(t, 2500);
      await shot(t, name);
    } catch (e) {
      // ignore: avoid_print
      print('SKIP $name: $e');
    }
    await home(t);
  }

  Future<bool> tapText(WidgetTester t, String s) async {
    final f = find.text(s);
    try {
      if (f.evaluate().isEmpty) {
        await t.scrollUntilVisible(f, 250, scrollable: find.byType(Scrollable).first, maxScrolls: 40);
      }
      await t.tap(f.first, warnIfMissed: false);
      await wait(t, 2500);
      return true;
    } catch (e) {
      // ignore: avoid_print
      print('SKIP tap $s: $e');
      return false;
    }
  }

  Future<void> menu(WidgetTester t, String sub, String name) async {
    if (await tapText(t, sub)) await shot(t, name);
    await home(t);
    await t.tap(find.byType(NavigationDestination).first, warnIfMissed: false);
    await wait(t, 800);
  }

  Future<void> tab(WidgetTester t, int i, String name) async {
    await t.tap(find.byType(NavigationDestination).at(i), warnIfMissed: false);
    await wait(t, 2000);
    await shot(t, name);
  }

  Future<void> scroll(WidgetTester t, String name) async {
    try {
      await t.drag(find.byType(Scrollable).last, const Offset(0, -650), warnIfMissed: false);
      await shot(t, name);
    } catch (e) {
      // ignore: avoid_print
      print('SKIP $name: $e');
    }
  }

  Future<void> open(WidgetTester t, String name, Widget w, {List<String> more = const []}) async {
    nav(t).push(MaterialPageRoute<void>(builder: (_) => w));
    await wait(t, 2500);
    await shot(t, name);
    for (final m in more) {
      await scroll(t, m);
    }
  }

  // 영어 화면 네 곳 확인(uk 12-10 EN_SCREEN_CHECK): 언어감각·커리큘럼·글자 시트·문법(어근·활용 메뉴는 이 앱에 없음)
  testWidgets('en check shots', timeout: const Timeout(Duration(minutes: 15)), (t) async {
    await embedInit(standalone: true);
    await DialogueService.instance.ensureLoaded();
    UiLang.chosen = false;
    await t.pumpWidget(HindiUniverseApp(syncFirst: true));
    for (var i = 0; i < 240 && find.byType(UiLangSelectScreen).evaluate().isEmpty; i++) {
      await wait(t, 1000);
    }
    await UiLang.set('en');
    lang = 'en';
    await wait(t, 1500);
    if (find.byType(MainScreen).evaluate().isEmpty) {
      await t.pumpWidget(const SizedBox());
      await t.pumpWidget(embedApp());
    }
    for (var i = 0; i < 60 && find.byType(MainScreen).evaluate().isEmpty; i++) {
      await wait(t, 1000);
    }
    await wait(t, 3000);
    await open(t, 'sense_list', const SenseCourseScreen(), more: ['sense_list_2']);
    await home(t);
    await open(t, 'sense_lesson', const SenseLessonScreen(index: 0), more: ['sense_lesson_2', 'sense_lesson_3']);
    await home(t);
    await open(t, 'sense_lesson_b', const SenseLessonScreen(index: 1), more: ['sense_lesson_b_2']);
    await home(t);
    await open(t, 'curriculum', const CurriculumScreen());
    await home(t);
    await open(t, 'devanagari', const DevanagariChartScreen());
    try {
      await t.tap(find.text('अ').first, warnIfMissed: false);
      await wait(t, 2000);
      await shot(t, 'devanagari_sheet');
      await scroll(t, 'devanagari_sheet_2');
    } catch (e) {
      // ignore: avoid_print
      print('SKIP sheet: $e');
    }
    await home(t);
    final ls = await GrammarLesson.loadAll();
    await open(t, 'grammar_hub', const GrammarHubScreen());
    await home(t);
    if (ls.isNotEmpty) await open(t, 'grammar_lesson', GrammarLessonScreen(lesson: ls.first), more: ['grammar_lesson_2']);
    await home(t);
    await UiLang.set('ko');
  });
}
