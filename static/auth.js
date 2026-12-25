/* Login page logic. Needs session.js loaded first via the page (see below). */
(function () {
  var s = document.createElement("script"); s.src = "/static/session.js";
  s.onload = init; document.body.appendChild(s);
  function $(id) { return document.getElementById(id); }
  function say(t, cls) { var m = $("msg"); m.textContent = t; m.className = "msg " + (cls || ""); }

  function init() {
    var A = window.DevantraAuth;
    var ask = $("askForm");
    ask.addEventListener("submit", function (e) {
      e.preventDefault();
      var q = $("askInput").value.trim(); if (!q) return;
      if (!A.ON) { location.href = "/chat?q=" + encodeURIComponent(q); return; }
      try { sessionStorage.setItem("devantra_pending_q", q); } catch (er) {}
      A.current().then(function (st) {
        if (st.session) location.href = "/chat?q=" + encodeURIComponent(q);
        else { say("Please sign in first. Your answer will appear right after you log in.", "ok"); $("googleBtn").focus(); }
      });
    });

    function details() {
      return { name: $("fName").value.trim(), college: $("fCollege").value.trim(), department: $("fDept").value,
               subjects: $("fSubject").value.trim(), phone: $("fPhone").value.trim() };
    }
    function after() {
      var q = ""; try { q = sessionStorage.getItem("devantra_pending_q") || ""; } catch (e) {}
      return location.origin + (q ? "/chat?q=" + encodeURIComponent(q) : "/begin");
    }
    function off() { say("Login is not switched on yet. The Supabase keys are still empty in static/config.js.", "err"); }

    $("googleBtn").addEventListener("click", async function () {
      if (!A.ON) return off();
      var c = await A.getClient();
      A.save("devantra_pending_profile", JSON.stringify(details()));
      var r = await c.auth.signInWithOAuth({ provider: "google", options: { redirectTo: after() } });
      if (r.error) say(r.error.message, "err");
    });

    $("regForm").addEventListener("submit", async function (e) {
      e.preventDefault();
      if (!A.ON) return off();
      var email = $("fEmail").value.trim();
      if (!email) { say("Add your email, or use Continue with Google.", "err"); return; }
      A.save("devantra_pending_profile", JSON.stringify(details()));
      var c = await A.getClient();
      var r = await c.auth.signInWithOtp({ email: email, options: { emailRedirectTo: after() } });
      if (r.error) say(r.error.message, "err");
      else say("Check your email. Click the link to finish. An admin will then approve your access.", "ok");
    });
  }
})();
