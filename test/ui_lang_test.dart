import 'package:flutter_test/flutter_test.dart';
import 'package:hindi_universe/core/l10n.dart';

void main() {
  test('한국어일 때는 그대로', () {
    expect(UiLang.tr('저장'), '저장');
    expect(tr('저장'), '저장');
    expect(trf('{0}턴', [8]), '8턴');
  });
  test('한글이 없으면 그대로', () {
    expect('नमस्ते'.tr, 'नमस्ते');
  });
  test('화면 언어 29개(12-13 8개 더함) — 가르치는 말(힌디어)은 없고 베트남어가 있다, 아랍어·페르시아어만 RTL', () {
    final codes = [for (final l in UiLang.langs) l.$1];
    expect(codes.length, 29);
    expect(codes.toSet().length, 29);
    expect(codes.contains('hi'), isFalse);
    expect(codes.contains('vi'), isTrue);
    expect(codes.first, 'ko');
    expect(codes.sublist(21), ['zh-Hans', 'ru', 'tr', 'pl', 'hu', 'el', 'ar', 'fa']);
    expect(codes.where(UiLang.isRtl).toList(), ['ar', 'fa']);
    UiLang.code = 'ar';
    expect(UiLang.rtl, isTrue);
    expect(UiLang.arrowFwd, '←');
    UiLang.code = 'ko';
    expect(UiLang.rtl, isFalse);
    expect(UiLang.arrowFwd, '→');
  });
}
