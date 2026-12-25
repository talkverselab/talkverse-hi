import 'package:flutter/material.dart' hide Text;
import '../core/tr_text.dart';

import '../core/l10n.dart';
import '../core/theme.dart';
import '../services/content_sync.dart';
import '../widgets/spanish_decor.dart';

/// 그림(장면 컷·단어 그림) 내려받기 화면 — 개수·크기를 보이고 「지금 받기 / 나중에」를 먼저 묻는다(12-25). 누르기 전에는 받지 않는다.
/// 「나중에」는 받기를 멈추고 앱을 연다 — 이어 받기는 프로필의 설정에서. 못 받은 그림이 있으면 개수를 알리고 「다시 받기 / 앱 열기」.
class SyncScreen extends StatefulWidget {
  final Widget next;
  const SyncScreen({super.key, required this.next});

  @override
  State<SyncScreen> createState() => _SyncScreenState();
}

class _SyncScreenState extends State<SyncScreen> {
  bool _left = false;
  bool _started = ContentSync.instance.progress.value.running; // 받는 중에 화면이 다시 그려지면 이어서 보인다
  late (int, int) _size = ContentSync.instance.remaining;
  int _failed = 0;

  @override
  void initState() {
    super.initState();
    if (_started) _watch();
  }

  void _start() {
    setState(() {
      _started = true;
      _failed = 0;
      _size = ContentSync.instance.remaining;
    });
    _watch();
  }

  void _watch() {
    ContentSync.instance.download().then((_) {
      if (!mounted || _left) return;
      final p = ContentSync.instance.progress.value;
      final left = p.total - p.done;
      if (left > 0) {
        setState(() => _failed = left);
      } else {
        _go();
      }
    });
  }

  void _later() {
    ContentSync.instance.later().ignore(); // 「나중에」 = 정말 멈춘다
    _go();
  }

  void _go() {
    _left = true;
    Navigator.of(context).pushReplacement(PageRouteBuilder(
      pageBuilder: (_, _, _) => widget.next,
      transitionsBuilder: (_, a, _, child) => FadeTransition(opacity: a, child: child),
      transitionDuration: const Duration(milliseconds: 350),
    ));
  }

  @override
  Widget build(BuildContext context) {
    final (n, mb) = _size;
    return Scaffold(
      backgroundColor: AppColors.washi,
      body: SafeArea(
        child: Center(
          child: ConstrainedBox(
            constraints: const BoxConstraints(maxWidth: 420),
            child: Padding(
              padding: const EdgeInsets.all(28),
              child: ValueListenableBuilder<SyncProgress>(
                valueListenable: ContentSync.instance.progress,
                builder: (context, p, _) => SingleChildScrollView(child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                  Center(child: GradText(tr('힌디어유니버스'), style: const TextStyle(fontSize: 26, fontWeight: FontWeight.w900))),
                  const SizedBox(height: 28),
                  Text(_started && _failed == 0 ? tr('그림을 내려받는 중') : tr('그림 내려받기'), textAlign: TextAlign.center, style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800, color: AppColors.sumi)),
                  const SizedBox(height: 8),
                  if (!_started) ...[
                    const SizedBox(height: 14),
                    Text(trf('그림 {0}장 · 약 {1}MB', [n, mb]), textAlign: TextAlign.center, style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w800, color: AppColors.sumi)),
                    const SizedBox(height: 6),
                    Text(tr('와이파이에서 받기를 권해요. 「나중에」를 고르면 받지 않고 앱을 엽니다.'), textAlign: TextAlign.center, style: const TextStyle(fontSize: 12.5, color: AppColors.sumiLight, height: 1.5)),
                    const SizedBox(height: 4),
                    Text(tr('나중에 받으려면 프로필의 설정에서 「그림 내려받기」를 누르세요.'), textAlign: TextAlign.center, style: const TextStyle(fontSize: 12.5, color: AppColors.sumiLight, height: 1.5)),
                    const SizedBox(height: 22),
                    FilledButton(onPressed: _start, style: FilledButton.styleFrom(backgroundColor: AppColors.beni, foregroundColor: Colors.white, minimumSize: const Size.fromHeight(50), shape: const StadiumBorder()), child: Text(tr('지금 받기'), style: const TextStyle(fontWeight: FontWeight.w800))),
                    const SizedBox(height: 10),
                    OutlinedButton(onPressed: _later, style: OutlinedButton.styleFrom(foregroundColor: AppColors.sumi, side: const BorderSide(color: AppColors.line), shape: const StadiumBorder()), child: Text(tr('나중에'), style: const TextStyle(fontWeight: FontWeight.w700))),
                  ] else ...[
                  const SizedBox(height: 22),
                  ClipRRect(
                    borderRadius: BorderRadius.circular(8),
                    child: LinearProgressIndicator(value: p.total == 0 ? null : p.ratio, minHeight: 10, backgroundColor: AppColors.washiDeep, color: AppColors.beni),
                  ),
                  const SizedBox(height: 10),
                  Text('${p.done} / ${p.total}', textAlign: TextAlign.center, style: const TextStyle(fontSize: 12, color: AppColors.muted)),
                  const SizedBox(height: 28),
                  if (_failed > 0) ...[
                    Text(trf('그림 {0}장을 받지 못했어요.', [_failed]), textAlign: TextAlign.center, style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w700, color: AppColors.beni)),
                    const SizedBox(height: 10),
                    FilledButton(onPressed: _start, style: FilledButton.styleFrom(backgroundColor: AppColors.beni, foregroundColor: Colors.white, shape: const StadiumBorder()), child: Text(tr('다시 받기'))),
                    const SizedBox(height: 8),
                  ],
                  OutlinedButton(
                    onPressed: _later,
                    style: OutlinedButton.styleFrom(foregroundColor: AppColors.sumi, side: const BorderSide(color: AppColors.line), shape: const StadiumBorder()),
                    child: Text(_failed > 0 ? tr('앱 열기') : tr('그만 받고 앱 열기'), style: const TextStyle(fontWeight: FontWeight.w700)),
                  ),
                  ],
                ])),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
