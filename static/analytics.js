/* Google Analytics 4 with a consent banner. Nothing is loaded or stored until the visitor accepts.
   Set GA_ID (and CONTACT_EMAIL) in static/config.js. With GA_ID empty this file does nothing. */
(function () {
  var cfg = window.DEVANTRA_CONFIG || {}, id = String(cfg.GA_ID || "").trim();
  if (!/^G-[A-Z0-9]{6,}$/.test(id)) return;
  var KEY = "devantra_consent";
  function get() { try { return localStorage.getItem(KEY); } catch (e) { return null; } }
  function set(v) { try { localStorage.setItem(KEY, v); } catch (e) {} }

  var loaded = false;
  function load() {
    if (loaded) return; loaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", id, { anonymize_ip: true });
    var s = document.createElement("script"); s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(id);
    document.head.appendChild(s);
    trackApi();
  }
  function track(name) { if (loaded && window.gtag) window.gtag("event", name); }

  /* count feature use only (no question text is ever sent) */
  function trackApi() {
    var map = { "/api/chat": "ask_question", "/api/video/ask": "video_question", "/api/notes/generate": "generate_notes", "/api/slides/outline": "generate_slides", "/api/images/generate": "generate_image" };
    var orig = window.fetch; if (!orig || window.__gaFetch) return; window.__gaFetch = true;
    window.fetch = function (u) {
      try { var p = typeof u === "string" ? u : (u && u.url) || ""; p = p.split("?")[0].replace(/^https?:\/\/[^/]+/, ""); if (map[p]) track(map[p]); } catch (e) {}
      return orig.apply(this, arguments);
    };
  }

  function banner() {
    var d = document.createElement("div");
    d.setAttribute("role", "dialog"); d.setAttribute("aria-label", "Analytics choice");
    d.style.cssText = "position:fixed;left:16px;right:16px;bottom:16px;max-width:560px;margin:0 auto;background:#fff;border:1px solid rgba(28,78,117,.28);border-radius:16px;box-shadow:0 18px 50px rgba(6,24,38,.22);padding:16px 18px;z-index:2147483000;font:14px/1.5 Inter,system-ui,Arial,sans-serif;color:#061826";
    d.innerHTML = '<div style="font-weight:600;margin-bottom:4px">Help us improve DEVANTRA AI?</div>' +
      '<div style="color:#3b627f">With your permission we use Google Analytics to count which pages and features are used. We never send your questions or personal details. <a href="/privacy" style="color:#1c4e75;text-decoration:underline">Privacy</a></div>' +
      '<div style="display:flex;gap:8px;margin-top:12px;justify-content:flex-end"><button id="gaNo" style="padding:8px 16px;border-radius:10px;border:1px solid rgba(28,78,117,.3);background:#fff;font:600 13px inherit;cursor:pointer">No thanks</button><button id="gaYes" style="padding:8px 16px;border-radius:10px;border:0;background:#1c4e75;color:#fff;font:600 13px inherit;cursor:pointer">Accept</button></div>';
    document.body.appendChild(d);
    document.getElementById("gaYes").onclick = function () { set("yes"); d.remove(); load(); };
    document.getElementById("gaNo").onclick = function () { set("no"); d.remove(); };
  }
  window.devantraCookieSettings = function () { set(""); try { localStorage.removeItem(KEY); } catch (e) {} banner(); };

  function start() { var c = get(); if (c === "yes") load(); else if (c === null) banner(); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
