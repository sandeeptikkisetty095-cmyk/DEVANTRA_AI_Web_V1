/* Login pop-up for the DEVANTRA workspace. Needs config.js and session.js loaded first. */
(function () {
  var A = window.DevantraAuth, dlg, built = false, sentTo = "";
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
    "#loginDlg .otp{display:flex;gap:8px;justify-content:center;margin:14px 0 6px}#loginDlg .otp input{width:46px;height:54px;text-align:center;font:600 22px Inter,system-ui,sans-serif;padding:0;margin:0;border:1.5px solid rgba(28,78,117,.28);border-radius:12px}#loginDlg .otp input:focus{border-color:#2fa0c6;outline:0;box-shadow:0 0 0 3px rgba(47,160,198,.2)}#loginDlg .rs{font-size:13px;color:#3b627f;text-align:center;margin:8px 0 2px}#loginDlg .rs button{border:0;background:none;color:#1c88ad;font-weight:600;cursor:pointer;font-size:13px}" +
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
      '<h2 id="lmTitle">Sign in to continue</h2><div class="lmsub" id="lmSub">Fill your details. We email you a one-time code to sign in.</div>' +
      '<form id="lmForm"><div class="row2"><label>Name<input id="lmName" required autocomplete="name"></label><label>College<input id="lmCollege" required></label></div>' +
      '<div class="row2"><label>Department<select id="lmDept"><option>ECE</option><option>EEE</option><option>Other</option></select></label><label>Subjects you teach<input id="lmSubj" required placeholder="VLSI, Digital..."></label></div>' +
      '<div class="row2"><label>Email<input id="lmEmail" type="email" autocomplete="email"></label><label>Phone (optional)<input id="lmPhone" type="tel" autocomplete="tel"></label></div>' +
      '<button class="b p" type="submit">Send code to my email</button></form><form id="lmCodeForm" style="display:none"><div style="font:700 17px Inter,system-ui,sans-serif">Enter verification code</div><div style="font-size:13.5px;color:#3b627f;margin-top:2px">Sent to <b id="lmWhere"></b> <button type="button" id="lmBack" title="Change email" style="border:0;background:none;cursor:pointer;color:#1c88ad;font-size:13px;font-weight:600">Edit</button></div><div class="otp" id="lmBoxes"></div><div class="rs" id="lmRs"></div><button class="b p" type="submit">Verify and continue</button></form>' +
      '<div class="or">or</div><button class="b" id="lmGoogle" type="button">Continue with Google</button>' +
      '<div class="msg" id="lmMsg" role="status"></div><div class="note">Check spam if the code does not arrive in a minute.</div></div>';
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
      if (!email) return say("Enter your email to get the code.", "err");
      A.save("devantra_pending_profile", JSON.stringify(details()));
      var c = await A.getClient();
      say("Sending code...");
      var r = await c.auth.signInWithOtp({ email: email, options: { shouldCreateUser: true } });
      if (r.error) return say(r.error.message, "err");
      sentTo = email; $("lmWhere").textContent = email;
      $("lmForm").style.display = "none"; $("lmGoogle").parentNode.querySelector(".or").style.display = "none"; $("lmGoogle").style.display = "none";
      $("lmCodeForm").style.display = "block"; boxes.forEach(function (x) { x.value = ""; }); boxes[0].focus(); countdown(); say("");
    };
    var boxes = [], timer = null, N = 6;
    (function () { var w = $("lmBoxes"); for (var i = 0; i < N; i++) { var x = document.createElement("input"); x.inputMode = "numeric"; x.maxLength = 1; x.autocomplete = i ? "off" : "one-time-code"; x.setAttribute("aria-label", "Digit " + (i + 1)); w.appendChild(x); boxes.push(x); } })();
    function codeVal() { return boxes.map(function (x) { return x.value; }).join(""); }
    function auto() { if (codeVal().length === N) setTimeout(function () { $("lmCodeForm").requestSubmit(); }, 80); }
    function fill(str) { str = str.replace(/\D/g, "").slice(0, N); boxes.forEach(function (x, i) { x.value = str[i] || ""; }); boxes[Math.min(str.length, N - 1)].focus(); auto(); }
    boxes.forEach(function (x, i) {
      x.addEventListener("input", function () { var v = x.value.replace(/\D/g, ""); if (v.length > 1) return fill(v); x.value = v; if (v && i < N - 1) boxes[i + 1].focus(); auto(); });
      x.addEventListener("keydown", function (e) { if (e.key === "Backspace" && !x.value && i) boxes[i - 1].focus(); });
      x.addEventListener("paste", function (e) { e.preventDefault(); fill((e.clipboardData || window.clipboardData).getData("text")); });
    });
    function countdown() {
      var t = 30, rs = $("lmRs"); clearInterval(timer);
      function tick() { if (t > 0) { rs.innerHTML = "Get code again in <b>00:" + (t < 10 ? "0" : "") + t + "</b>"; t--; } else { clearInterval(timer); rs.innerHTML = '<button type="button" id="lmResend">Send the code again</button>'; $("lmResend").onclick = resend; } }
      tick(); timer = setInterval(tick, 1000);
    }
    async function resend() {
      var c = await A.getClient(); var r = await c.auth.signInWithOtp({ email: sentTo, options: { shouldCreateUser: true } });
      if (r.error) say(r.error.message, "err"); else { say("A new code was sent.", "ok"); boxes.forEach(function (x) { x.value = ""; }); boxes[0].focus(); countdown(); }
    }
    $("lmBack").onclick = function () {
      clearInterval(timer); $("lmCodeForm").style.display = "none"; $("lmForm").style.display = ""; $("lmGoogle").style.display = "";
      $("lmGoogle").parentNode.querySelector(".or").style.display = ""; say("");
    };
    $("lmCodeForm").onsubmit = async function (e) {
      e.preventDefault();
      var code = codeVal();
      if (code.length < N) return say("Enter all " + N + " digits.", "err");
      var c = await A.getClient(); say("Checking...");
      var r = await c.auth.verifyOtp({ email: sentTo, token: code, type: "email" });
      if (r.error) { boxes.forEach(function (x) { x.value = ""; }); boxes[0].focus(); return say("That code did not work. Check it, or send a new one.", "err"); }
      say("Signed in.", "ok");
      try { await A.current(); } catch (er) {}
      location.href = after();
    };
  }
  window.DevantraLogin = {
    open: function (reason) {
      build(); say("");
      $("lmTitle").textContent = reason ? "Sign in to continue" : "Faculty sign in";
      $("lmSub").textContent = reason || "Fill your details. We email you a one-time code to sign in.";
      if (!dlg.open) dlg.showModal();
    }
  };
})();
