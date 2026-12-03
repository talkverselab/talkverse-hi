import 'dart:convert';

import 'package:flutter/material.dart' hide Text;
import '../core/tr_text.dart';

import '../core/l10n.dart';
import '../core/pane.dart';
import '../core/platform.dart';
import '../core/prefs.dart';
import '../core/theme.dart';
import '../data/usage_pages.dart';
import '../services/ko_reading.dart';
import '../services/learner_prefs.dart';
import '../services/script_sync.dart';
import '../services/tts_service.dart';

/// L0 「자주 쓰는 문장」 — 하루 20문장 × 10일(베트남어앱 `l0_course_screen.dart` 방식을 힌디어에 맞춰 옮김, 2026-12-02).
/// 사용자 확정(vi 11-25): 2일차부터 **맨 위에 누적 복습**, 달성률은 낮아도 그대로 보여 주고, 꾸짖는 말 없이 칭찬만.
/// 누적 복습 = 플래시카드. 한국어 뜻을 보고 말해 본 뒤 뒤집고, 아는 문장만 체크. 달성률 = 복습한 문장 가운데 체크한 비율.
/// 자료 `assets/data/sentences/hi_l0_sentences.json`(`tools/l0_sentences_hi.py`) — 서버 원고 판이 있으면 그것([ScriptSync]). 음성은 기기 TTS. 무료.
class L0Item {
  final String id, tl, rd, ko, note;
  const L0Item(this.id, this.tl, this.rd, this.ko, this.note);
}

class L0Data {
  static const perDay = 20;
  static const path = 'sentences/hi_l0_sentences.json';

  /// 말하는 사람이 여자면 여성판(tl_f·rd_f)이 있는 문장은 그것을 쓴다.
  static List<L0Item> parse(String raw, {bool female = false}) => [
        for (final s in ((jsonDecode(raw) as Map<String, dynamic>)['sets'] as List? ?? const []))
          for (final x in ((s as Map)['sentences'] as List? ?? const []).cast<Map>())
            L0Item('${x['id']}', '${(female ? x['tl_f'] : null) ?? x['tl']}', '${(female ? x['rd_f'] : null) ?? x['rd'] ?? ''}', '${(female ? x['ko_f'] : null) ?? x['ko'] ?? ''}', '${x['note'] ?? ''}'),
      ];

  static Future<List<L0Item>> load() async => parse(await ScriptSync.instance.load(path), female: LearnerPrefs.isFemale);

  static int dayCount(List<L0Item> all) => (all.length / perDay).ceil();
  static List<L0Item> newOf(List<L0Item> all, int day) => all.skip((day - 1) * perDay).take(perDay).toList();
  static List<L0Item> reviewOf(List<L0Item> all, int day) => all.take((day - 1) * perDay).toList();
  static int rate(Set<String> known, List<L0Item> items) => items.isEmpty ? 0 : (items.where((x) => known.contains(x.id)).length * 100 / items.length).round();

  /// 누적 복습 안내(사용자 원문 2026-11-25, vi 와 같은 문구).
  static String message(int day) {
    if (day >= 10) return tr('놀랍지 않나요? 하루 10~20분이면 2주 만에 200문장을 80% 이상 말할 수 있어요.');
    if (day >= 6) return tr('한 주 더 복습하면 80%가 돼요.');
    if (day >= 5) return tr('5일을 채웠어요. 달성률이 50% 이상 올라갈 거예요.');
    return tr('달성률이 10%가 나와도 괜찮아요. 믿고 5일만 누적 복습해 보세요.');
  }
}

/// 칭찬 — 얼마 만에 오든, 몇 %든 칭찬한다(사용자 지시 2026-11-25).
class L0Cheer {
  static int step(int pct) => pct ~/ 10 * 10;

  /// 달성률 10% 단위 고지를 새로 넘었을 때만. [best] = 지금까지 넘은 가장 높은 고지.
  static String? rate(int best, int pct) {
    final s = step(pct);
    if (s <= best || s == 0) return null;
    if (s >= 100) return tr('🏆 달성률 100%! 전부 말했어요. 정말 대단해요!');
    if (s >= 80) return trf('🎉 달성률 {0}% 달성! 목표였던 80%를 넘었어요!', [s]);
    if (s >= 50) return trf('🎉 달성률 {0}% 달성! 절반을 넘었어요. 입에 붙기 시작했어요.', [s]);
    if (s >= 20) return trf('👏 달성률 {0}% 달성! 지난번보다 더 많이 말했어요.', [s]);
    return tr('👏 달성률 10% 달성! 첫 고지를 넘었어요. 이대로만 하면 돼요.');
  }

  /// 지난번 복습한 날과 오늘 사이([gap]일, 처음이면 null).
  static String gap(int? gap, int streak) {
    if (gap == null) return tr('🌱 첫 복습을 해냈어요. 시작이 제일 어려운 거예요!');
    if (gap <= 0) return tr('💪 오늘 또 했어요! 한 번 더 한 만큼 입에 더 붙어요.');
    if (gap == 1) return trf('🔥 {0}일째 매일 하고 있어요. 최고예요!', [streak]);
    if (gap <= 3) return tr('👍 3일 안에 돌아왔어요. 잊기 전에 딱 맞춰 왔어요!');
    if (gap <= 7) return tr('😊 일주일 안에 돌아왔어요. 다시 온 게 제일 잘한 거예요!');
    return tr('🤗 다시 돌아왔어요! 돌아온 것만으로 충분히 잘했어요.');
  }

  static String _day(DateTime d) => '${d.year}-${d.month.toString().padLeft(2, '0')}-${d.day.toString().padLeft(2, '0')}';

  /// 복습 한 번을 기록하고 칭찬 줄들을 돌려준다.
  static Future<List<String>> record(int pct, {DateTime? now}) async {
    final p = await Prefs.getInstance();
    final today = now ?? DateTime.now();
    final last = DateTime.tryParse(p.getString('l0_last_v1') ?? '');
    final g = last == null ? null : DateTime(today.year, today.month, today.day).difference(DateTime(last.year, last.month, last.day)).inDays;
    var streak = p.getInt('l0_streak_v1') ?? 0;
    streak = g == null ? 1 : g == 0 ? (streak < 1 ? 1 : streak) : g == 1 ? streak + 1 : 1;
    final best = p.getInt('l0_best_v1') ?? 0;
    final r = rate(best, pct);
    await p.setString('l0_last_v1', _day(today));
    await p.setInt('l0_streak_v1', streak);
    if (step(pct) > best) await p.setInt('l0_best_v1', step(pct));
    return [?r, gap(g, streak)];
  }
}

/// 기록 — 아는 문장(문장 번호), 새 문장을 본 날, 누적 복습을 마친 날. 문장 번호로 적어 성별판을 바꿔도 이어진다. 키는 Prefs 가 `hi_` 를 붙인다.
class L0Progress {
  static const _known = 'l0_known_v1', _days = 'l0_days_v1', _reviewed = 'l0_reviewed_v1';
  static Future<Set<String>> _get(String k) async => ((await Prefs.getInstance()).getStringList(k) ?? const []).toSet();
  static Future<Set<String>> known() => _get(_known);
  static Future<Set<String>> days() => _get(_days);
  static Future<Set<String>> reviewed() => _get(_reviewed);
  static Future<void> _add(String k, String v) async {
    final p = await Prefs.getInstance();
    await p.setStringList(k, {...?p.getStringList(k), v}.toList());
  }

  static Future<void> markDay(int day) => _add(_days, '$day');
  static Future<void> markReviewed(int day) => _add(_reviewed, '$day');
  static Future<void> setKnown(String id, bool ok) async {
    final p = await Prefs.getInstance();
    final s = (p.getStringList(_known) ?? const []).toSet();
    ok ? s.add(id) : s.remove(id);
    await p.setStringList(_known, s.toList());
  }
}

void _speak(L0Item x) => TtsService.instance.speakAs(x.tl.replaceAll('।', ''), gender: LearnerPrefs.isFemale ? 'female' : 'male', rate: 0.45);

/// 달성률 막대.
class L0Meter extends StatelessWidget {
  final int pct;
  const L0Meter(this.pct, {super.key});
  @override
  Widget build(BuildContext context) => Row(children: [
        Expanded(
          child: ClipRRect(
            borderRadius: BorderRadius.circular(6),
            child: LinearProgressIndicator(value: pct / 100, minHeight: 10, backgroundColor: AppColors.line, color: AppColors.matcha),
          ),
        ),
        const SizedBox(width: 10),
        Text(trf('달성률 {0}%', [pct]), style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w800, color: AppColors.matcha)),
      ]);
}

Widget _panel({required Widget child, Color? color, VoidCallback? onTap, Key? key}) => Padding(
      padding: const EdgeInsets.only(bottom: 8),
      child: Material(
        key: key,
        color: color ?? AppColors.washi,
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14), side: const BorderSide(color: AppColors.line)),
        child: InkWell(borderRadius: BorderRadius.circular(14), onTap: onTap, child: Padding(padding: const EdgeInsets.all(14), child: child)),
      ),
    );

/// 과정 첫 화면 — 안내·전체 달성률·복습 단추·날짜 목록.
class L0CourseScreen extends StatefulWidget {
  const L0CourseScreen({super.key});
  @override
  State<L0CourseScreen> createState() => _L0CourseScreenState();
}

class _L0CourseScreenState extends State<L0CourseScreen> {
  List<L0Item>? _all;
  Set<String> _known = {}, _days = {}, _rev = {};

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final all = await L0Data.load();
    final k = await L0Progress.known(), d = await L0Progress.days(), r = await L0Progress.reviewed();
    if (!mounted) return;
    setState(() {
      _all = all;
      _known = k;
      _days = d;
      _rev = r;
    });
  }

  @override
  Widget build(BuildContext context) {
    final all = _all;
    return Scaffold(
      backgroundColor: AppColors.washi,
      appBar: AppBar(title: Text(tr('자주 쓰는 문장 200'))),
      body: all == null
          ? const Center(child: CircularProgressIndicator())
          : ListView(padding: EdgeInsets.fromLTRB(16, 12, 16, 24 + bottomInset(context)), children: [
              _panel(
                color: AppColors.washiDeep,
                child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                  Text(tr('하루 10~20분, 2주 만에 200문장'), style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w800, color: AppColors.sumi)),
                  const SizedBox(height: 4),
                  Text(tr('하루 20문장. 2일차부터는 누적 복습이 맨 위에 옵니다. 처음엔 달성률이 10%여도 괜찮아요 — 5일이면 50% 이상, 한 주 더 복습하면 80%가 됩니다.'),
                      style: const TextStyle(fontSize: 13.5, color: AppColors.sumiLight, height: 1.5)),
                  const SizedBox(height: 10),
                  L0Meter(L0Data.rate(_known, all)),
                  const SizedBox(height: 10),
                  Builder(builder: (context) {
                    final seen = [
                      for (var d = 1; d <= L0Data.dayCount(all); d++)
                        if (_days.contains('$d')) ...L0Data.newOf(all, d),
                    ];
                    return SizedBox(
                      width: double.infinity,
                      child: OutlinedButton.icon(
                        key: const ValueKey('l0-review-all'),
                        onPressed: seen.isEmpty
                            ? null
                            : () async {
                                await openFull(context, (_) => L0ReviewScreen(day: 0, items: seen));
                                _load();
                              },
                        icon: const Icon(Icons.style_rounded, size: 18),
                        label: Text(seen.isEmpty ? tr('복습 — 1일차를 먼저 열어 보세요') : trf('복습 · 플래시카드 {0}문장', [seen.length])),
                      ),
                    );
                  }),
                ]),
              ),
              for (var d = 1; d <= L0Data.dayCount(all); d++)
                _panel(
                  key: ValueKey('l0-day-$d'),
                  onTap: () async {
                    await openFull(context, (_) => L0DayScreen(day: d, all: all));
                    _load();
                  },
                  child: Row(children: [
                    Container(
                      width: 40,
                      height: 40,
                      alignment: Alignment.center,
                      decoration: BoxDecoration(color: _days.contains('$d') ? AppColors.matcha : AppColors.ai, borderRadius: BorderRadius.circular(10)),
                      child: Text('$d', style: const TextStyle(color: Colors.white, fontWeight: FontWeight.w800)),
                    ),
                    const SizedBox(width: 12),
                    Expanded(
                      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                        Text(trf('{0}일차', [d]), style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w800, color: AppColors.sumi)),
                        Text(
                          d == 1 ? trf('새 문장 {0}', [L0Data.newOf(all, d).length]) : trf('누적 복습 {0} + 새 문장 {1}', [L0Data.reviewOf(all, d).length, L0Data.newOf(all, d).length]),
                          style: const TextStyle(fontSize: 12, color: AppColors.muted),
                        ),
                      ]),
                    ),
                    if (_days.contains('$d') && (d == 1 || _rev.contains('$d')))
                      const Icon(Icons.check_circle, color: AppColors.matcha, size: 20)
                    else
                      const Icon(Icons.chevron_right, color: AppColors.muted),
                  ]),
                ),
            ]),
    );
  }
}

/// 하루치 — 맨 위 누적 복습(2일차부터) + 새 문장 20개. 문장을 누르면 소리.
class L0DayScreen extends StatefulWidget {
  final int day;
  final List<L0Item> all;
  const L0DayScreen({super.key, required this.day, required this.all});
  @override
  State<L0DayScreen> createState() => _L0DayScreenState();
}

class _L0DayScreenState extends State<L0DayScreen> {
  bool _reviewed = false;
  int? _lastPct;

  @override
  void initState() {
    super.initState();
    UsagePages.view(UsagePages.l0Day(widget.day));
    L0Progress.markDay(widget.day);
    L0Progress.reviewed().then((r) {
      if (mounted) setState(() => _reviewed = r.contains('${widget.day}'));
    });
    KoReadingPrefs.show.addListener(_onRd);
  }

  void _onRd() {
    if (mounted) setState(() {});
  }

  @override
  void dispose() {
    KoReadingPrefs.show.removeListener(_onRd);
    TtsService.instance.stop();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final items = L0Data.newOf(widget.all, widget.day), review = L0Data.reviewOf(widget.all, widget.day);
    return Scaffold(
      backgroundColor: AppColors.washi,
      appBar: AppBar(title: Text(trf('{0}일차', [widget.day])), actions: const [KoReadingToggleAction()]),
      body: ListView(padding: EdgeInsets.fromLTRB(16, 12, 16, 24 + bottomInset(context)), children: [
        if (review.isNotEmpty)
          _panel(
            key: const ValueKey('l0-review'),
            color: AppColors.washiDeep,
            onTap: () async {
              final known0 = await L0Progress.known();
              if (!context.mounted) return;
              await openFull(context, (_) => L0ReviewScreen(day: widget.day, items: review));
              final r = await L0Progress.reviewed(), k = await L0Progress.known();
              if (mounted) {
                setState(() {
                  _reviewed = r.contains('${widget.day}');
                  if (_reviewed || k.length != known0.length) _lastPct = L0Data.rate(k, review);
                });
              }
            },
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Row(children: [
                Icon(_reviewed ? Icons.check_circle : Icons.style_rounded, color: _reviewed ? AppColors.matcha : AppColors.beni, size: 20),
                const SizedBox(width: 8),
                Expanded(child: Text(trf('먼저 누적 복습 · {0}문장', [review.length]), style: const TextStyle(fontSize: 15, fontWeight: FontWeight.w800, color: AppColors.sumi))),
                const Icon(Icons.chevron_right, color: AppColors.muted),
              ]),
              const SizedBox(height: 6),
              Text(L0Data.message(widget.day), style: const TextStyle(fontSize: 13, color: AppColors.sumiLight, height: 1.45)),
              if (_lastPct != null) ...[const SizedBox(height: 8), L0Meter(_lastPct!)],
            ]),
          ),
        Padding(
          padding: const EdgeInsets.fromLTRB(2, 6, 2, 8),
          child: Text(trf('새 문장 {0} — 누르면 소리가 나요', [items.length]), style: const TextStyle(fontSize: 13, fontWeight: FontWeight.w700, color: AppColors.gualdaDeep)),
        ),
        for (final x in items) L0Card(item: x),
      ]),
    );
  }
}

class L0Card extends StatelessWidget {
  final L0Item item;
  const L0Card({super.key, required this.item});
  @override
  Widget build(BuildContext context) => _panel(
        onTap: () => _speak(item),
        child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(item.tl, style: const TextStyle(fontSize: 20, fontWeight: FontWeight.w700, color: AppColors.sumi, height: 1.45)),
              if (item.rd.isNotEmpty) KoReadingText(item.rd, style: const TextStyle(fontSize: 13, color: AppColors.muted)),
              const SizedBox(height: 2),
              Text(item.ko, style: const TextStyle(fontSize: 14.5, color: AppColors.sumiLight)),
              if (item.note.isNotEmpty) Text(item.note, style: const TextStyle(fontSize: 12, color: AppColors.muted)),
            ]),
          ),
          const Padding(padding: EdgeInsets.only(top: 4, left: 8), child: Icon(Icons.volume_up_rounded, size: 20, color: AppColors.ai)),
        ]),
      );
}

/// 누적 복습 — 플래시카드. 뜻을 보고 말해 본 뒤 뒤집고, 아는 문장만 체크. 「달성률 보기」로 언제든 끝낸다.
class L0ReviewScreen extends StatefulWidget {
  final int day; // 0 = 과정 화면의 자유 복습
  final List<L0Item> items;
  const L0ReviewScreen({super.key, required this.day, required this.items});
  @override
  State<L0ReviewScreen> createState() => _L0ReviewScreenState();
}

class _L0ReviewScreenState extends State<L0ReviewScreen> {
  late final List<L0Item> _q = [...widget.items]..shuffle();
  int _i = 0, _ok = 0, _seen = 0;
  List<String> _cheer = const [];
  bool _open = false, _know = false;

  @override
  void dispose() {
    TtsService.instance.stop();
    super.dispose();
  }

  Future<void> _next({bool finish = false}) async {
    await L0Progress.setKnown(_q[_i].id, _know);
    if (_know) _ok++;
    _seen = _i + 1;
    final end = finish || _i + 1 >= _q.length;
    if (end) {
      if (widget.day > 0) await L0Progress.markReviewed(widget.day);
      _cheer = await L0Cheer.record((_ok * 100 / _seen).round());
    }
    if (!mounted) return;
    setState(() {
      _i = end ? _q.length : _i + 1;
      _open = false;
      _know = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    final done = _i >= _q.length;
    final name = widget.day > 0 ? tr('누적 복습') : tr('복습');
    return Scaffold(
      backgroundColor: AppColors.washi,
      appBar: AppBar(title: Text(done ? trf('{0} 끝', [name]) : '$name ${_i + 1} / ${_q.length}')),
      body: SafeArea(child: Padding(padding: const EdgeInsets.fromLTRB(20, 12, 20, 20), child: done ? _result() : _card(_q[_i]))),
    );
  }

  Widget _result() {
    final pct = (_ok * 100 / (_seen == 0 ? 1 : _seen)).round();
    return Column(mainAxisAlignment: MainAxisAlignment.center, children: [
      Text(trf('{0}문장 중 {1}문장을 알아요', [_seen, _ok]), style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w800, color: AppColors.sumi)),
      const SizedBox(height: 16),
      L0Meter(pct),
      const SizedBox(height: 14),
      for (final c in _cheer)
        Container(
          width: double.infinity,
          margin: const EdgeInsets.only(bottom: 8),
          padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 10),
          decoration: BoxDecoration(color: AppColors.matcha.withValues(alpha: 0.1), borderRadius: BorderRadius.circular(12)),
          child: Text(c, style: const TextStyle(fontSize: 14.5, fontWeight: FontWeight.w700, color: AppColors.sumi, height: 1.4)),
        ),
      const SizedBox(height: 12),
      SizedBox(
        width: double.infinity,
        child: FilledButton(key: const ValueKey('l0-done'), onPressed: () => Navigator.pop(context), child: Text(tr('마침'))),
      ),
    ]);
  }

  Widget _card(L0Item x) => Column(children: [
        Expanded(
          child: GestureDetector(
            key: const ValueKey('l0-flip'),
            behavior: HitTestBehavior.opaque,
            onTap: () {
              setState(() => _open = !_open);
              if (_open) _speak(x);
            },
            child: Container(
              width: double.infinity,
              padding: const EdgeInsets.all(20),
              decoration: BoxDecoration(color: AppColors.washiDeep, borderRadius: BorderRadius.circular(18), border: Border.all(color: AppColors.line)),
              child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
                Text(x.ko, textAlign: TextAlign.center, style: const TextStyle(fontSize: 22, fontWeight: FontWeight.w800, color: AppColors.sumi, height: 1.4)),
                const SizedBox(height: 18),
                if (!_open)
                  Text(tr('힌디어로 말해 보고, 눌러서 확인해요'), style: const TextStyle(fontSize: 13, color: AppColors.muted))
                else ...[
                  Text(x.tl, textAlign: TextAlign.center, style: const TextStyle(fontSize: 26, fontWeight: FontWeight.w700, color: AppColors.beni, height: 1.45)),
                  if (x.rd.isNotEmpty) Padding(padding: const EdgeInsets.only(top: 4), child: Text(x.rd, textAlign: TextAlign.center, style: const TextStyle(fontSize: 14, color: AppColors.muted))),
                  IconButton(onPressed: () => _speak(x), icon: const Icon(Icons.volume_up_rounded, color: AppColors.ai)),
                ],
              ]),
            ),
          ),
        ),
        const SizedBox(height: 12),
        CheckboxListTile(
          key: const ValueKey('l0-know'),
          value: _know,
          onChanged: (v) => setState(() => _know = v ?? false),
          title: Text(tr('이 문장은 말할 수 있어요')),
          controlAffinity: ListTileControlAffinity.leading,
          contentPadding: EdgeInsets.zero,
        ),
        Row(children: [
          Expanded(child: OutlinedButton(key: const ValueKey('l0-finish'), onPressed: () => _next(finish: true), child: Text(tr('달성률 보기')))),
          const SizedBox(width: 8),
          Expanded(child: FilledButton(key: const ValueKey('l0-next'), onPressed: _next, child: Text(tr('다음')))),
        ]),
      ]);
}
