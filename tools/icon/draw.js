// يرسم أصول الأيقونة «ب» في هذا المجلد. يحتاج playwright وخط Tajawal: node tools/icon/draw.js <مجلد ملفات @fontsource/tajawal>
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const F = n => 'data:font/woff2;base64,' + fs.readFileSync(path.join(process.argv[2], n)).toString('base64');
const html = (mask, test) => `<!doctype html><meta charset="utf-8"><style>
@font-face{font-family:T;font-weight:800;src:url(${F('tajawal-latin-800-normal.woff2')});unicode-range:U+0-FF}
@font-face{font-family:T;font-weight:700;src:url(${F('tajawal-arabic-700-normal.woff2')});unicode-range:U+600-6FF}
*{margin:0;box-sizing:border-box}body{width:1024px;height:1024px;position:relative;font-family:T;background:linear-gradient(145deg,#1e3a5f,#0b1526);overflow:hidden}
.c{position:absolute;left:0;right:0;top:0;bottom:${test ? (mask ? 300 : 175) : 0}px;display:flex;flex-direction:column;align-items:center;justify-content:center;padding-top:${test && mask ? 110 : 20}px}
b{color:#fff;font-weight:800;font-size:${mask ? 310 : 365}px;line-height:1.05}u{display:block;width:${mask ? 320 : 380}px;height:${mask ? 36 : 43}px;border-radius:30px;background:#e0b04a;margin-top:26px}
em{position:absolute;left:0;right:0;bottom:0;height:${mask ? 300 : 175}px;background:#ea580c;color:#fff;font:700 ${mask ? 118 : 125}px/${mask ? 175 : 170}px T;text-align:center;direction:rtl}</style><div class="c"><b>MBS</b><u></u></div>${test ? '<em>تجربة</em>' : ''}`;
(async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1024, height: 1024 } });
  for (const m of [0, 1]) for (const t of [0, 1]) { await p.setContent(html(m, t)); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: path.join(__dirname, (m ? 'maskable' : 'icon') + (t ? '-test' : '') + '.png') }); }
  await b.close(); })();
