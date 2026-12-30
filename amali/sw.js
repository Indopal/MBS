// يحفظ ملفات التطبيق والخط والأيقونات ليفتح دون اتصال. البيانات لا تمر من هنا.
var C = 'amali-v1', L = 'amali-libs-v1', FILES = ['./', 'index.html', 'manifest.webmanifest', 'icons/icon-192.png?v=bb7fa0ea32', 'icons/icon-512.png?v=5bdcd4c114', 'icons/apple-touch-icon.png?v=79c6a7ed1a'];
var LIBS = ['https://fonts.googleapis.com/css2?family=Tajawal:wght@400;500;700;800&display=swap', 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.1/css/all.min.css'];
var LIB_HOST = /^https:\/\/(fonts\.(googleapis|gstatic)\.com|cdnjs\.cloudflare\.com)\//;
function lib(url) {
  return caches.open(L).then(function (c) {
    return c.match(url).then(function (m) { return m || fetch(url, { mode: 'cors', credentials: 'omit' }).then(function (r) { if (r.ok) c.put(url, r.clone()); return r; }); });
  });
}
function libs() {
  return Promise.all(LIBS.map(function (u) {
    return lib(u).then(function (r) { return r.ok ? r.clone().text() : ''; }).then(function (t) { return Promise.all((t.match(/url\([^)]+\.woff2[^)]*\)/g) || []).map(function (x) { return lib(new URL(x.slice(4, -1).replace(/["']/g, ''), u).href); })); }).catch(function () {});
  }));
}
self.addEventListener('install', function (e) { e.waitUntil(caches.open(C).then(function (c) { return c.addAll(FILES.map(function (f) { return new Request(f, { cache: 'reload' }); })); }).then(libs)); self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(caches.keys().then(function (k) { return Promise.all(k.filter(function (x) { return x.indexOf('amali-v') === 0 && x !== C; }).map(function (x) { return caches.delete(x); })); })); self.clients.claim(); });
self.addEventListener('fetch', function (e) {
  if (e.request.method !== 'GET') return;
  var u = new URL(e.request.url);
  if (LIB_HOST.test(u.href)) { e.respondWith(lib(u.href).catch(function () { return fetch(e.request); })); return; }
  if (u.origin !== location.origin || /version\.json/.test(u.pathname)) return;
  var nav = e.request.mode === 'navigate';
  var net = fetch(nav ? new Request(e.request.url, { cache: 'no-cache' }) : e.request).then(function (r) { if (r.ok) { var cp = r.clone(); caches.open(C).then(function (c) { c.put(e.request, cp); }); } return r; });
  var saved = function () { return caches.open(C).then(function (c) { return c.match(e.request, { ignoreSearch: true }).then(function (m) { return m || (nav ? c.match('index.html') : undefined); }); }); };
  if (!nav) { net.catch(function () {}); e.respondWith(saved().then(function (m) { return m || net; })); return; }
  // اتصال ضعيف: لا ننتظر الصفحة أكثر من 3.5 ثانية
  var slow = new Promise(function (ok) { setTimeout(function () { saved().then(function (m) { if (m) ok(m); }); }, 3500); });
  e.respondWith(Promise.race([net, slow]).catch(function () { return saved(); }));
});
// الإشعارات: يصل النص مشفّرًا لهذا الجهاز وحده
self.addEventListener('push', function (e) {
  var d = null; try { d = e.data.json().notification; } catch (x) {}
  d = d && d.title ? d : { title: 'أعمالي', body: 'لديك إشعار جديد', tag: 'new' };
  e.waitUntil(self.registration.showNotification(d.title, { body: d.body, tag: d.tag, icon: 'icons/icon-192.png?v=bb7fa0ea32', dir: 'rtl', lang: 'ar' }).then(function () { return tell('new'); }));
});
self.addEventListener('notificationclick', function (e) {
  e.notification.close();
  e.waitUntil(self.clients.matchAll({ type: 'window' }).then(function (cs) {
    var c = cs.filter(function (x) { return x.url.indexOf(self.registration.scope) === 0; })[0];
    if (!c) return self.clients.openWindow('./#bell');
    c.postMessage({ amali: 'bell' }); return c.focus();
  }));
});
function tell(m) { return self.clients.matchAll({ type: 'window' }).then(function (cs) { cs.forEach(function (c) { if (c.url.indexOf(self.registration.scope) === 0) c.postMessage({ amali: m }); }); }); }
