#!/usr/bin/env python3
"""اللغات في «منيب للتحكم عن بعد»: العربية افتراضيًّا، ثم البشتو ثم الدرية ثم الإنجليزية،
مع ترجمة بشتو كاملة (lang/ps_*.py)، واتجاه الواجهة من اليمين إلى اليسار في اللغات الثلاث."""
import os, re, glob, importlib.util
R = os.getcwd(); H = os.path.dirname(os.path.abspath(__file__))
NAME = {'ar': 'منيب للتحكم عن بعد', 'ps': 'منیب د لرې کنټرول', 'fa': 'منیب برای کنترول از دور'}
def rd(p): return open(os.path.join(R, p), encoding='utf-8').read()
def wr(p, s): open(os.path.join(R, p), 'w', encoding='utf-8').write(s)
def must(s, a, b, what):
    if a not in s: raise SystemExit('lang_patch: not found: ' + what)
    return s.replace(a, b, 1)
PAIR = re.compile(r'\(\s*"((?:[^"\\]|\\.)*)"\s*,\s*"((?:[^"\\]|\\.)*)"\s*\)')
def esc(t): return t.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
# ١) ملف البشتو
P = {}
for f in sorted(glob.glob(os.path.join(H, 'lang', 'ps_*.py'))):
    sp = importlib.util.spec_from_file_location('m', f); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); P.update(m.P)
keys = [k for k, _ in PAIR.findall(rd('src/lang/template.rs'))]
rows = []
for i, k in enumerate(keys):
    v = P.get(i, '')
    rows.append('        ("%s", "%s"),' % (k, esc(v)))
print('ps keys', len(keys), 'translated', sum(1 for i in range(len(keys)) if P.get(i)))
wr('src/lang/ps.rs', 'lazy_static::lazy_static! {\npub static ref T: std::collections::HashMap<&\'static str, &\'static str> =\n    [\n' + '\n'.join(rows) + '\n    ].iter().cloned().collect();\n}\n')
# ٢) اسم البرنامج بلغة الواجهة بدل RustDesk، وتصحيحات في العربية
FIX_AR = {'Home': 'الرئيسية', 'Connection Error': 'خطأ في الاتصال', 'Block user input': 'حجب إدخال المستخدم', 'Download new version': 'تنزيل نسخة جديدة',
  'One-Finger Tap': 'لمسة بإصبع واحد', 'Three-Finger vertically': 'ثلاث أصابع عموديًّا', 'Confirm before closing multiple tabs': 'التأكيد قبل إغلاق عدة ألسنة',
  'Local keyboard type': 'نوع لوحة المفاتيح المحلية', 'Select local keyboard type': 'اختر نوع لوحة المفاتيح المحلية', 'Insert Ctrl + Alt + Del': 'إرسال Ctrl + Alt + Del',
  'Dismiss': 'تجاهل', 'Enable remote restart': 'تفعيل إعادة التشغيل عن بعد', 'Slogan_tip': 'صُنع بإتقان ليخدم الإخوة!', 'Home Page': 'الرئيسية'}
for code in ('ar', 'fa'):
    p = 'src/lang/%s.rs' % code; s = rd(p)
    def f(m):
        k, v = m.group(1), m.group(2)
        if code == 'ar' and k in FIX_AR: v = esc(FIX_AR[k])
        if 'Server Pro' not in v and k != 'powered_by_me' and 'Powered by' not in k:
            v = v.replace('RustDesk', NAME[code])
        return '("%s", "%s")' % (k, v)
    wr(p, PAIR.sub(f, s))
s = rd('src/lang/ps.rs')
s = PAIR.sub(lambda m: '("%s", "%s")' % (m.group(1), m.group(2) if 'Server Pro' in m.group(2) or 'Powered by' in m.group(1) else m.group(2).replace('RustDesk', NAME['ps'])), s)
wr('src/lang/ps.rs', s)
# ٣) lang.rs: الوحدة، والترتيب، والافتراضي العربية
s = rd('src/lang.rs')
s = must(s, 'mod ar;\n', 'mod ar;\nmod ps;\n', 'mod ar')
a = s.index('pub const LANGS: &[(&str, &str)] = &['); b = s.index('];', a)
body = s[a:b]
for code in ('ar', 'fa', 'en'):
    body = re.sub(r'\n\s*\("%s", "[^"]*"\),' % code, '', body)
body = body.replace('= &[', '= &[\n    ("ar", "العربية"),\n    ("ps", "پښتو"),\n    ("fa", "دری (فارسی)"),\n    ("en", "English"),', 1)
s = s[:a] + body + s[b:]
s = must(s, '"ar" => ar::T.deref(),', '"ar" => ar::T.deref(),\n        "ps" => ps::T.deref(),', 'match ar')
s = must(s, '&hbb_common::config::LocalConfig::get_option("lang"),',
         '&{ let s = hbb_common::config::LocalConfig::get_option("lang"); if s.is_empty() || s == "default" { "ar".to_owned() } else { s } },', 'get_option lang')
wr('src/lang.rs', s)
# ٤) Flutter: لغة الواجهة واتجاهها تتبع اختيار المستخدم (العربية افتراضيًّا)
s = rd('flutter/lib/common.dart')
s = must(s, "  Locale('ar'),\n", "  Locale('ar'),\n  Locale('ps'),\n", "Locale ar")
s += '''

// منيب: لغة الواجهة واتجاهها من إعداد اللغة، والعربية هي الافتراضية
Locale munibLocale() {
  var l = '';
  try {
    l = bind.mainGetLocalOption(key: kCommConfKeyLang);
  } catch (_) {}
  if (l.isEmpty || l == 'default') l = 'ar';
  if (l == 'zh-cn') return const Locale('zh', 'CN');
  if (l == 'zh-tw') return const Locale('zh', 'TW');
  return Locale(l.split('-').first);
}
'''
wr('flutter/lib/common.dart', s)
s = rd('flutter/lib/main.dart')
n = s.count('supportedLocales: supportedLocales,')
s = s.replace('supportedLocales: supportedLocales,', 'supportedLocales: supportedLocales,\n          locale: munibLocale(),')
wr('flutter/lib/main.dart', s); print('main.dart locales', n)
print('lang patch done')
