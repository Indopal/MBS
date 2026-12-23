#!/usr/bin/env python3
"""يبني تطبيقين من قالب واحد: الحقيقي في الجذر، والتجريبي في test/.
الروابط في tools/apps.json. الاستعمال: python3 tools/make.py لكليهما، أو python3 tools/make.py test لتجربة التعديل في التطبيق التجريبي وحده."""
import json, pathlib, shutil, sys
from PIL import Image, ImageDraw, ImageFont
R = pathlib.Path(__file__).resolve().parent.parent
apps = json.loads((R / 'tools' / 'apps.json').read_text())
tpl = (R / 'tools' / 'index.tpl.html').read_text(encoding='utf-8')
sw = (R / 'tools' / 'sw.tpl.js').read_text(encoding='utf-8')
logo = Image.open(R / 'tools' / 'logo.png').convert('RGBA')
FONT = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
def icon(size, pad, test):
    c = Image.new('RGBA', (size, size), (255, 255, 255, 255)); s = int(size * (1 - 2 * pad))
    l = logo.resize((s, s), Image.LANCZOS); c.paste(l, ((size - s) // 2, (size - s) // 2), l)
    if test:
        d = ImageDraw.Draw(c); h = int(size * .22); d.rectangle([0, size - h, size, size], fill=(234, 88, 12, 255))
        f = ImageFont.truetype(FONT, int(h * .62)); t = 'TEST'; w = d.textlength(t, font=f)
        d.text(((size - w) / 2, size - h + h * .14), t, font=f, fill='white')
    return c.convert('RGB')
for a in apps:
    if len(sys.argv) > 1 and a['dir'] not in sys.argv[1:]: continue
    out = R / a['dir']; (out / 'icons').mkdir(parents=True, exist_ok=True)
    t = a.get('test', False)
    html = (tpl.replace('__API__', a['api']).replace('__NS__', a['ns']).replace('__TITLE__', a['title'])
            .replace('__SHORT__', a['short']).replace('__H1__', a['title'])
            .replace('__BANNER__', '<p style="background:#ea580c;color:#fff;border-radius:10px;padding:6px;margin:6px 0 0;font-size:14px">نسخة تجربة — ما تدخله هنا لا يؤثر على المنظومة الحقيقية</p>' if t else ''))
    (out / 'index.html').write_text(html, encoding='utf-8')
    (out / 'sw.js').write_text(sw.replace('__CACHE__', a['cache']).replace('__API__', a['api']).replace('__NS__', a['ns']), encoding='utf-8')
    man = {"name": a['title'], "short_name": a['short'], "description": "منظومة الأعمال المتعددة — PT. Indo Pal Exchange", "lang": "ar", "dir": "rtl",
           "id": "./", "start_url": "./", "scope": "./", "display": "standalone", "orientation": "portrait",
           "background_color": "#ffffff", "theme_color": "#ea580c" if t else "#be185d",
           "icons": [{"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"}, {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
                     {"src": "icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}
    (out / 'manifest.webmanifest').write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding='utf-8')
    icon(192, .08, t).save(out / 'icons/icon-192.png'); icon(512, .08, t).save(out / 'icons/icon-512.png')
    icon(512, .2, t).save(out / 'icons/maskable-512.png'); icon(180, .1, t).save(out / 'icons/apple-touch-icon.png')
    icon(256, 0, False).save(out / 'icons/logo.png')
    print('built', a['dir'] or '/', a['api'][-14:])
