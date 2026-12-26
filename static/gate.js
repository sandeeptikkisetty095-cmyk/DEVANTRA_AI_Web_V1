/* DEVANTRA site lock: nobody sees the website until they sign in.
   The server adds this script at the top of every page, so no page can be forgotten.
   If config.js has no Supabase keys, the site stays open (handy for local testing). */
(function () {
  var path = (location.pathname.replace(/\/+$/, "") || "/");
  if (["/privacy"].indexOf(path) > -1) return;           /* public pages */
  var root = document.documentElement;
  var hide = document.createElement("style");
  hide.textContent = "html.dvt-wait body>*:not(#loginDlg){visibility:hidden!important}";
  (document.head || root).appendChild(hide); root.classList.add("dvt-wait");
  function release() { root.classList.remove("dvt-wait"); }

  var ready, done;                                        /* resolves with DevantraAuth once sign-in is settled */
  ready = new Promise(function (r) { done = r; });

  /* From the first moment: every call to our own /api/ waits for sign-in, then carries the login token. */
  var real = window.fetch.bind(window);
  window.fetch = function (u, o) {
    var url = typeof u === "string" ? u : (u && u.url) || "";
    var own = url.indexOf("/api/") === 0 || url.indexOf(location.origin + "/api/") === 0;
    if (!own || url.indexOf("/api/health") > -1) return real(u, o);
    return ready.then(function (A) {
      if (!A || !A.ON) return real(u, o);
      return A.token().then(function (t) {
        o = o || {}; var h = {}, src = o.headers || {};
        if (typeof src.forEach === "function" && typeof src.get === "function") src.forEach(function (v, k) { h[k] = v; }); else for (var k in src) h[k] = src[k];
        if (t && !h.Authorization && !h.authorization) h.Authorization = "Bearer " + t;
        o.headers = h; return real(u, o);
      });
    });
  };

  function load(src) {
    return new Promise(function (res, rej) {
      var s = document.createElement("script"); s.src = src; s.onload = res;
      s.onerror = function () { rej(new Error("Could not load " + src)); }; document.head.appendChild(s);
    });
  }
  function body() { return new Promise(function (r) { if (document.body) r(); else document.addEventListener("DOMContentLoaded", function () { r(); }); }); }

  (async function () {
    try {
      await body();
      if (!window.DEVANTRA_CONFIG) await load("/static/config.js");
      if (!window.DevantraAuth) await load("/static/session.js");
      var A = window.DevantraAuth;
      if (!A || !A.ON) { release(); done(A); return; }   /* no keys yet: leave the site open */
      if (!window.DevantraLogin) await load("/static/loginmodal.js");
      var c = await A.getClient();
      var s = await c.auth.getSession();
      c.auth.onAuthStateChange(function (ev, sess) {
        if (ev === "SIGNED_OUT") location.reload();
        else if (ev === "SIGNED_IN" && sess && !window.__dvtIn) location.reload();   /* signed in from another tab */
      });
      if (s.data && s.data.session) {
        window.__dvtIn = true;
        done(A);                                            /* token is ready: let waiting requests go */
        await A.guard();                                    /* creates the profile; shows a notice if access was paused */
        release(); return;
      }
      window.DevantraLogin.open({ gate: true });            /* requests keep waiting; the page reloads after sign-in */
    } catch (e) {
      if (window.DevantraLogin) window.DevantraLogin.open({ gate: true, error: "Could not load sign-in. Check your internet and refresh the page." });
      else {
        var note = document.createElement("div");
        note.style.cssText = "position:fixed;inset:0;display:grid;place-items:center;background:#fff;color:#061826;font:16px system-ui;z-index:2147483647;text-align:center;padding:24px";
        note.textContent = "Could not load sign-in. Check your internet and refresh the page."; document.body.appendChild(note);
      }
    }
  })();
})();
