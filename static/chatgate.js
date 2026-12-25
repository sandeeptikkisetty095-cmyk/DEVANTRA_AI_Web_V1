/* DEVANTRA chat page: requires login, and sends the login token with every question. */
(function () {
  var A = window.DevantraAuth; if (!A) return;
  var realFetch = window.fetch.bind(window);
  window.fetch = function (u, o) {
    if (A.ON && typeof u === "string" && (u.indexOf("/api/chat") === 0 || u.indexOf("/api/video/ask") === 0)) {
      return A.token().then(function (t) {
        o = o || {}; var h = {}; for (var k in (o.headers || {})) h[k] = o.headers[k];
        if (t) h.Authorization = "Bearer " + t; o.headers = h; return realFetch(u, o);
      });
    }
    return realFetch(u, o);
  };
  A.guard();
})();
