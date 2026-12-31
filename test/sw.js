// يخزّن ملفات التطبيق والمكتبات (الخط والأيقونات والباركود والفواتير) ليفتح بسرعة وبدون اتصال. البيانات لا تمر من هنا.
var C = 'mbs-test-v5', FILES = ['./', 'index.html', 'manifest.webmanifest', 'icons/icon-192.png?v=95a91c0289', 'icons/icon-512.png?v=627f86d0f8', 'icons/maskable-512.png?v=df03972669', 'icons/apple-touch-icon.png?v=a90cf210f5', 'icons/logo.png'];
// مكتبات خارجية بأرقام إصدار ثابتة. تُحفظ مرة واحدة ويتشاركها التطبيقان، وتعذر تنزيلها لا يمنع التثبيت
var L = 'mbs-libs-v1', LIBS = ['https://indopal.github.io/MBS/libs/tajawal/tajawal.css', 'https://indopal.github.io/MBS/libs/font-awesome-6.4.0/css/all.min.css', 'https://indopal.github.io/MBS/libs/jsbarcode-3.11.5/JsBarcode.all.min.js', 'https://indopal.github.io/MBS/libs/html5-qrcode-2.3.8/html5-qrcode.min.js', 'https://indopal.github.io/MBS/libs/chartjs-4.4.1/chart.umd.js', 'https://indopal.github.io/MBS/libs/html2canvas-1.4.1/html2canvas.min.js', 'https://indopal.github.io/MBS/libs/jspdf-2.5.1/jspdf.umd.min.js', 'https://indopal.github.io/MBS/libs/qrcode-generator-1.4.4/qrcode.js'];
var LIB_HOST = /^https:\/\/(fonts\.(googleapis|gstatic)\.com|cdnjs\.cloudflare\.com|cdn\.jsdelivr\.net|unpkg\.com)\/|^https:\/\/indopal\.github\.io\/MBS\/libs\//;
function lib(url) {
  return caches.open(L).then(function (c) {
    return c.match(url).then(function (m) { return m || fetch(url, { mode: 'cors', credentials: 'omit' }).then(function (r) { if (!r.ok) return r; var cp = r.clone(); return c.put(url, cp).catch(function () {}).then(function () { return r; }); }); });
  });
}
function libs() {
  return Promise.all(LIBS.map(function (u) {
    return lib(u).then(function (r) { return /css/.test(u) && r.ok ? r.text() : ''; }).then(function (t) { return Promise.all((t.match(/url\([^)]+\.woff2[^)]*\)/g) || []).map(function (x) { return lib(new URL(x.slice(4, -1).replace(/["']/g, ''), u).href); })); }).catch(function () {});
  }));
}
self.addEventListener('install', function (e) { e.waitUntil(caches.open(C).then(function (c) { return c.addAll(FILES.map(function (f) { return new Request(f, { cache: 'reload' }); })); })); self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(caches.keys().then(function (k) { return Promise.all(k.filter(function (x) { return x !== C && x.indexOf(C.replace(/v\d+$/, '')) === 0; }).map(function (x) { return caches.delete(x); })); })); self.clients.claim(); libs(); });
self.addEventListener('fetch', function (e) {
  var u = new URL(e.request.url); if (e.request.method === 'GET' && LIB_HOST.test(u.href)) { e.respondWith(lib(u.href).catch(function () { return fetch(e.request); })); return; }
  if (u.origin !== location.origin) return;
  if (/\/version\.json$/.test(u.pathname)) return;
  // ملف التعريف (الاسم والأيقونة) من الشبكة أولًا، حتى يرى الهاتف الأيقونة الجديدة من أول فتح
  if (/\.webmanifest$/.test(u.pathname)) { e.respondWith(fetch(e.request, { cache: 'no-cache' }).then(function (r) { if (r.ok) { var cp = r.clone(); caches.open(C).then(function (c) { c.put(e.request, cp); }); } return r; }).catch(function () { return caches.match(e.request); })); return; }
  // الصفحة نفسها تُسأل عنها دائمًا، وإلا بقيت النسخة القديمة 10 دقائق بعد كل تحديث
  var nav = e.request.mode === 'navigate', net = (nav ? fetch(e.request.url, { cache: 'no-cache' }).then(function (r) { return r.redirected ? Response.redirect(r.url) : r; }) : fetch(e.request)).then(function (r) { if (!r.ok) return r; var cp = r.clone(); caches.open(C).then(function (c) { c.put(e.request, cp); }); return r; });
  // اتصال ضعيف: لا ننتظر الصفحة أكثر من 3.5 ثانية، ونفتح النسخة المحفوظة
  var slow = nav ? new Promise(function (ok) { setTimeout(function () { caches.open(C).then(function (c) { return c.match(e.request).then(function (m) { return m || c.match('index.html'); }); }).then(function (m) { if (m) ok(m); }); }, 3500); }) : null;
  // الأيقونات من النسخة المحفوظة فورًا، وتُحدَّث في الخلفية. رابط كل أيقونة يحمل بصمتها فيتغير معها
  if (!nav) { net.catch(function () {}); e.respondWith(caches.open(C).then(function (c) { return c.match(e.request); }).then(function (m) { return m || net; })); return; }
  e.respondWith((slow ? Promise.race([net, slow]) : net).catch(function () { return caches.match(e.request).then(function (m) { return m || caches.match('index.html'); }); }));
});

// إشعارات الهاتف: تصل نبضة فارغة، فيقرأ التطبيق النص من المنظومة مباشرة برمز هذا الجهاز. ويظهر إشعار عام إن تعذر الاتصال.
var API = 'https://script.google.com/macros/s/AKfycbx9a8b2WNmDwMn5KhzNRq85aHZqIf9ZvYxQhEfqwfoZnbR58pFIJgIJukJlN_Zpt7t8zg/exec', NS = 'test:';
function pushTok() {
  return new Promise(function (ok) {
    var r = indexedDB.open('mbs-push', 1); r.onupgradeneeded = function () { r.result.createObjectStore('k'); }; r.onerror = function () { ok(''); };
    r.onsuccess = function () { var g = r.result.transaction('k').objectStore('k').get(NS); g.onsuccess = function () { r.result.close(); ok(g.result || ''); }; g.onerror = function () { r.result.close(); ok(''); }; };
  });
}
function pushList() {
  var late = new Promise(function (ok) { setTimeout(function () { ok([]); }, 15000); });
  var get = pushTok().then(function (t) { return t ? fetch(API, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify({ fn: 'pushPeek', args: [t] }), redirect: 'follow' }).then(function (r) { return r.json(); }).then(function (r) { return (r && r.success && r.data && r.data.list) || []; }) : []; }).catch(function () { return []; });
  return Promise.race([get, late]);
}
function mine() {
  var s = self.registration.scope;
  return self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (l) { return l.filter(function (c) { return c.url.indexOf(s) === 0 && c.url.indexOf(s + 'test/') !== 0; }); });
}
function got() { try { var r = indexedDB.open('mbs-push', 1); r.onupgradeneeded = function () { r.result.createObjectStore('k'); }; r.onsuccess = function () { var x = r.result.transaction('k', 'readwrite'); x.objectStore('k').put(Date.now(), NS + 'last'); x.oncomplete = function () { r.result.close(); }; }; } catch (e) {} }
self.addEventListener('push', function (e) {
  // النص يصل مشفّرًا مع الإشعار. والنبضة الفارغة (جهاز سجّل قبل ذلك) تقرأ النص من المنظومة
  var d = null; try { d = e.data && e.data.json().notification; } catch (x) {}
  e.waitUntil((d && d.title ? Promise.resolve([{ id: d.tag, title: d.title, body: d.body }]) : pushList()).then(function (l) {
    if (!l.length) l = [{ id: 'new', title: 'MBS', body: 'لديك إشعار جديد في المنظومة' }];
    return Promise.all(l.map(function (x) { return self.registration.showNotification(x.title, { body: x.body, tag: x.id, icon: 'icons/icon-192.png?v=95a91c0289', dir: 'rtl', lang: 'ar' }); })).then(function () {
      got(); if (self.navigator.setAppBadge) self.navigator.setAppBadge(l.length).catch(function () {});
      return mine().then(function (cs) { cs.forEach(function (c) { c.postMessage({ mbs: 'new' }); }); }).catch(function () {});
    });
  }));
});
self.addEventListener('notificationclick', function (e) {
  e.notification.close();
  e.waitUntil(mine().then(function (cs) { if (!cs.length) return self.clients.openWindow('./#bell'); cs[0].postMessage({ mbs: 'bell' }); return cs[0].focus(); }));
});
