import 'ui_lang_select_screen.dart';
import 'package:flutter/material.dart' hide Text;
import '../core/tr_text.dart';

import 'about_screen.dart';
import '../embed.dart' show switchLanguage, appVersionLabel;

import '../core/theme.dart';
import '../services/content_sync.dart';
import '../services/ko_reading.dart';
import '../services/learner_prefs.dart';
import '../widgets/account_section.dart';
import '../widgets/spanish_decor.dart';
import '../core/l10n.dart';
import '../core/pane.dart';

class ProfileScreen extends StatelessWidget {
  const ProfileScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppColors.cal,
      appBar: AppBar(title: Text(tr('프로필'))),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Container(
            padding: const EdgeInsets.all(18),
            decoration: BoxDecoration(
              gradient: const LinearGradient(
                colors: [AppColors.rojoDeep, AppColors.rojo],
              ),
              borderRadius: BorderRadius.circular(10),
              border: Border.all(color: AppColors.gualda, width: 1.5),
            ),
            child: Row(
              children: [
                const TileBadge(text: 'HI', size: 60, color: AppColors.lusa),
                SizedBox(width: 14),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        tr('학습자'),
                        style: TextStyle(
                          color: AppColors.cal,
                          fontSize: 20,
                          fontWeight: FontWeight.w900,
                          letterSpacing: 2,
                        ),
                      ),
                      SizedBox(height: 4),
                      Text(
                        tr('힌디어유니버스'),
                        style: TextStyle(
                          color: AppColors.gualdaBright,
                          fontSize: 13,
                          fontWeight: FontWeight.w600,
                          letterSpacing: 2,
                        ),
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
          const SizedBox(height: 18),
          _SectionTitle(tr('계정')),
          const SizedBox(height: 8),
          const AccountSection(),
          const SizedBox(height: 16),
          // 학습자 프로필(일본어앱 learner_prefs) — 이름 → 회화의 {name} 자리, 성별 → 학습자 목소리
          _SectionTitle(tr('학습자')),
          const SizedBox(height: 8),
          AnimatedBuilder(
            animation: Listenable.merge([LearnerPrefs.name, LearnerPrefs.gender]),
            builder: (context, _) {
              final name = LearnerPrefs.name.value;
              final gender = LearnerPrefs.gender.value;
              return _SettingsGroup(items: [
                _SettingItem(
                    icon: Icons.badge_outlined,
                    title: tr('이름'),
                    subtitle: name.isNotEmpty ? trf('{0} — 회화 속 「나」로 나와요', [name]) : trf('없음 — 회화에서 「{0}」로 보여요', [LearnerPrefs.defaultName(hangul: UiLang.code == 'ko')]),
                    onTap: () => _editName(context)),
                _SettingItem(
                    icon: gender == 'female' ? Icons.face_3 : Icons.face,
                    title: tr('성별'),
                    subtitle: gender == 'female' ? tr('여성 — 탭하면 남성') : tr('남성 — 탭하면 여성'),
                    onTap: () => LearnerPrefs.setGender(gender == 'female' ? 'male' : 'female')),
              ]);
            },
          ),
          const SizedBox(height: 16),
          _SectionTitle(tr('설정')),
          const SizedBox(height: 8),
          ValueListenableBuilder<bool>(
            valueListenable: KoReadingPrefs.show,
            builder: (context, on, _) => _SettingsGroup(items: [
              if (switchLanguage != null)
                _SettingItem(icon: Icons.swap_horiz, title: tr('다른 언어 배우기'), subtitle: tr('Talkverse 의 다른 언어로 이동'), onTap: switchLanguage!),
              _SettingItem(
                  icon: Icons.language,
                  title: tr('언어 / Language'),
                  subtitle: '${UiLang.nameOf(UiLang.code)} — ${tr('탭해서 변경')}',
                  onTap: () => Navigator.of(context, rootNavigator: true).push(MaterialPageRoute<void>(builder: (_) => const UiLangSelectScreen()))),
              _SettingItem(
                  icon: Icons.text_fields,
                  title: tr('한글독음'),
                  subtitle: on ? tr('표시 — 탭하면 숨김') : tr('미표시(기본) — 힘들어도 보지 않고 익혀보세요'),
                  onTap: () => KoReadingToggleAction.toggle(context)),
            ]),
          ),
          const SizedBox(height: 10),
          // 그림 내려받기 — 첫 실행에서 「나중에」를 골랐거나 멈춘 것을 이어 받는다(12-25). 누르기 전에는 받지 않는다.
          ValueListenableBuilder<SyncProgress>(
            valueListenable: ContentSync.instance.progress,
            builder: (context, p, _) {
              final sync = ContentSync.instance;
              final (n, mb) = sync.remaining;
              final checking = p.phase == 'idle' || p.phase == 'manifest';
              final (String sub, VoidCallback tap) = switch (p) {
                _ when checking => (tr('그림 목록을 확인하는 중'), () {}),
                _ when p.phase == 'offline' => (tr('그림 목록을 받지 못했어요 — 탭하면 다시 확인'), () => sync.recheck().ignore()),
                _ when p.running => (trf('받는 중 {0} / {1} — 탭하면 멈춤', [p.done, p.total]), () => sync.later().ignore()),
                _ when n > 0 => (trf('그림 {0}장 · 약 {1}MB — 탭하면 받기(와이파이 권장)', [n, mb]), () => sync.download().ignore()),
                _ => (tr('그림을 모두 받았어요'), () {}),
              };
              return _SettingsGroup(items: [_SettingItem(icon: Icons.download_outlined, title: tr('그림 내려받기'), subtitle: sub, onTap: tap)]);
            },
          ),
          const SizedBox(height: 16),
          _SectionTitle(tr('정보')),
          const SizedBox(height: 8),
          _SettingsGroup(items: [
            _SettingItem(icon: Icons.menu_book_outlined, title: tr('앱 소개'), subtitle: tr('절벽구간 — 이 앱이 단어를 나누는 기준'), onTap: () => openPane(context, (_) => const AboutScreen())),
            _SettingItem(icon: Icons.info_outline, title: tr('앱 버전'), subtitle: appVersionLabel),
            _SettingItem(icon: Icons.copyright, title: tr('저작권'), subtitle: tr('힌디어유니버스 · 2026')),
            _SettingItem(icon: Icons.article_outlined, title: tr('라이선스'), subtitle: tr('오픈소스·그림 자료'), onTap: () => showLicensePage(context: context, applicationName: tr('힌디어유니버스'))),
          ]),
          const SizedBox(height: 20),
          const BandDivider(),
          const SizedBox(height: 12),
          const Center(child: SolMark(size: 28)),
          const SizedBox(height: 6),
          Center(
            child: Text(
              'Vidyā hī dhan hai',
              style: TextStyle(
                color: AppColors.tintaLight,
                fontSize: 11,
                letterSpacing: 3,
              ),
            ),
          ),
          const SizedBox(height: 32),
        ],
      ),
    );
  }
}

Future<void> _editName(BuildContext context) async {
  final c = TextEditingController(text: LearnerPrefs.name.value);
  final v = await showDialog<String>(
    context: context,
    builder: (ctx) => AlertDialog(
      title: Text(tr('이름')),
      content: TextField(controller: c, autofocus: true, decoration: InputDecoration(hintText: tr('회화에서 불릴 이름'))),
      actions: [
        TextButton(onPressed: () => Navigator.pop(ctx), child: Text(tr('취소'))),
        TextButton(onPressed: () => Navigator.pop(ctx, c.text), child: Text(tr('저장'))),
      ],
    ),
  );
  if (v != null) await LearnerPrefs.setName(v);
}

class _SectionTitle extends StatelessWidget {
  final String text;
  const _SectionTitle(this.text);

  @override
  Widget build(BuildContext context) {
    return Text(
      text,
      style: const TextStyle(
        fontWeight: FontWeight.w800,
        fontSize: 15,
        color: AppColors.tinta,
        letterSpacing: 2,
      ),
    );
  }
}

class _SettingsGroup extends StatelessWidget {
  final List<_SettingItem> items;
  const _SettingsGroup({required this.items});

  @override
  Widget build(BuildContext context) {
    return Container(
      decoration: BoxDecoration(
        color: AppColors.cal,
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: AppColors.gualda.withValues(alpha: 0.5)),
      ),
      // ListTile 은 가장 가까운 Material 에 물결을 그린다 — 색 있는 상자 바로 안에 투명 Material(디버그 단언 방지)
      child: Material(
        type: MaterialType.transparency,
        child: Column(
        children: [
          for (var i = 0; i < items.length; i++) ...[
            ListTile(
              onTap: items[i].onTap,
              leading: Container(
                width: 32,
                height: 32,
                decoration: BoxDecoration(
                  color: AppColors.rojo.withValues(alpha: 0.1),
                  borderRadius: BorderRadius.circular(6),
                  border: Border.all(color: AppColors.rojo, width: 0.8),
                ),
                child: Icon(items[i].icon, color: AppColors.rojo, size: 18),
              ),
              title: Text(items[i].title,
                  style: const TextStyle(fontWeight: FontWeight.w700, color: AppColors.tinta)),
              subtitle: Text(items[i].subtitle,
                  style: const TextStyle(color: AppColors.tintaLight, fontSize: 11)),
              trailing: const Icon(Icons.chevron_right, color: AppColors.rojo, size: 18),
            ),
            if (i < items.length - 1)
              Container(height: 0.5, color: AppColors.gualda.withValues(alpha: 0.3)),
          ],
        ],
      ),
      ),
    );
  }
}

class _SettingItem {
  final IconData icon;
  final String title;
  final String subtitle;
  final VoidCallback? onTap;
  _SettingItem({required this.icon, required this.title, required this.subtitle, this.onTap});
}
