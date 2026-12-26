/* DEVANTRA sign-in screen: Google, or a 6-digit code sent to your email (or phone).
   DevantraLogin.open({gate:true})  -> cannot be closed; used to lock the site until sign-in.
   DevantraLogin.open("reason text") -> normal pop-up with a close button.
   Needs config.js and session.js loaded first. */
(function () {
  var A = window.DevantraAuth, cfg = window.DEVANTRA_CONFIG || {}, dlg, built = false, gate = false;
  var N = 6, mode = "email", ident = null, boxes = [], timer = null;
  var PHONE = !!cfg.PHONE_LOGIN;

  var css = document.createElement("style");
  css.textContent =
    "#loginDlg{margin:auto;border:1px solid rgba(28,78,117,.18);border-radius:22px;padding:0;width:min(430px,calc(100% - 24px));max-height:calc(100% - 24px);overflow:auto;background:#fff;color:#061826;box-shadow:0 40px 90px rgba(6,24,38,.28);font-family:Inter,system-ui,-apple-system,Segoe UI,sans-serif}" +
    "#loginDlg::backdrop{background:rgba(6,24,38,.45);backdrop-filter:blur(3px)}" +
    "#loginDlg.gate::backdrop{background:linear-gradient(160deg,#f5fafd 0%,#e3f3fa 55%,#cfeaf6 100%);backdrop-filter:none}" +
    "#loginDlg .in{padding:26px 26px 20px;position:relative}" +
    "#loginDlg .lg{display:flex;align-items:center;gap:10px;margin-bottom:14px}#loginDlg .lg i{width:38px;height:38px;border-radius:11px;background:linear-gradient(135deg,#1c4e75,#2fa0c6);display:grid;place-items:center}#loginDlg .lg b{letter-spacing:.14em;font-size:14px}#loginDlg .lg sup{font-size:8px;color:#2fa0c6}" +
    "#loginDlg h2{font-size:23px;letter-spacing:-.015em;margin:0}" +
    "#loginDlg .lmsub{font-size:14px;color:#3b627f;margin:5px 0 16px;line-height:1.45}" +
    "#loginDlg label{display:block;font-size:12.5px;font-weight:600;color:#3b627f;margin-bottom:10px}" +
    "#loginDlg input,#loginDlg select{display:block;width:100%;margin-top:4px;padding:11px 12px;border:1px solid rgba(28,78,117,.26);border-radius:12px;background:#fff;font:15px Inter,system-ui,sans-serif;color:#061826;box-sizing:border-box}" +
    "#loginDlg input:focus,#loginDlg select:focus{outline:0;border-color:#2fa0c6;box-shadow:0 0 0 3px rgba(47,160,198,.2)}" +
    "#loginDlg .b{display:flex;align-items:center;justify-content:center;gap:10px;width:100%;padding:12px;border-radius:12px;border:1px solid rgba(28,78,117,.26);background:#fff;font:600 15px Inter,system-ui,sans-serif;cursor:pointer;color:#061826;box-sizing:border-box}" +
    "#loginDlg .b:hover{background:#f5fafd}#loginDlg .b[disabled]{opacity:.6;cursor:default}" +
    "#loginDlg .b.p{background:#1c4e75;border-color:#1c4e75;color:#fff;margin-top:6px}#loginDlg .b.p:hover{background:#163f5f}" +
    "#loginDlg .or{display:flex;align-items:center;gap:10px;color:#6a8aa3;font-size:12.5px;margin:16px 0 12px}#loginDlg .or:before,#loginDlg .or:after{content:'';flex:1;height:1px;background:rgba(28,78,117,.18)}" +
    "#loginDlg .tabs{display:flex;gap:6px;background:#eef5fa;border-radius:12px;padding:4px;margin-bottom:12px}#loginDlg .tabs button{flex:1;padding:8px;border:0;border-radius:9px;background:none;font:600 13.5px Inter,system-ui,sans-serif;color:#3b627f;cursor:pointer}#loginDlg .tabs .on{background:#fff;color:#1c4e75;box-shadow:0 1px 4px rgba(6,24,38,.12)}" +
    "#loginDlg .ph{display:grid;grid-template-columns:96px 1fr;gap:8px}" +
    "#loginDlg .otp{display:flex;gap:8px;justify-content:center;margin:16px 0 6px}#loginDlg .otp input{width:48px;height:56px;text-align:center;font:600 23px Inter,system-ui,sans-serif;padding:0;margin:0;border:1.5px solid rgba(28,78,117,.3);border-radius:12px}" +
    "#loginDlg .rs{font-size:13px;color:#3b627f;text-align:center;margin:8px 0 4px}#loginDlg .rs button{border:0;background:none;color:#1c88ad;font-weight:600;cursor:pointer;font-size:13px}" +
    "#loginDlg .msg{min-height:20px;margin-top:10px;font-size:13.5px;color:#3b627f;text-align:center}#loginDlg .msg.err{color:#c0392b}#loginDlg .msg.ok{color:#1f8f5f}" +
    "#loginDlg .x{position:absolute;right:14px;top:12px;border:0;background:none;font-size:24px;cursor:pointer;color:#6a8aa3}" +
    "#loginDlg .note{font-size:12px;color:#6a8aa3;text-align:center;margin-top:12px;line-height:1.5}#loginDlg .note a{color:#1c88ad}";
  document.head.appendChild(css);

  function $(id) { return document.getElementById(id); }
  function say(t, c) { var m = $("lmMsg"); if (m) { m.textContent = t || ""; m.className = "msg " + (c || ""); } }
  function pretty(msg) {
    msg = String(msg || "");
    if (/rate limit|too many|seconds|after \d+ s/i.test(msg)) return "Please wait a minute before asking for another code.";
    if (/provider is not enabled|unsupported provider/i.test(msg)) return "Google sign-in is not switched on yet. Use the email code for now.";
    if (/sms|phone provider|twilio|unsupported phone/i.test(msg)) return "Phone codes are not switched on yet. Use your email or Google.";
    if (/invalid.*email|email.*invalid/i.test(msg)) return "That email address does not look right.";
    if (/network|failed to fetch/i.test(msg)) return "No connection. Check your internet and try again.";
    return msg || "Something went wrong. Please try again.";
  }
  function after() {
    var q = "", n = "";
    try { q = sessionStorage.getItem("devantra_pending_q") || ""; n = sessionStorage.getItem("devantra_next") || ""; } catch (e) {}
    return location.origin + (q ? "/chat?q=" + encodeURIComponent(q) : (n || (location.pathname + location.search)));
  }
  function phoneValue() {
    var cc = $("lmCc").value, d = $("lmPhone").value.replace(/\D/g, "");
    if (cc === "+91") { d = d.replace(/^0+/, "").replace(/^91(?=\d{10}$)/, ""); if (!/^[6-9]\d{9}$/.test(d)) return null; }
    else if (d.length < 6 || d.length > 14) return null;
    return cc + d;
  }
  function shownIdent() { return mode === "phone" ? ident.phone.replace(/^(\+\d{1,3})(\d+)(\d{3})$/, function (m, a, b, c) { return a + " " + b.replace(/\d/g, "•") + c; }) : ident.email; }

  function build() {
    if (built) return; built = true;
    dlg = document.createElement("dialog"); dlg.id = "loginDlg";
    var G = '<svg width="18" height="18" viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.5 0 6.6 1.2 9.1 3.6l6.8-6.8C35.8 2.4 30.3 0 24 0 14.6 0 6.5 5.4 2.6 13.2l7.9 6.1C12.4 13.6 17.7 9.5 24 9.5z"/><path fill="#4285F4" d="M46.5 24.5c0-1.6-.1-3.1-.4-4.5H24v9h12.7c-.6 3-2.2 5.5-4.7 7.2l7.5 5.8c4.4-4.1 7-10.1 7-17.5z"/><path fill="#FBBC05" d="M10.5 28.7c-.5-1.5-.8-3-.8-4.7s.3-3.2.8-4.7l-7.9-6.1C.9 16.4 0 20.1 0 24s.9 7.6 2.6 10.8l7.9-6.1z"/><path fill="#34A853" d="M24 48c6.5 0 11.9-2.1 15.9-5.8l-7.5-5.8c-2.1 1.4-4.8 2.3-8.4 2.3-6.3 0-11.6-4.1-13.5-9.8l-7.9 6.1C6.5 42.6 14.6 48 24 48z"/></svg>';
    dlg.innerHTML = '<div class="in"><button class="x" type="button" aria-label="Close" id="lmX">&times;</button>' +
      '<div class="lg"><i><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"><path d="M12 4 20 19H4L12 4Z"/></svg></i><b>DEVANTRA<sup> AI</sup></b></div>' +
      '<h2 id="lmTitle">Welcome to DEVANTRA AI</h2><div class="lmsub" id="lmSub">Sign in to open the website.</div>' +
      '<div id="lmStart"><button class="b" id="lmGoogle" type="button">' + G + ' Continue with Google</button>' +
      '<div class="or">or get a 6-digit code</div>' +
      (PHONE ? '<div class="tabs" id="lmTabs"><button type="button" data-m="email" class="on">Email</button><button type="button" data-m="phone">Phone</button></div>' : "") +
      '<form id="lmForm" novalidate><label id="lmEmailWrap">Email address<input id="lmEmail" type="email" autocomplete="email" inputmode="email" placeholder="you@college.edu"></label>' +
      (PHONE ? '<label id="lmPhoneWrap" style="display:none">Mobile number<div class="ph"><select id="lmCc" aria-label="Country code"><option value="+91">+91 India</option><option value="+1">+1 USA</option><option value="+44">+44 UK</option><option value="+971">+971 UAE</option><option value="+65">+65 Singapore</option><option value="+61">+61 Australia</option></select><input id="lmPhone" type="tel" autocomplete="tel-national" inputmode="numeric" placeholder="98765 43210"></div></label>' : "") +
      '<button class="b p" type="submit" id="lmSend">Send 6-digit code</button></form></div>' +
      '<form id="lmCodeForm" style="display:none"><div style="font-weight:700;font-size:17px">Enter the 6-digit code</div><div style="font-size:13.5px;color:#3b627f;margin-top:3px">Sent to <b id="lmWhere"></b> <button type="button" id="lmBack" style="border:0;background:none;cursor:pointer;color:#1c88ad;font-size:13px;font-weight:600">Change</button></div>' +
      '<div class="otp" id="lmBoxes"></div><div class="rs" id="lmRs"></div><button class="b p" type="submit" id="lmVerify">Verify and open the website</button></form>' +
      '<div class="msg" id="lmMsg" role="status"></div>' +
      '<div class="note">Check your spam folder if the email code does not arrive in a minute.<br>By continuing you accept our <a href="/privacy" target="_blank" rel="noopener">privacy note</a>.</div></div>';
    document.body.appendChild(dlg);

    $("lmX").onclick = function () { if (!gate) dlg.close(); };
    dlg.addEventListener("click", function (e) { if (!gate && e.target === dlg) dlg.close(); });
    dlg.addEventListener("cancel", function (e) { if (gate) e.preventDefault(); });

    if (PHONE) $("lmTabs").onclick = function (e) {
      var b = e.target.closest("button"); if (!b) return; mode = b.dataset.m;
      [].forEach.call($("lmTabs").children, function (x) { x.classList.toggle("on", x === b); });
      $("lmEmailWrap").style.display = mode === "email" ? "" : "none"; $("lmPhoneWrap").style.display = mode === "phone" ? "" : "none"; say("");
    };

    $("lmGoogle").onclick = async function () {
      if (!A.ON) return say("Sign-in is not switched on yet (empty keys in static/config.js).", "err");
      try { var c = await A.getClient(); var r = await c.auth.signInWithOAuth({ provider: "google", options: { redirectTo: after() } }); if (r.error) say(pretty(r.error.message), "err"); }
      catch (e) { say(pretty(e.message), "err"); }
    };

    async function send(isResend) {
      if (!A.ON) return say("Sign-in is not switched on yet (empty keys in static/config.js).", "err");
      var next;
      if (!isResend) {
        if (mode === "phone") { var ph = phoneValue(); if (!ph) return say("Enter a valid mobile number.", "err"); next = { phone: ph }; }
        else { var em = $("lmEmail").value.trim(); if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(em)) return say("Enter a valid email address.", "err"); next = { email: em }; }
      } else next = ident;
      var btn = $("lmSend"); btn.disabled = true; say("Sending the code...");
      try {
        var c = await A.getClient();
        var r = await c.auth.signInWithOtp(mode === "phone" ? { phone: next.phone, options: { shouldCreateUser: true, channel: "sms" } } : { email: next.email, options: { shouldCreateUser: true } });
        if (r.error) { say(pretty(r.error.message), "err"); return; }
      } catch (e) { say(pretty(e.message), "err"); return; } finally { btn.disabled = false; }
      ident = next; $("lmWhere").textContent = shownIdent();
      $("lmStart").style.display = "none"; $("lmCodeForm").style.display = "block"; $("lmTitle").textContent = "Check your " + (mode === "phone" ? "phone" : "email");
      $("lmSub").textContent = "We sent you a 6-digit code. Type it here to open the website.";
      boxes.forEach(function (x) { x.value = ""; }); boxes[0].focus(); countdown(); say(isResend ? "A new code was sent." : "", isResend ? "ok" : "");
    }
    $("lmForm").onsubmit = function (e) { e.preventDefault(); send(false); };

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
      function tick() { if (t > 0) { rs.innerHTML = "Get a new code in <b>00:" + (t < 10 ? "0" : "") + t + "</b>"; t--; } else { clearInterval(timer); rs.innerHTML = '<button type="button" id="lmResend">Send the code again</button>'; $("lmResend").onclick = function () { send(true); }; } }
      tick(); timer = setInterval(tick, 1000);
    }
    $("lmBack").onclick = function () {
      clearInterval(timer); $("lmCodeForm").style.display = "none"; $("lmStart").style.display = "";
      $("lmTitle").textContent = "Welcome to DEVANTRA AI"; $("lmSub").textContent = "Sign in to open the website."; say("");
    };
    $("lmCodeForm").onsubmit = async function (e) {
      e.preventDefault();
      var code = codeVal(); if (code.length < N) return say("Enter all " + N + " digits.", "err");
      var btn = $("lmVerify"); btn.disabled = true; say("Checking...");
      try {
        var c = await A.getClient();
        var r = await c.auth.verifyOtp(mode === "phone" ? { phone: ident.phone, token: code, type: "sms" } : { email: ident.email, token: code, type: "email" });
        if (r.error) { boxes.forEach(function (x) { x.value = ""; }); boxes[0].focus(); say("That code did not work. Check it, or ask for a new one.", "err"); btn.disabled = false; return; }
      } catch (er) { say(pretty(er.message), "err"); btn.disabled = false; return; }
      say("Signed in.", "ok");
      try { await A.current(); } catch (er2) {}
      try { sessionStorage.removeItem("devantra_next"); } catch (e3) {}
      var go = after(); if (go === location.href) location.reload(); else location.href = go;
    };
  }

  window.DevantraLogin = {
    open: function (opt) {
      var o = (opt && typeof opt === "object") ? opt : { reason: opt };
      gate = !!o.gate; build();
      dlg.classList.toggle("gate", gate); $("lmX").style.display = gate ? "none" : "";
      if (!$("lmCodeForm") || $("lmCodeForm").style.display === "none") {
        $("lmTitle").textContent = "Welcome to DEVANTRA AI";
        $("lmSub").textContent = o.reason || "Sign in to open the website.";
      }
      say(o.error || "", o.error ? "err" : "");
      if (!dlg.open) dlg.showModal();
    }
  };
})();
