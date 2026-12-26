import 'package:drift/drift.dart' show Constant, Expression, FunctionCallExpression, OrderingTerm;
import 'package:flutter/material.dart' hide Text;
import '../core/tr_text.dart';

import '../screens/word_freq_screen.dart' show cliffLabel;

import '../core/l10n.dart';
import '../core/theme.dart';
import '../data/db/app_database.dart';
import '../embed.dart' show appDb;
import '../services/devanagari.dart';
import '../services/dialogue_service.dart';
import '../services/ko_reading.dart';

/// 단어장(DB `words`, 1,500)에서 기본형으로 찾기 — 문장 레마 칩용(일본어앱 2026-11-04 `WordService.byLemmas` 와 같은 역할).
Future<Map<String, WordRow>> wordsByLemmas(Iterable<String> bases) async {
  final keys = bases.toSet().where((b) => b.isNotEmpty).toList();
  if (keys.isEmpty) return const {};
  final norm = {for (final k in keys) k: wordKey(k)};
  final rows = await wordsByKeys(appDb, norm.values.toSet());
  return {for (final e in norm.entries) if (rows[e.value] != null) e.key: rows[e.value]!};
}

/// 철자만 다른 같은 낱말(단어장에는 한 가지만 둔다, 12-26) — 옛 표기를 눌러도 단어장 낱말이 열리게.
const _variants = {
  'मै': 'मैं', 'नही': 'नहीं', 'लिये': 'लिए', 'चाहिये': 'चाहिए', 'जरुरत': 'जरूरत', 'शुरु': 'शुरू', 'रूकना': 'रुकना', 'पहुचना': 'पहुंचना',
  'अन्दर': 'अंदर', 'खतम': 'खत्म', 'आखरी': 'आखिरी', 'अमरीकी': 'अमेरिकी', 'ख्याल': 'खयाल', 'सुअर': 'सूअर', 'हेलो': 'हैलो', 'डाटा': 'डेटा', 'गुरू': 'गुरु', 'पूछ': 'पूछना', 'बिलकुल': 'बिल्कुल',
  'सुन्दर': 'सुंदर', 'शान्ति': 'शांति', 'सिद्धान्त': 'सिद्धांत', 'कैम्प': 'कैंप', 'स्वतन्त्रता': 'स्वतंत्रता',
};

/// 단어장에서 찾을 때 쓰는 꼴 — 누크타(़)를 떼고 ँ→ं 로 맞춘 글자.
String wordKey(String word) {
  if (word == 'हँस') return 'हंसना'; // 웃다의 어간. 점만 다른 हंस(백조)와 섞이지 않게 떼기 전에 가른다
  final n = Devanagari.normalize(word);
  return _variants[n] ?? n;
}

/// [wordKey] 꼴로 단어장 찾기. 단어장은 바른 철자(लड़की)로 적혀 있으므로 표 쪽도 같은 꼴로 바꿔 견준다. 겹치면 순위가 앞선 것.
Future<Map<String, WordRow>> wordsByKeys(AppDatabase db, Set<String> keys) async {
  Expression<String> replace(Expression<String> e, String a, String b) => FunctionCallExpression('replace', [e, Constant(a), Constant(b)]);
  final rows = await (db.select(db.words)
        ..where((w) => replace(replace(w.word, '\u093C', ''), '\u0901', '\u0902').isIn(keys))
        ..orderBy([(w) => OrderingTerm.asc(w.rank)]))
      .get();
  final out = <String, WordRow>{};
  for (final r in rows) {
    out.putIfAbsent(Devanagari.normalize(r.word), () => r);
  }
  return out;
}

/// 칩에 쓰는 짧은 뜻 — **옮긴 뒤** 첫 뜻만. 괄호 설명 안의 쉼표에서 잘리지 않게 설명을 먼저 뗀다(12-26).
String shortGloss(String shown) {
  final s = shown.replaceAll(RegExp(r'\s*[(（][^)）]*[)）]'), '').trim();
  return (s.isEmpty ? shown : s).split(RegExp(r'[,;·/、，]')).first.trim();
}

/// 문장의 내용어(레마) 칩 — 단어장에 있는 말은 누르면 단어 시트, 없는 말은 회색.
/// 같은 기본형은 한 번만. 단어장에 없는 레마 목록은 uk 세션이 채운다(`data/review/write/missing_lemmas.csv`).
class LemmaChips extends StatelessWidget {
  final DialogueTurn turn;
  final bool compact;
  const LemmaChips({super.key, required this.turn, this.compact = false});

  @override
  Widget build(BuildContext context) {
    final seen = <String>{};
    final lemmas = [for (final l in turn.lemmas) if (seen.add(l.base)) l];
    if (lemmas.isEmpty) return const SizedBox.shrink();
    return FutureBuilder<Map<String, WordRow>>(
      key: ValueKey('${turn.num}:${turn.tl}'),
      future: wordsByLemmas(lemmas.map((l) => l.base)),
      builder: (context, snap) {
        final found = snap.data ?? const {};
        return Wrap(spacing: 6, runSpacing: 6, children: [
          for (final l in lemmas)
            _Chip(
              label: l.base,
              gloss: found[l.base]?.meaningKo == null ? null : UiLang.trWord(found[l.base]!.meaningKo!),
              compact: compact,
              onTap: found[l.base] == null ? null : () => showWordSheet(context, found[l.base]!),
            ),
        ]);
      },
    );
  }
}

class _Chip extends StatelessWidget {
  final String label;
  final String? gloss;
  final bool compact;
  final VoidCallback? onTap;
  const _Chip({required this.label, this.gloss, this.compact = false, this.onTap});
  @override
  Widget build(BuildContext context) {
    final on = onTap != null;
    return InkWell(
      onTap: onTap,
      borderRadius: BorderRadius.circular(10),
      child: Container(
        padding: EdgeInsets.symmetric(horizontal: compact ? 7 : 9, vertical: compact ? 3 : 4),
        decoration: BoxDecoration(
          color: on ? AppColors.washi : AppColors.washiDeep,
          border: Border.all(color: on ? AppColors.beni.withValues(alpha: 0.7) : AppColors.line),
          borderRadius: BorderRadius.circular(10),
        ),
        child: Row(mainAxisSize: MainAxisSize.min, children: [
          Text(label, style: TextStyle(fontSize: compact ? 12.5 : 14, fontWeight: FontWeight.w800, color: on ? AppColors.sumi : AppColors.muted)),
          if (gloss != null && gloss!.isNotEmpty) ...[
            const SizedBox(width: 5),
            Text(shortGloss(gloss!), maxLines: 1, overflow: TextOverflow.ellipsis, style: TextStyle(fontSize: compact ? 10 : 11, color: AppColors.sumiLight)),
          ],
        ]),
      ),
    );
  }
}

/// 단어 시트 — 단어·독음·뜻·품사·절벽 구간.
Future<void> showWordSheet(BuildContext context, WordRow w) => showModalBottomSheet(
      context: context,
      showDragHandle: true,
      backgroundColor: AppColors.washi,
      builder: (c) => SafeArea(
        top: false,
        child: Padding(
          padding: const EdgeInsets.fromLTRB(24, 0, 24, 24),
          child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.start, children: [
            Row(crossAxisAlignment: CrossAxisAlignment.end, children: [
              Text(w.word, style: const TextStyle(fontSize: 30, fontWeight: FontWeight.w800, color: AppColors.sumi, height: 1.4)),
              const SizedBox(width: 10),
              if (w.cefr != null) Padding(padding: const EdgeInsets.only(bottom: 6), child: KoReadingText(w.cefr!, style: const TextStyle(fontSize: 15, color: AppColors.muted))),
              const Spacer(),
              if (w.region != null)
                Container(
                  padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
                  decoration: BoxDecoration(color: AppColors.beni.withValues(alpha: 0.1), borderRadius: BorderRadius.circular(8)),
                  child: Text(cliffLabel(w.region!), style: const TextStyle(fontSize: 12, fontWeight: FontWeight.w800, color: AppColors.beni)),
                ),
            ]),
            const SizedBox(height: 6),
            Text(UiLang.trWord(w.meaningKo ?? ''), style: const TextStyle(fontSize: 18, fontWeight: FontWeight.w700, color: AppColors.sumi)),
            const SizedBox(height: 6),
            Text(trf('빈도 {0}위 · {1}', [w.rank, w.pos ?? '']), style: const TextStyle(fontSize: 12, color: AppColors.muted)),
          ]),
        ),
      ),
    );
