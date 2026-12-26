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
# التسجيل الجديد والدخول بالجوال: في التطبيقين منذ انتقل الإصدار 3.18.0 إلى الملف الرسمي
JOIN = {'__IDLABEL__': 'البريد الإلكتروني أو رقم الجوال', '__IDTYPE__': 'text', '__IDWORD__': 'بريدك أو جوالك', '__JOINBTN__': '    <button type="button" class="sec" id="bJoin">تسجيل جديد: تاجر جملة أو مستثمر</button>\n    <a id="aTrader" target="_blank" rel="noopener" style="display:none;text-align:center;margin-top:10px;padding:12px;border:1px solid #e5e7eb;border-radius:12px;text-decoration:none;color:inherit;font-weight:700">أنا تاجر جملة</a>\n', '__JOINFORM__': '<div id="fJoin" style="display:none">\n    <label>أنا</label><select id="jnKind" style="width:100%;padding:13px;border:1px solid #e5e7eb;border-radius:12px;font-size:16px;background:#f8fafc"><option value="trader">تاجر جملة</option><option value="investor">مستثمر</option></select>\n    <label>الاسم</label><input id="jnName" maxlength="60">\n    <label>رقم الجوال</label><input id="jnPhone" type="tel" dir="ltr" maxlength="20">\n    <label>البريد (يكفي الجوال أو البريد)</label><input id="jnEmail" type="email" dir="ltr" maxlength="80">\n    <label>المدينة</label><input id="jnCity" maxlength="60">\n    <label>ملاحظة</label><input id="jnNote" maxlength="200">\n    <button id="bJoinSend">إرسال الطلب</button><button type="button" class="sec" id="bJoinBack">رجوع</button>\n  </div>\n  ', '__JOINJS__': "function joinOpen(on) { $('fLogin').style.display = on ? 'none' : 'block'; $('fJoin').style.display = on ? 'block' : 'none'; $('msg').textContent = ''; }\nfunction joinSend() {\n  var d = {}; ['Kind', 'Name', 'Phone', 'Email', 'City', 'Note'].forEach(function (k) { d[k.toLowerCase()] = $('jn' + k).value; });\n  $('bJoinSend').disabled = true;\n  rpc({ fn: 'joinReq', args: [d] }).then(function (r) {\n    $('bJoinSend').disabled = false;\n    if (!r || !r.ok) { $('msg').textContent = (r && r.message) || 'تعذر الإرسال'; return; }\n    ['Name', 'Phone', 'Email', 'City', 'Note'].forEach(function (k) { $('jn' + k).value = ''; });\n    joinOpen(false); $('msg').textContent = 'وصلنا طلبك. بعد المراجعة نرسل لك طريقة الدخول.';\n  }, function (err) { $('bJoinSend').disabled = false; $('msg').textContent = netMsg(err); });\n}\n$('bJoin').onclick = function () { joinOpen(true); }; $('bJoinBack').onclick = function () { joinOpen(false); }; $('bJoinSend').onclick = joinSend;\n// باب التاجر يظهر فقط حين تكون صفحته مفتوحة\nrpc({ fn: 'doors' }).then(function (r) { var u = r && r.success && r.data && r.data.trader; if (u && /^https:\\/\\/script\\.google\\.com\\//.test(u)) { $('aTrader').href = u; $('aTrader').style.display = 'block'; } }, function () {});\n"}
for a in apps:
    if len(sys.argv) > 1 and a['dir'] not in sys.argv[1:]: continue
    out = R / a['dir']; (out / 'icons').mkdir(parents=True, exist_ok=True)
    t = a.get('test', False)
    page = tpl
    for k, v in JOIN.items(): page = page.replace(k, v)
    html = (page.replace('__API__', a['api']).replace('__NS__', a['ns']).replace('__TITLE__', a['title'])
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
