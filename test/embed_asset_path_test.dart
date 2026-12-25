import 'dart:io';

import 'package:flutter_test/flutter_test.dart';

/// 통합 앱에서는 자료가 packages/hindi_universe/ 아래에 있다 — assetPath(...) 를 빼먹으면 단독 앱은 멀쩡하고 통합 앱에서만 빈다(12-25).
void main() {
  test('그림·자료를 읽는 곳은 모두 assetPath 를 거친다', () {
    final bare = RegExp(r'''(Image\.asset|AssetImage|rootBundle\.load\w*)\((?!\s*assetPath\()''');
    final bad = [
      for (final f in Directory('lib').listSync(recursive: true).whereType<File>().where((f) => f.path.endsWith('.dart')))
        for (final m in bare.allMatches(f.readAsStringSync())) '${f.path}: ${m[0]}',
    ];
    expect(bad, isEmpty);
  });
}
