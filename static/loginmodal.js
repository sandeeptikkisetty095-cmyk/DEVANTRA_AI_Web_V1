/* Login pop-up for the DEVANTRA workspace. Needs config.js and session.js loaded first. */
(function () {
  var A = window.DevantraAuth, dlg, built = false;
  var css = document.createElement("style");
  css.textContent =
    "#loginDlg{margin:auto;border:1px solid rgba(28,78,117,.2);border-radius:18px;padding:0;width:min(420px,calc(100% - 28px));background:#fff;color:#061826;box-shadow:0 40px 90px rgba(6,24,38,.28)}" +
    "#loginDlg::backdrop{background:rgba(6,24,38,.45);backdrop-filter:blur(3px)}" +
    "#loginDlg .in{padding:22px 24px 20px}#loginDlg h2{font:700 22px Inter,system-ui,sans-serif;letter-spacing:-.01em}" +
    "#loginDlg .lmsub{font-size:13.5px;color:#3b627f;margin:4px 0 14px}" +
    "#loginDlg label{display:block;margin-bottom:9px;font-size:12px;color:#3b627f}" +
    "#loginDlg input,#loginDlg select{display:block;width:100%;margin-top:3px;padding:8px 11px;border:1px solid rgba(28,78,117,.24);border-radius:9px;background:#fff;font:14px Inter,system-ui,sans-serif;color:#061826}" +
    "#loginDlg .row2{display:grid;grid-template-columns:1fr 1fr;gap:10px}" +
    "#loginDlg .b{display:block;width:100%;padding:10px;border-radius:10px;border:1px solid rgba(28,78,117,.24);background:#fff;font:600 14px Inter,system-ui,sans-serif;cursor:pointer;margin-top:8px;color:#061826}" +
    "#loginDlg .b.p{background:linear-gradient(180deg,#58c9f3,#2fa0c6);border-color:transparent}" +
    "#loginDlg .or{display:flex;align-items:center;gap:10px;color:#6a8aa3;font-size:12px;margin:12px 0 4px}#loginDlg .or:before,#loginDlg .or:after{content:'';flex:1;height:1px;background:rgba(28,78,117,.2)}" +
    "#loginDlg .msg{min-height:18px;margin-top:10px;font-size:13px;color:#3b627f}#loginDlg .msg.err{color:#c0392b}#loginDlg .msg.ok{color:#1f8f5f}" +
    "#loginDlg .x{position:absolute;right:12px;top:10px;border:0;background:none;font-size:22px;cursor:pointer;color:#6a8aa3}" +
    "#loginDlg .note{font-size:11.5px;color:#6a8aa3;text-align:center;margin-top:8px}";
  document.head.appendChild(css);

  function $(id) { return document.getElementById(id); }
  function say(t, c) { var m = $("lmMsg"); m.textContent = t; m.className = "msg " + (c || ""); }
  function details() {
    return { name: $("lmName").value.trim(), college: $("lmCollege").value.trim(), department: $("lmDept").value,
             subjects: $("lmSubj").value.trim(), phone: $("lmPhone").value.trim() };
  }
  function after() {
    var q = "", n = "";
    try { q = sessionStorage.getItem("devantra_pending_q") || ""; n = sessionStorage.getItem("devantra_next") || ""; } catch (e) {}
    return location.origin + (q ? "/chat?q=" + encodeURIComponent(q) : (n || "/"));
  }
  function build() {
    if (built) return; built = true;
    dlg = document.createElement("dialog"); dlg.id = "loginDlg";
    dlg.innerHTML = '<div class="in" style="position:relative"><button class="x" type="button" aria-label="Close" id="lmX">&times;</button>' +
      '<h2 id="lmTitle">Sign in to continue</h2><div class="lmsub" id="lmSub">Faculty only. New here? Fill your details and an admin will approve your access.</div>' +
      '<form id="lmForm"><div class="row2"><label>Name<input id="lmName" required autocomplete="name"></label><label>College<input id="lmCollege" required></label></div>' +
      '<div class="row2"><label>Department<select id="lmDept"><option>ECE</option><option>EEE</option><option>Other</option></select></label><label>Subjects you teach<input id="lmSubj" required placeholder="VLSI, Digital..."></label></div>' +
      '<div class="row2"><label>Email<input id="lmEmail" type="email" autocomplete="email"></label><label>Phone (optional)<input id="lmPhone" type="tel" autocomplete="tel"></label></div>' +
      '<button class="b p" type="submit">Register for access</button></form>' +
      '<div class="or">already approved?</div><button class="b" id="lmGoogle" type="button">Continue with Google</button>' +
      '<div class="msg" id="lmMsg" role="status"></div><div class="note">Only approved faculty can use the assistant.</div></div>';
    document.body.appendChild(dlg);
    $("lmX").onclick = function () { dlg.close(); };
    dlg.addEventListener("click", function (e) { if (e.target === dlg) dlg.close(); });
    $("lmGoogle").onclick = async function () {
      if (!A.ON) return say("Login is not switched on yet (empty keys in static/config.js).", "err");
      var c = await A.getClient(); A.save("devantra_pending_profile", JSON.stringify(details()));
      var r = await c.auth.signInWithOAuth({ provider: "google", options: { redirectTo: after() } });
      if (r.error) say(r.error.message, "err");
    };
    $("lmForm").onsubmit = async function (e) {
      e.preventDefault();
      if (!A.ON) return say("Login is not switched on yet (empty keys in static/config.js).", "err");
      var email = $("lmEmail").value.trim();
      if (!email) return say("Add your email, or use Continue with Google.", "err");
      A.save("devantra_pending_profile", JSON.stringify(details()));
      var c = await A.getClient();
      var r = await c.auth.signInWithOtp({ email: email, options: { emailRedirectTo: after() } });
      if (r.error) say(r.error.message, "err"); else say("Check your email and click the link. An admin will then approve your access.", "ok");
    };
  }
  window.DevantraLogin = {
    open: function (reason) {
      build(); say("");
      $("lmTitle").textContent = reason ? "Sign in to continue" : "Faculty sign in";
      $("lmSub").textContent = reason || "Faculty only. New here? Fill your details and an admin will approve your access.";
      if (!dlg.open) dlg.showModal();
    }
  };
})();
