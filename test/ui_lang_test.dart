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
  test('화면 언어 21개 — 가르치는 말(힌디어)은 없고 베트남어가 있다', () {
    final codes = [for (final l in UiLang.langs) l.$1];
    expect(codes.length, 21);
    expect(codes.contains('hi'), isFalse);
    expect(codes.contains('vi'), isTrue);
    expect(codes.first, 'ko');
  });
}
