
// ===== منيب: بطاقة «ساعدني» البسيطة للأصدقاء والتلاميذ =====
class MunibHelpCard extends StatelessWidget {
  const MunibHelpCard({Key? key}) : super(key: key);

  Widget _btn(String text, IconData icon, Color color, VoidCallback onTap) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 6),
      child: SizedBox(
        width: double.infinity,
        height: 58,
        child: ElevatedButton.icon(
          style: ElevatedButton.styleFrom(
            backgroundColor: color,
            foregroundColor: Colors.white,
            shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(14)),
            textStyle: const TextStyle(fontSize: 19, fontWeight: FontWeight.bold),
          ),
          onPressed: onTap,
          icon: Icon(icon, size: 26),
          label: Text(text),
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final m = gFFI.serverModel;
    const green = Color(0xFF1F7A5A);
    const gold = Color(0xFFB8913A);
    final children = <Widget>[
      Text(translate('munib_help_title'),
          style: const TextStyle(fontSize: 22, fontWeight: FontWeight.bold)),
      const SizedBox(height: 8),
    ];
    if (!m.isStart) {
      children.add(_btn(translate('munib_help_start'), Icons.play_arrow_rounded, green, () => m.toggleService()));
    } else {
      if (!m.inputOk) {
        children.add(_btn(translate('munib_help_input'), Icons.touch_app_rounded, gold, () => m.toggleInput()));
      }
      children.add(_btn(translate('munib_help_send'), Icons.send_rounded, green, () async {
        final id = m.serverId.text.replaceAll(RegExp(r'\s'), '');
        final pw = m.serverPasswd.text.trim();
        final msg = '${translate('munib_help_msg')}\n${translate('ID')}: $id\n${translate('Password')}: $pw';
        try {
          final ok = await launchUrl(Uri.parse('https://wa.me/?text=${Uri.encodeComponent(msg)}'),
              mode: LaunchMode.externalApplication);
          if (!ok) throw 'x';
        } catch (_) {
          await Clipboard.setData(ClipboardData(text: msg));
          showToast(translate('Copied'));
        }
      }));
      children.add(Padding(
          padding: const EdgeInsets.only(top: 6),
          child: Text(translate(m.inputOk ? 'munib_help_ready' : 'munib_help_ready_view'),
              textAlign: TextAlign.center, style: const TextStyle(fontSize: 15))));
    }
    return Card(
      margin: const EdgeInsets.fromLTRB(12, 12, 12, 4),
      shape: RoundedRectangleBorder(
          borderRadius: BorderRadius.circular(18), side: const BorderSide(color: gold, width: 1.5)),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: children),
      ),
    );
  }
}
