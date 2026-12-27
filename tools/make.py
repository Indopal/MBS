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
# أبواب الدخول الثلاثة (اعتمدها 27/12/2026): في التطبيق التجريبي وحده حتى يأذن بنقلها. الباب يغيّر العرض فقط، وما يراه الحساب يقرره الخادم
_SVG = lambda d: '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">' + d + '</svg>'
_ICONS = {'team': _SVG('<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v2M3 12h18"/>'),
          'investor': _SVG('<path d="M3 17l5-5 4 4 8-9"/><path d="M15 7h5v5"/><path d="M3 21h18"/>'),
          'trader': _SVG('<path d="M21 8l-9-5-9 5v8l9 5 9-5V8z"/><path d="M3 8l9 5 9-5M12 13v8"/>')}
_NAMES = {'team': 'فريق العمل', 'investor': 'شريك أو مستثمر', 'trader': 'تاجر جملة'}
def _door(k): return '<button type="button" class="door d-' + k + '" data-door="' + k + '"><span class="ic">' + _ICONS[k] + '</span><b>' + _NAMES[k] + '</b><i>‹</i></button>'
DOORS_CSS = """
.door{display:flex;align-items:center;gap:14px;width:100%;margin-top:12px;padding:16px 14px;background:#fff;color:#0f172a;border:1px solid #e5e7eb;border-radius:18px;text-align:right;box-shadow:0 2px 8px rgba(15,23,42,.05)}
.door b{flex:1;font-size:17px}.door i{font-style:normal;font-size:24px;color:#94a3b8}
.ic{width:48px;height:48px;border-radius:14px;display:inline-flex;align-items:center;justify-content:center;flex:none}
.d-team .ic{background:#e0e7ff;color:#3730a3}.d-investor .ic{background:#dcfce7;color:#166534}.d-trader .ic{background:#fce7f3;color:#be185d}
#dHead{display:none;margin-bottom:8px}#dHead h2{margin:10px 0 0;font-size:20px}
#dBack{display:none;width:auto;margin:0 0 6px;padding:4px 0;background:none;color:#64748b;font-size:14px;float:right}
.box[data-door="team"] #bIn{background:#3730a3}.box[data-door="investor"] #bIn{background:#166534}
.box[data-door]>img,.box[data-door]>h1,.box[data-door]>.co{display:none}
a.go{display:block;padding:14px;border-radius:12px;background:#be185d;color:#fff;text-decoration:none;font-weight:700;font-size:17px}
.ask{color:#94a3b8;font-size:13px;margin:16px 0 0}
.box[data-door]>p{margin-bottom:6px!important}
"""
DOORS = {**JOIN,
 '__JOINBTN__': '    <div id="regW"><p class="ask">ليس لك حساب؟</p><button type="button" class="sec" id="bJoin">طلب تسجيل مستثمر</button></div>\n',
 '__JOINFORM__': '<div id="fDoors" style="display:none">' + _door('team') + _door('investor') + _door('trader') + '</div>\n'
   + '  <div id="fTrader" style="display:none"><a id="aTrader" class="go" target="_blank" rel="noopener" style="display:none">دخول صفحة التجار</a><p class="ask">تاجر جديد؟</p><button type="button" class="sec" id="bJoinT">طلب تسجيل تاجر</button></div>\n  '
   + JOIN['__JOINFORM__'].replace('<label>أنا</label><select id="jnKind" style="', '<select id="jnKind" style="display:none;'),
 '__JOINJS__': JOIN['__JOINJS__'].split("$('bJoin').onclick")[0]
   + "var DOOR = '', DOORN = " + json.dumps(_NAMES, ensure_ascii=False) + ", DOORI = " + json.dumps(_ICONS) + ";\n"
   + r"""function part(id) { ['fDoors', 'fLogin', 'fTrader', 'fJoin', 'fSetup'].forEach(function (x) { $(x).style.display = x === id ? 'block' : 'none'; }); $('msg').textContent = ''; }
function openDoor(k) {
  DOOR = DOORN[k] ? k : ''; var box = $('box'); if (DOOR) box.setAttribute('data-door', DOOR); else box.removeAttribute('data-door');
  $('dBack').style.display = $('dHead').style.display = DOOR ? 'block' : 'none';
  if (DOOR) $('dHead').innerHTML = '<span class="d-' + DOOR + '"><span class="ic">' + DOORI[DOOR] + '</span></span><h2>' + DOORN[DOOR] + '</h2>';
  $('regW').style.display = DOOR === 'investor' ? 'block' : 'none';
  part(!DOOR ? 'fDoors' : DOOR === 'trader' ? 'fTrader' : 'fLogin');
}
(function () {
  var b = document.createElement('button'); b.type = 'button'; b.id = 'dBack'; b.textContent = '→ الأبواب'; var h = document.createElement('div'); h.id = 'dHead';
  $('box').insertBefore(h, $('box').firstChild); $('box').insertBefore(b, h); h.style.clear = 'both';
  b.onclick = function () { openDoor(''); };
  [].forEach.call(document.querySelectorAll('.door'), function (d) { d.onclick = function () { localStorage.setItem('mbs_door', d.getAttribute('data-door')); openDoor(d.getAttribute('data-door')); }; });
  var hint = document.querySelector('#fLogin .hint'); if (hint) hint.style.display = 'none';
})();
// شاشة الدخول تبدأ بالأبواب. ومن انتهت جلسته يعود إلى بابه مع سبب الخروج
var baseLogin = showLogin;
showLogin = function (m) { baseLogin(m); openDoor(m ? localStorage.getItem('mbs_door') || 'team' : ''); $('msg').textContent = m || ''; };
function joinOpen(on) { if (on) part('fJoin'); else openDoor(DOOR); }
function joinAsk(kind) { $('jnKind').value = kind; joinOpen(true); }
$('bJoin').onclick = function () { joinAsk('investor'); }; $('bJoinT').onclick = function () { joinAsk('trader'); }; $('bJoinBack').onclick = function () { joinOpen(false); }; $('bJoinSend').onclick = joinSend;
$('bBack').addEventListener('click', function () { setTimeout(function () { openDoor(localStorage.getItem('mbs_door') || 'team'); }, 0); });
"""
   + "// صفحة التجار تظهر في بابها فقط حين تكون مفتوحة\nrpc({ fn: 'doors' })" + JOIN['__JOINJS__'].split("rpc({ fn: 'doors' })")[1],
}
for a in apps:
    if len(sys.argv) > 1 and a['dir'] not in sys.argv[1:]: continue
    out = R / a['dir']; (out / 'icons').mkdir(parents=True, exist_ok=True)
    t = a.get('test', False)
    page = tpl
    for k, v in (DOORS if t else JOIN).items(): page = page.replace(k, v)
    if t:
        for a_, b_ in [('</style>', DOORS_CSS + '</style>'), ('post(bodyFor(k, a)).then(', "if (k === 'authLogout') { var again = function () { location.reload(); }; post(bodyFor(k, a)).then(again, again); return; } post(bodyFor(k, a)).then(")]:
            assert a_ in page, a_; page = page.replace(a_, b_, 1)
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
