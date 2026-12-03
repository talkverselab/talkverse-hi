import 'package:flutter/material.dart' hide Text;
import '../core/tr_text.dart';

import '../core/l10n.dart';
import '../core/theme.dart';
import '../data/account.dart';
import '../data/usage_pages.dart';
import 'legal_links.dart';

/// 이용권 사는 화면의 한 줄(사용자 확정 2026-11-28 — 앱 안 결제 환불은 스토어가 정하므로 30% 문구를 쓰지 않는다).
class PaywallUsageNotice extends StatelessWidget {
  const PaywallUsageNotice({super.key});
  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.only(top: 6),
        child: Text(tr('환불 심사 때 이용 기록이 스토어에 제공될 수 있습니다.'),
            textAlign: TextAlign.center, style: const TextStyle(fontSize: 11, color: AppColors.tintaLight, height: 1.4)),
      );
}

/// 「내 정보」 열람률 — 로그인했을 때만(서버 집계: 유료 화면 중 연 수 / 전체)과 환불 기준 한 줄·링크.
class UsageRateTile extends StatefulWidget {
  const UsageRateTile({super.key});
  @override
  State<UsageRateTile> createState() => _UsageRateTileState();
}

class _UsageRateTileState extends State<UsageRateTile> {
  late final Future<UsageSummary?> _f = UsageSummary.fetch();

  @override
  Widget build(BuildContext context) => ValueListenableBuilder<Map<String, dynamic>?>(
        valueListenable: Account.user,
        builder: (context, u, _) => u == null
            ? const SizedBox.shrink()
            : FutureBuilder<UsageSummary?>(
                future: _f,
                builder: (context, s) {
                  final v = s.data;
                  return Column(children: [
                    ListTile(
                      leading: const Icon(Icons.visibility_outlined, color: AppColors.gualdaDeep),
                      title: Text(tr('유료 화면 열람률')),
                      subtitle: Text(
                          v != null
                              ? trf('{0} / {1}개 화면 · {2}%', [v.viewed, v.total, v.pct])
                              : s.connectionState == ConnectionState.done
                                  ? tr('아직 집계가 없습니다')
                                  : tr('확인 중…'),
                          style: const TextStyle(fontSize: 12)),
                    ),
                    Padding(
                      padding: const EdgeInsets.fromLTRB(12, 0, 12, 6),
                      child: Wrap(alignment: WrapAlignment.center, crossAxisAlignment: WrapCrossAlignment.center, children: [
                        Text(trf('유료 화면의 {0}% 이상을 열람하면 환불되지 않습니다.', [v?.cutPct ?? RefundRule.defaultPct]),
                            style: const TextStyle(fontSize: 11.5, color: AppColors.tintaLight, height: 1.4)),
                        TextButton(
                          onPressed: () => Legal.open(RefundRule.url),
                          child: Text(tr('환불 규정'), style: const TextStyle(fontSize: 12, color: AppColors.rojo, fontWeight: FontWeight.w700, decoration: TextDecoration.underline)),
                        ),
                      ]),
                    ),
                  ]);
                },
              ),
      );
}
