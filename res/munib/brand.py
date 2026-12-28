#!/usr/bin/env python3
"""تحويل RustDesk إلى «منيب للتحكم عن بعد»: الاسم، والأيقونات، ومعرّف تطبيق أندرويد.
يُشغَّل في سير البناء بعد جلب الشيفرة. تصميم: عبد الحسيب منيب الأفغاني
(RustDesk برنامج مفتوح المصدر برخصة AGPL-3.0، وهذا المستودع العام هو مصدر النسخة المعدّلة)."""
import os, re, glob, sys
from PIL import Image
R = os.getcwd()
H = os.path.join(R, 'res', 'munib')
APP = 'MunibTahakkum'                 # الاسم الداخلي (مجلد الإعدادات وعنوان النافذة): «منيب تحكّم» بحروف لاتينية
LABEL = 'منيب للتحكم عن بعد'          # الاسم الظاهر في أندرويد
def sub(path, a, b, need=True):
    p = os.path.join(R, path)
    if not os.path.exists(p):
        print('::warning::not found ' + path); return
    s = open(p, encoding='utf-8').read(); n = s.replace(a, b)
    if n == s and need: print('::warning::no change in ' + path + ' for ' + a[:40])
    open(p, 'w', encoding='utf-8').write(n)
sub('libs/hbb_common/src/config.rs', 'RwLock::new("RustDesk".to_owned())', 'RwLock::new("%s".to_owned())' % APP)
sub('flutter/android/app/src/main/AndroidManifest.xml', 'android:label="RustDesk"', 'android:label="%s"' % LABEL)
sub('flutter/android/app/src/main/res/values/strings.xml', '<string name="app_name">RustDesk</string>', '<string name="app_name">%s</string>' % LABEL)
sub('flutter/android/app/build.gradle', 'applicationId "com.carriez.flutter_hbb"', 'applicationId "com.abdulhasib.munibtahakkum"')
# الأيقونات
full = Image.open(os.path.join(H, 'icon.png')).convert('RGBA')
fg = Image.open(os.path.join(H, 'fg.png')).convert('RGBA')
def put(path, img, size=None):
    im = img.resize(size, Image.LANCZOS) if size else img
    if path.lower().endswith('.ico'):
        img.save(path, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    else:
        im.save(path)
    print('icon', os.path.relpath(path, R))
for p in glob.glob(os.path.join(R, 'res', '*.png')):
    n = os.path.basename(p)
    if n.startswith('mac-tray'): continue
    with Image.open(p) as o: sz = o.size
    put(p, full, sz)
for p in glob.glob(os.path.join(R, '**', '*.ico'), recursive=True):
    if '/target/' in p or 'node_modules' in p: continue
    if os.path.basename(p).lower() in ('icon.ico', 'app_icon.ico', 'tray-icon.ico'): put(p, full)
for p in glob.glob(os.path.join(R, 'flutter/android/app/src/main/res/mipmap-*/*.png')):
    n = os.path.basename(p)
    with Image.open(p) as o: sz = o.size
    if n == 'ic_launcher_foreground.png': put(p, fg, sz)
    elif n in ('ic_launcher.png', 'ic_launcher_round.png'): put(p, full, sz)
# لون خلفية الأيقونة التكيفية في أندرويد
for p in glob.glob(os.path.join(R, 'flutter/android/app/src/main/res/values*/*.xml')):
    s = open(p, encoding='utf-8').read()
    n = re.sub(r'(<color name="ic_launcher_background">)[^<]*(</color>)', r'\g<1>#1F5C4A\g<2>', s)
    if n != s: open(p, 'w', encoding='utf-8').write(n); print('color', os.path.relpath(p, R))
# الشعار داخل التطبيق
svg = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="22" fill="#1F5C4A"/><rect x="19" y="24" width="62" height="42" rx="5" fill="none" stroke="#E2C778" stroke-width="5"/><rect x="47" y="66" width="6" height="10" fill="#E2C778"/><rect x="33" y="75" width="34" height="5" rx="2.5" fill="#E2C778"/><text x="50" y="52" font-size="26" font-weight="bold" text-anchor="middle" fill="#E2C778" font-family="serif">M</text></svg>'''
for p in [os.path.join(R, 'flutter/assets/icon.svg'), os.path.join(R, 'res/logo.svg')]:
    if os.path.exists(p): open(p, 'w', encoding='utf-8').write(svg); print('svg', os.path.relpath(p, R))
exec(open(os.path.join(H, 'lang_patch.py'), encoding='utf-8').read(), {'__file__': os.path.join(H, 'lang_patch.py'), '__name__': 'lang_patch'})
print('branding done')
