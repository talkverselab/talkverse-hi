import 'dart:convert';
import 'dart:io';
import 'dart:ui' show Locale;

import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import 'package:path_provider/path_provider.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../services/script_sync.dart';
import 'embed_env.dart';

/// 화면 언어(설명 언어) — 출시 43개국에서 쓰는 말 가운데 고른다(사용자 지시 2026-12-03, 베트남어앱 구현을 옮김). 이 앱이 가르치는 힌디어는 빼고 베트남어를 넣었다.
/// 처음 로그인할 때 고르고 프로필에서 바꾼다. 원문은 한국어이고, 번역 묶음 `i18n/<코드>.json` 이
/// 「한국어 문장 → 그 언어 문장」 표다. 묶음은 서버 원고(ScriptSync)로도 받아 빌드 없이 고칠 수 있다.
/// 묶음에 없는 문장은 한국어 그대로 나온다.
class UiLang {
  UiLang._();

  /// (코드, 그 언어로 쓴 이름, 한국어 이름)
  static const langs = <(String, String, String)>[
    ('ko', '한국어', '한국어'),
    ('en', 'English', '영어'),
    ('ja', '日本語', '일본어'),
    ('zh-Hant', '繁體中文', '중국어 번체'),
    ('th', 'ไทย', '태국어'),
    ('id', 'Bahasa Indonesia', '인도네시아어'),
    ('ms', 'Bahasa Melayu', '말레이어'),
    ('fil', 'Filipino', '필리핀어'),
    ('my', 'မြန်မာ', '미얀마어'),
    ('km', 'ខ្មែរ', '크메르어'),
    ('lo', 'ລາວ', '라오어'),
    ('vi', 'Tiếng Việt', '베트남어'),
    ('uz', 'Oʻzbekcha', '우즈베크어'),
    ('kk', 'Қазақша', '카자흐어'),
    ('mn', 'Монгол', '몽골어'),
    ('es', 'Español', '스페인어'),
    ('pt', 'Português', '포르투갈어'),
    ('de', 'Deutsch', '독일어'),
    ('fr', 'Français', '프랑스어'),
    ('it', 'Italiano', '이탈리아어'),
    ('nl', 'Nederlands', '네덜란드어'),
  ];

  static String code = 'ko';
  static bool chosen = false;

  /// 바뀌면 앱 전체를 다시 그린다(main.dart 가 듣는다).
  static final ValueNotifier<String> notifier = ValueNotifier<String>('ko');

  static const _key = '${storePrefix}ui_lang';
  static Map<String, String> _s = const {};
  static List<(RegExp, String)> _t = const [];
  static Map<String, String> _c = const {}; // 화면 문구와 한국어가 겹치는 낱말 뜻(「나」= Me / I, 「금」= Fri / gold)
  static final Map<String, String> _memo = {};
  static final _hangul = RegExp('[가-힣]');

  static String nameOf(String c) => langs.firstWhere((l) => l.$1 == c, orElse: () => langs.first).$2;

  static Future<void> init() async {
    final p = await SharedPreferences.getInstance();
    var c = p.getString(_key);
    // 옛 표시 언어 설정(한국어·English·日本語·中文, 빌드 34까지)을 이어받는다 — 영어·일본어·중국어를 골랐던 사람은 그대로.
    if (c == null) {
      final old = p.getString('${storePrefix}app_lang');
      if (old != null && old != 'ko') {
        c = old == 'zh' ? 'zh-Hant' : old;
        await p.setString(_key, c);
      }
    }
    chosen = c != null;
    // 아직 안 골랐으면 기기 언어로 짐작해 둔다 — 첫 실행의 내려받기 화면이 언어 고르기보다 먼저 나온다(12-25, vi 4e54f2a4).
    // chosen 은 false 그대로라 고르기 화면은 나온다.
    final use = c ?? guess();
    if (langs.any((l) => l.$1 == use)) {
      code = use;
      await _load();
    }
    notifier.value = code;
  }

  /// 기기 언어에서 짐작한 첫 제안.
  static String guess([Locale? device]) {
    final l = device ?? PlatformDispatcher.instance.locale;
    if (l.languageCode == 'zh') return 'zh-Hant';
    if (l.languageCode == 'tl') return 'fil';
    return langs.any((x) => x.$1 == l.languageCode) ? l.languageCode : 'en';
  }

  static Future<void> set(String c) async {
    code = c;
    chosen = true;
    final p = await SharedPreferences.getInstance();
    await p.setString(_key, c);
    await _load0(fetch: false);
    if (c != 'ko') {
      // 뜻풀이 묶음이 기기에 아직 없으면(그 언어를 처음 고름) 받을 때까지 잠깐 기다린다 —
      // 그러지 않으면 첫 화면의 회화 제목·주제 이름이 한국어로 남는다.
      if (c != 'en') _fetchContent('en').ignore();
      final f = _fetchContent(c);
      if (_content && (await _contentFile(c)).existsSync()) {
        f.ignore();
      } else {
        try {
          await f.timeout(const Duration(seconds: 10));
        } catch (_) {}
      }
    }
    notifier.value = c;
  }

  static Future<void> _load() => _load0();

  /// 서버 원고를 새로 받은 뒤 묶음을 다시 읽는다.
  static Future<void> reload() => _load0(fetch: false);

  static Future<void> _load0({bool fetch = true}) async {
    // 다 읽은 뒤 한꺼번에 바꾼다 — 화면이 떠 있는 동안 다시 읽어도 한국어가 비치지 않게(12-25, mn 1cafd88)
    final lang = code;
    if (lang == 'ko') {
      _memo.clear();
      _s = const {};
      _t = const [];
      _c = const {};
      return;
    }
    final s = <String, String>{};
    final c = <String, String>{};
    final byOrder = <int, List<(RegExp, String)>>{};
    // 화면 문구 묶음(앱 안 + 서버 원고) → 학습 자료 뜻풀이 묶음(기기에 받아 둔 것, 고른 언어 것만)
    // 문장(s)·낱말(c)은 나중에 읽은 것이 이기고, 이름 틀(t)은 먼저 맞는 것이 이긴다 — 틀은 화면 문구 0 → 고른 언어 1 → 영어 2 차례로 놓는다(12-26).
    final texts = <(int, String)>[];
    try {
      texts.add((0, await ScriptSync.instance.load('i18n/$lang.json')));
    } catch (_) {}
    // 고른 언어의 뜻풀이가 아직 없으면 영어 뜻풀이라도 — 그 위에 고른 언어 것을 얹는다
    var content = false;
    for (final c in {'en', lang}) {
      try {
        final f = await _contentFile(c);
        if (f.existsSync()) {
          texts.add((c == lang ? 1 : 2, await f.readAsString()));
          content = true;
        }
      } catch (_) {}
    }
    for (final (order, text) in texts) {
      final t = byOrder[order] = [];
      try {
        final j = json.decode(text) as Map<String, dynamic>;
        (j['c'] as Map<String, dynamic>? ?? const {}).forEach((k, v) {
          if (v is String && v.isNotEmpty) c[k] = v;
        });
        (j['s'] as Map<String, dynamic>? ?? const {}).forEach((k, v) {
          if (v is String && v.isNotEmpty) s[k] = v;
        });
        for (final e in (j['t'] as List? ?? const [])) {
          final ko = e[0] as String, tr = e[1] as String;
          if (tr.isEmpty) continue;
          // 「{0}편 남음」 → ^(.+?)편 남음$
          final parts = ko.split(RegExp(r'\{\d+\}'));
          final order = RegExp(r'\{(\d+)\}').allMatches(ko).map((m) => m[1]!).toList();
          final re = RegExp('^${parts.map(RegExp.escape).join('(.+?)')}\$', dotAll: true);
          var out = tr;
          for (var i = 0; i < order.length; i++) {
            out = out.replaceAll('{${order[i]}}', '\u0001$i\u0002');
          }
          t.add((re, out));
        }
      } catch (_) {/* 묶음이 없으면 한국어 그대로 */}
    }
    if (code != lang) return; // 읽는 사이에 언어를 바꿨으면 그쪽이 읽은 것을 쓴다
    _memo.clear();
    _content = content;
    _s = s;
    _c = c;
    _t = [for (final o in const [0, 1, 2]) ...?byOrder[o]];
    if (fetch) {
      if (lang != 'en') _fetchContent('en').ignore();
      _fetchContent(lang).ignore();
    }
  }

  /// 학습 자료 뜻풀이 묶음 — 언어마다 크므로(수만 문장) 고른 언어 것만, 서버 자리
  /// `script/<앱>/i18n_content/<코드>.json` 에서 받는다. 서버 파일이 바뀌면(ETag) 다시 받아 다음 화면부터 쓴다.
  static Future<File> _contentFile(String c) async =>
      File('${(await getApplicationSupportDirectory()).path}/${storePrefix}i18n_content_$c.json');

  static Future<void> _fetchContent(String c) async {
    try {
      final p = await SharedPreferences.getInstance();
      final tagKey = '${storePrefix}i18n_content_etag_$c';
      final f = await _contentFile(c);
      final r = await http.get(
        Uri.parse('https://auth.talkverse.uk/art/script/hi/i18n_content/$c.json'),
        headers: {if (f.existsSync() && p.getString(tagKey) != null) 'If-None-Match': p.getString(tagKey)!},
      ).timeout(const Duration(seconds: 40));
      if (r.statusCode != 200) return;
      json.decode(utf8.decode(r.bodyBytes)); // 깨진 것은 쓰지 않는다
      await f.writeAsBytes(r.bodyBytes, flush: true);
      final tag = r.headers['etag'];
      if (tag != null) await p.setString(tagKey, tag);
      if (c == code || (c == 'en' && code != 'ko')) await _load0(fetch: false);
    } catch (_) {/* 없거나 끊기면 다음에 */}
  }

  static bool _content = false;
  static final _readingOnly = RegExp(r'''^[가-힣ㄱ-ㅎㅏ-ㅣ\s\d.,!?~…"'“”‘’()\-·/:]+$''');

  /// 화면에 그릴 글 — 번역하고, 번역 언어에서 한글만으로 된 글(한글 독음 등 번역이 없는 것)은 그리지 않는다.
  /// 뜻풀이 묶음을 받기 전에는 숨기지 않는다(빈 화면이 되지 않게).
  static String show(String ko) {
    final out = tr(ko);
    if (code != 'ko' && _content && out == ko && _hangul.hasMatch(ko) && _readingOnly.hasMatch(ko)) return '';
    return out;
  }

  /// 낱말 뜻(학습 자료)을 고른 화면 언어로 — 같은 한국어가 화면 문구에도 있으면 학습 자료 쪽 번역을 쓴다(uk 12-08 15:45).
  static String trWord(String ko) => code == 'ko' ? ko : (_c[ko] ?? tr(ko));

  /// 한국어 문장을 고른 화면 언어로. 표에 없으면 그대로.
  static String tr(String ko) {
    if (code == 'ko' || ko.isEmpty || !_hangul.hasMatch(ko)) return ko;
    final hit = _s[ko];
    if (hit != null) return hit;
    final m = _memo[ko];
    if (m != null) return m;
    var out = ko;
    final trimmed = ko.trim();
    final h2 = trimmed.length != ko.length ? _s[trimmed] : null;
    if (h2 != null) {
      out = ko.replaceFirst(trimmed, h2);
    } else {
      for (final (re, tpl) in _t) {
        final mm = re.firstMatch(ko);
        if (mm == null) continue;
        out = tpl.replaceAllMapped(RegExp('\u0001(\\d+)\u0002'), (x) => tr(mm.group(int.parse(x[1]!) + 1) ?? ''));
        break;
      }
    }
    if (_memo.length > 4000) _memo.clear();
    return _memo[ko] = out;
  }
}

extension UiLangString on String {
  /// 화면 언어로 옮긴 문장.
  String get tr => UiLang.tr(this);
}
