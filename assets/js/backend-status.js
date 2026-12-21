// Live backend status for the Vercel frontend.
// Fetches the Render API health endpoint; fails silently so the
// portfolio never looks broken during a Render cold start.
(function () {
  var el = document.querySelector('[data-backend-status]');
  if (!el || !window.fetch) return;
  var ctrl = ('AbortController' in window) ? new AbortController() : null;
  var timer = ctrl ? setTimeout(function () { ctrl.abort(); }, 8000) : null;
  fetch('https://kanthi-kiran-api.onrender.com/health', ctrl ? { signal: ctrl.signal } : {})
    .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(r.status)); })
    .then(function (d) {
      if (d && d.status === 'ok') {
        el.textContent = '● Live API online';
        el.hidden = false;
      }
    })
    .catch(function () { /* stay hidden; static site remains complete */ })
    .finally(function () { if (timer) clearTimeout(timer); });
})();
