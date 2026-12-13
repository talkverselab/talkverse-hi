import 'package:flutter_test/flutter_test.dart';
import 'package:hindi_universe/services/speak_match.dart';

void main() {
  test('nukta and chandrabindu are folded', () {
    expect(SpeakMatch.pass('मुझे ज़रूर आना है', 'मुझे जरूर आना है'), isTrue);
    expect(SpeakMatch.pass('मैं हूँ', 'मैं हूं'), isTrue);
  });
  test('digits match number words', () {
    expect(SpeakMatch.pass('पाँच रुपये', '5 रुपये'), isTrue);
    expect(SpeakMatch.pass('मुझे दस मिनट दो', 'मुझे १० मिनट दो'), isTrue);
  });
  test('wrong words still fail', () {
    expect(SpeakMatch.pass('पाँच रुपये', 'छह रुपये'), isFalse);
  });
}
