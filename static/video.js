/* DEVANTRA: when a chat contains a public YouTube link, questions go to /api/video/ask. */
(function () {
  var YT = /https?:\/\/(?:www\.|m\.)?(?:youtube\.com\/(?:watch\?[^\s]*v=|shorts\/|live\/)|youtu\.be\/)[\w-]{11}/i;
  var realFetch = window.fetch.bind(window);
  window.fetch = function (url, opts) {
    try {
      if (typeof url === "string" && url.indexOf("/api/chat") === 0 && opts && opts.body) {
        var data = JSON.parse(opts.body), msgs = data.messages || [];
        if (msgs.some(function (m) { return m.role === "user" && YT.test(m.content); })) {
          showNote();
          return realFetch("/api/video/ask", opts);
        }
      }
    } catch (e) {}
    return realFetch(url, opts);
  };
  function showNote() {
    var n = document.getElementById("videoNote");
    if (!n) {
      n = document.createElement("div"); n.id = "videoNote";
      n.style.cssText = "position:fixed;left:50%;bottom:92px;transform:translateX(-50%);background:#1C4E75;color:#BDE5FF;padding:8px 16px;border-radius:999px;font:13px system-ui;z-index:60;transition:opacity .4s";
      document.body.appendChild(n);
    }
    n.textContent = "Watching the video... this can take up to a minute";
    n.style.opacity = 1; clearTimeout(n._t); n._t = setTimeout(function () { n.style.opacity = 0; }, 6000);
  }
})();
