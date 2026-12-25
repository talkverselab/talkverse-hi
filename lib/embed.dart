import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:package_info_plus/package_info_plus.dart';

import 'core/display_feature_inset.dart';
import 'core/embed_env.dart';
import 'core/l10n.dart';
import 'core/theme.dart';
import 'data/account.dart';
import 'data/db/app_database.dart';
import 'data/db/seed_loader.dart';
import 'data/purchase.dart';
import 'screens/main_screen.dart';
import 'screens/sync_screen.dart';
import 'screens/ui_lang_select_screen.dart';
import 'services/achievement_service.dart';
import 'services/audio_service.dart';
import 'services/speech_service.dart';
import 'services/tts_service.dart';
import 'services/content_sync.dart';
import 'services/dialogue_service.dart';
import 'services/ko_reading.dart';
import 'services/learner_prefs.dart';
import 'services/script_sync.dart';
import 'usage_log.dart';

export 'core/embed_env.dart' show embedded;

/// 통합 앱(Talkverse) 연결점 — 2026-11-09 uk 설계(일본어·이탈리아어앱 embed.dart 와 같은 구조, EMBED_GUIDE).
/// 단독 앱 `main()` 도 이 두 함수를 쓴다: `await embedInit(standalone: true)` → `runApp(embedApp())`.
/// 통합 앱: `await embedInit()` → 이 언어 화면을 열 때 `embedApp(onSwitchLanguage: …)`.

late final AppDatabase appDb;
bool _inited = false;

/// 켤 때 오래 걸리는 일(낱말 채우기·서버 원고·그림 목록)의 결과 — null 이면 하는 중(시작 화면), 끝나면 내려받기 화면을 띄울지.
final ValueNotifier<bool?> _startup = ValueNotifier(null);

/// 「다른 언어 배우기」 — 통합 앱이 넘긴 콜백(없으면 메뉴를 안 보인다).
VoidCallback? switchLanguage;

/// 초기화 전부(화면 방향·runApp 제외). 여러 번 불러도 한 번만 한다.
/// 오래 걸리는 일은 기다리지 않는다 — 돌아오면 바로 [embedApp] 을 그리고, 나머지는 시작 화면 뒤에서([_startupWork]).
Future<void> embedInit({bool standalone = false}) async {
  if (_inited) return;
  _inited = true;
  embedded = !standalone;
  WidgetsFlutterBinding.ensureInitialized();
  appDb = AppDatabase();
  await KoReadingPrefs.load();
  await UiLang.init(); // 화면 언어(설명 언어) — 번역 묶음은 서버 원고로도 받는다(원고를 받은 뒤 _startupWork 에서 한 번 더 읽는다)
  await LearnerPrefs.load(); // 학습자 이름·성별 — 회화의 {name}·학습자 목소리
  await AchievementService.instance.load(); // 편 완주·그림 카드 기록(성과 데스크)
  // 화면 열람 기록(환불 규정의 열람률, uk 11-28) — 실패해도 앱 동작에 영향 없음. 뒤로 갈 때 모아 둔 기록을 보낸다.
  int? build;
  try {
    final info = await PackageInfo.fromPlatform().timeout(const Duration(seconds: 2));
    build = int.tryParse(info.buildNumber);
    appVersionLabel = '${info.version} (${info.buildNumber})'; // 프로필 「앱 버전」(옛 고정 글자 「0.1.0 · alpha」 — 외부 리뷰 12-13)
  } catch (_) {}
  UsageLog.init(lang: 'hi', token: Account.accessToken, appBuild: build);
  WidgetsBinding.instance.addObserver(_UsageFlush());
  Account.load(); // 저장된 로그인 표시 + 뒤에서 토큰 갱신(기다리지 않음)
  // 통합 앱이면 결제 스트림은 공용 결제가 넘겨준다(Purchase.onPurchaseUpdates).
  Purchase.ownStream = standalone;
  // 상품 ID 만 — 가격은 스토어 값(PAYWALL_SPEC §3, 코드에 원화를 두지 않음). 가격표 = ~/talkverse/PRICING.md.
  Purchase.configure('hi', const [
    Plan('lang_hi_1m', 1),
    Plan('lang_hi_3m', 3),
    Plan('lang_hi_1y', 12),
    Plan('lang_hi_life', 0),
    Plan('all_1y', 12, bundle: true),
    Plan('all_life', 0, bundle: true),
  ]);
  _startupWork().then((syncFirst) => _startup.value = syncFirst); // 기다리지 않는다 — 첫 화면을 먼저 그린다(12-25)
}

/// 시간이 걸리는 시작 일 셋을 나란히 한다. 하나가 실패해도 앱은 열린다. 돌려주는 값 = 그림 내려받기 화면을 띄울지.
Future<bool> _startupWork() async {
  Future<void> seed() async {
    try {
      await SeedLoader(appDb).seedIfNeeded();
    } catch (e) {
      debugPrint('SeedLoader: $e');
    }
  }

  // 회화 원고 — 켤 때마다 무조건, 그림·음성 내려받기와 따로(일본어앱 빌드 114).
  // startupWait 까지만 기다리고, 못 끝내면 앱을 연 뒤 받는 대로 번역 묶음을 다시 읽는다.
  Future<void> script() async {
    final f = ScriptSync.instance.refresh();
    try {
      if (await f.timeout(ScriptSync.startupWait)) await UiLang.reload();
    } catch (_) {
      f.then((changed) async {
        if (!changed) return;
        await UiLang.reload();
        DialogueService.instance.revision.value++; // 열려 있는 회화 목록을 새 번역으로 다시 그린다
      }).ignore();
    }
  }

  // 그림(장면 컷·단어 그림) 기기 내려받기: 버전이 다르면 로딩 화면에서 받고 시작(일본어앱 2026-11-04).
  // 목록을 받아 둔 적이 있으면 짧게만 기다린다 — 넘으면 바로 앱을 열고 다음에 켤 때 다시 본다.
  Future<bool> art() async {
    try {
      final v = WidgetsBinding.instance.platformDispatcher.views.first;
      final wide = v.physicalSize.shortestSide / v.devicePixelRatio >= 600;
      final wait = Duration(seconds: await ContentSync.instance.hasSavedList ? 3 : 8);
      return await ContentSync.instance.init(large: wide).timeout(wait, onTimeout: () => false);
    } catch (e) {
      debugPrint('ContentSync: $e');
      return false;
    }
  }

  final (_, _, syncFirst) = await (seed(), script(), art()).wait;
  return syncFirst;
}

class _UsageFlush with WidgetsBindingObserver {
  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (state == AppLifecycleState.paused) {
      UsageLog.flush();
      // 뒤로 가면 재생 중인 소리·읽어 주기·마이크를 멈춘다(외부 리뷰 12-13)
      AudioService.instance.stop().catchError((_) {});
      TtsService.instance.stop().catchError((_) {});
      SpeechService.instance.cancel().catchError((_) {});
    }
  }
}

/// runApp 에 넘기는 위젯(통합 앱은 이 언어 화면으로). [onSwitchLanguage] 가 있으면 프로필 · 설정 맨 위에 「다른 언어 배우기」.
/// [onOrientation] = 단독 앱이 화면 방향을 다시 계산할 때(통합 앱은 넘기지 않는다).
/// 실제 앱 버전 표시(예 0.1.0 (56)). 못 읽으면 빈 글자.
String appVersionLabel = '';

Widget embedApp({VoidCallback? onSwitchLanguage, void Function(double shortest)? onOrientation}) {
  switchLanguage = onSwitchLanguage;
  return HindiUniverseApp(startup: _startup, onOrientation: onOrientation);
}

class HindiUniverseApp extends StatelessWidget {
  /// 시작 일의 결과(null = 하는 중 → 시작 화면, true = 그림 내려받기부터).
  final ValueListenable<bool?> startup;
  final void Function(double shortest)? onOrientation;
  const HindiUniverseApp({super.key, required this.startup, this.onOrientation});

  @override
  Widget build(BuildContext context) {
    // 표시 언어가 바뀌면 key 가 바뀌어 앱 전체가 새로 그려진다 (홈으로 돌아감).
    return ValueListenableBuilder<String>(
      valueListenable: UiLang.notifier,
      builder: (context, lang, _) => MaterialApp(
        key: ValueKey('app-$lang'),
        title: tr('힌디어유니버스'),
        debugShowCheckedModeBanner: false,
        theme: AppTheme.light(),
        darkTheme: AppTheme.dark(),
        themeMode: ThemeMode.light,
        // 아이폰 Dynamic Type·갤럭시 글자 크기 설정이 커도 타일이 깨지지 않게 1.2배까지만
        builder: (context, child) {
          final mq = MediaQuery.of(context);
          if (onOrientation != null) WidgetsBinding.instance.addPostFrameCallback((_) => onOrientation!(mq.size.shortestSide));
          return MediaQuery(
            data: mq.copyWith(textScaler: mq.textScaler.clamp(maxScaleFactor: 1.2)),
            child: DisplayFeatureInset(child: child ?? const SizedBox.shrink()), // 두 화면 기기 좌우 시스템 여백·경첩 비키기(외부 리뷰 12-13, vi 와 같은 틀)
          );
        },
        // 첫 실행 순서(uk 12-08 통일): 내용 내려받기 → 화면 언어 고르기 → 홈. 두 번째부터는 바로 홈.
        home: ValueListenableBuilder<bool?>(
          valueListenable: startup,
          builder: (_, syncFirst, _) => switch (syncFirst) {
            null => const StartScreen(),
            true when !_syncDone => const SyncScreen(next: _AfterSync()),
            _ => const _AfterSync(),
          },
        ),
      ),
    );
  }
}

/// 켤 때 바로 보이는 시작 화면 — 화면 언어를 아직 모르므로 글자는 배우는 말의 이름만. 앱 틀(MaterialApp) 없이도 그려진다.
class StartScreen extends StatelessWidget {
  const StartScreen({super.key});
  @override
  Widget build(BuildContext context) => const Directionality(
        textDirection: TextDirection.ltr,
        child: ColoredBox(
          color: AppColors.washi,
          child: Center(
            child: Column(mainAxisSize: MainAxisSize.min, children: [
              Text('हिन्दी', locale: Locale('hi', 'IN'), style: TextStyle(fontSize: 40, height: 1.5, fontWeight: FontWeight.w800, color: AppColors.sumi, decoration: TextDecoration.none)),
              SizedBox(height: 24),
              SizedBox(width: 28, height: 28, child: CircularProgressIndicator(strokeWidth: 3, color: AppColors.sumiLight)),
            ]),
          ),
        ),
      );
}

/// 내려받기가 끝난 뒤 — 화면 언어를 아직 안 골랐으면 고르고, 골랐으면 홈.
/// 언어를 고르면 앱 전체가 다시 그려지므로 내려받기를 또 띄우지 않게 표시해 둔다.
bool _syncDone = false;

class _AfterSync extends StatelessWidget {
  const _AfterSync();
  @override
  Widget build(BuildContext context) {
    _syncDone = true;
    if (UiLang.chosen) return const MainScreen();
    return UiLangSelectScreen(
      // 한국어를 그대로 고르면 앱이 다시 그려지지 않으므로 여기서 홈으로 넘긴다
      onDone: () => Navigator.of(context).pushReplacement(MaterialPageRoute<void>(builder: (_) => const MainScreen())),
    );
  }
}

/// 단독 앱 화면 방향: 짧은 변 600 이상(아이패드·태블릿·폴드 펼침)이면 회전 허용, 아니면 세로 고정.
bool? _wideNow;
Future<void> setStandaloneOrientations([double? shortest]) async {
  shortest ??= () {
    final v = WidgetsBinding.instance.platformDispatcher.views.first;
    return v.physicalSize.shortestSide / v.devicePixelRatio;
  }();
  final wide = shortest >= 600;
  if (wide == _wideNow && shortest != 0) return;
  _wideNow = wide;
  await SystemChrome.setPreferredOrientations(wide ? DeviceOrientation.values : [DeviceOrientation.portraitUp]);
}
