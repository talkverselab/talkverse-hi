// 심사 화면 캡처(uk 12-08 공지 「앱 화면을 화면별로 찍어」) — 한국어 화면 + 영어 화면 몇 장.
// 실행: python3 tools/pane_shots.py <아이폰 UDID> <출력폴더> integration_test/review_shots_test.dart
import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hindi_universe/core/l10n.dart';
import 'package:hindi_universe/embed.dart';
import 'package:hindi_universe/screens/about_screen.dart';
import 'package:hindi_universe/screens/chunk_search_screen.dart';
import 'package:hindi_universe/screens/grammar_lesson_screen.dart';
import 'package:hindi_universe/screens/sentence_flashcard_screen.dart';
import 'package:hindi_universe/screens/curriculum_screen.dart';
import 'package:hindi_universe/screens/devanagari_chart_screen.dart';
import 'package:hindi_universe/screens/dialogue_screen.dart';
import 'package:hindi_universe/screens/l0_course_screen.dart';
import 'package:hindi_universe/screens/login_screen.dart';
import 'package:hindi_universe/screens/main_screen.dart';
import 'package:hindi_universe/screens/paywall_screen.dart';
import 'package:hindi_universe/screens/sense_course_screen.dart';
import 'package:hindi_universe/screens/topic_vocab_screen.dart';
import 'package:hindi_universe/screens/ui_lang_select_screen.dart';
import 'package:hindi_universe/screens/word_flashcard_screen.dart';
import 'package:hindi_universe/screens/word_freq_screen.dart';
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

  testWidgets('review shots', timeout: const Timeout(Duration(minutes: 25)), (t) async {
    await embedInit(standalone: true);
    await DialogueService.instance.ensureLoaded();
    // 첫 실행 컷: 내려받기 → 화면 언어 → 홈
    UiLang.chosen = false;
    await t.pumpWidget(HindiUniverseApp(syncFirst: true));
    await t.pump(const Duration(milliseconds: 600));
    await shot(t, 'first_download');
    for (var i = 0; i < 240 && find.byType(UiLangSelectScreen).evaluate().isEmpty; i++) {
      await wait(t, 1000);
    }
    await shot(t, 'first_lang');
    await UiLang.set('ko');
    await wait(t, 1500);
    if (find.byType(MainScreen).evaluate().isEmpty) {
      await t.pumpWidget(const SizedBox());
      await t.pumpWidget(embedApp());
    }
    for (var i = 0; i < 60 && find.byType(MainScreen).evaluate().isEmpty; i++) {
      await wait(t, 1000);
    }
    await wait(t, 3000);
    final ds = DialogueService.instance;
    final old = ds.byId('r0_culture_a3'), fresh = ds.byId('l2_chat_01'), locked = ds.byId('l2_chat_20');

    Future<void> round(bool full) async {
      await shot(t, 'home');
      if (full) {
        await t.drag(find.byType(Scrollable).first, const Offset(0, -700));
        await wait(t, 1000);
        await shot(t, 'home_menu');
        await t.drag(find.byType(Scrollable).first, const Offset(0, 700));
        await tab(t, 1, 'tab_study');
        await tab(t, 2, 'tab_progress');
        await tab(t, 3, 'tab_profile');
        await t.tap(find.byType(NavigationDestination).first, warnIfMissed: false);
        await wait(t, 1000);
        await push(t, 'curriculum', const CurriculumScreen());
        await push(t, 'L0_sentences', const L0CourseScreen());
      }
      await push(t, 'dialogue_list', const DialogueHomeScreen());
      if (old != null) await push(t, 'dialogue_old_with_scene', DialogueScreen(dialogue: old));
      if (fresh != null) await push(t, 'dialogue_new_1203', DialogueScreen(dialogue: fresh));
      await push(t, 'words', const TopicVocabScreen());
      await push(t, 'word_card', const WordFlashcardScreen());
      if (full) {
        await push(t, 'devanagari', const DevanagariChartScreen());
        await push(t, 'sense_course', const SenseCourseScreen());
        await push(t, 'grammar', const GrammarHubScreen());
        await push(t, 'sentence_card', const SentenceFlashcardScreen());
        await push(t, 'chunk_search', const ChunkSearchScreen());
        await push(t, 'freq_words', const WordFreqScreen());
        await push(t, 'about', const AboutScreen());
        await push(t, 'ui_lang_select', const UiLangSelectScreen());
      }
      // 이용권은 실제처럼 시트로 연다(전체 화면으로 밀면 바탕이 검게 나온다)
      PaywallScreen.show(t.element(find.byType(MainScreen, skipOffstage: false).first));
      await wait(t, 3000);
      await shot(t, 'paywall');
      await t.drag(find.byType(PaywallScreen), const Offset(0, -600), warnIfMissed: false);
      await wait(t, 1000);
      await shot(t, 'paywall_bottom');
      await home(t);
      if (full && locked != null) {
        // 잠긴 편을 눌렀을 때 = 회화 목록과 같은 판정(Entitlement.dialogueOpen) → 결제 화면
        await push(t, 'dialogue_locked', DialogueScreen(dialogue: locked));
      }
      if (full) await push(t, 'login', const LoginScreen());
    }

    await round(true);
    lang = 'en';
    await UiLang.set('en');
    await wait(t, 4000);
    await round(false);
    await UiLang.set('ko');
  });
}
