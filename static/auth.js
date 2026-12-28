/* DEVANTRA faculty registration with email OTP */
(function () {
  var s = document.createElement("script");
  s.src = "/static/session.js";
  s.onload = init;
  document.body.appendChild(s);

  function $(id) { return document.getElementById(id); }
  function say(t, cls) {
    var m = $("msg");
    m.textContent = t;
    m.className = "msg " + (cls || "");
  }

  function init() {
    var A = window.DevantraAuth;
    var sentTo = "";
    var timer = null;

    function details() {
      return {
        name: $("fName").value.trim(),
        college: $("fCollege").value.trim(),
        department: $("fDept").value,
        subjects: $("fSubject").value.trim(),
        phone: $("fPhone").value.trim()
      };
    }

    function after() {
      var q = "";
      try { q = sessionStorage.getItem("devantra_pending_q") || ""; } catch (e) {}
      return location.origin + (q ? "/chat?q=" + encodeURIComponent(q) : "/begin");
    }

    function off() {
      say("Login is not switched on yet. Check static/config.js.", "err");
    }

    var otp = document.createElement("form");
    otp.id = "registrationOtpForm";
    otp.style.display = "none";
    otp.innerHTML =
      '<h3>Verify your email</h3>' +
      '<p>A six-digit code was sent to <b id="registrationOtpEmail"></b>.</p>' +
      '<label class="f"><span>Six-digit verification code</span>' +
      '<input id="registrationOtpCode" type="text" inputmode="numeric" ' +
      'autocomplete="one-time-code" maxlength="6" pattern="[0-9]{6}" required></label>' +
      '<button class="btn primary" type="submit">Verify and continue</button>' +
      '<button class="btn" id="registrationOtpBack" type="button">Change details</button>' +
      '<p id="registrationOtpResend" class="note"></p>';

    $("regForm").insertAdjacentElement("afterend", otp);

    function startCountdown() {
      var remaining = 30;
      var el = $("registrationOtpResend");
      clearInterval(timer);

      function tick() {
        if (remaining > 0) {
          el.textContent = "You can request another code in " + remaining + " seconds.";
          remaining--;
        } else {
          clearInterval(timer);
          el.innerHTML = '<button type="button" id="registrationOtpResendBtn">Send code again</button>';
          $("registrationOtpResendBtn").onclick = resend;
        }
      }

      tick();
      timer = setInterval(tick, 1000);
    }

    async function sendCode() {
      var c = await A.getClient();
      var r = await c.auth.signInWithOtp({
        email: sentTo,
        options: { shouldCreateUser: true }
      });

      if (r.error) {
        say(r.error.message, "err");
        return false;
      }

      $("regForm").style.display = "none";
      otp.style.display = "block";
      $("registrationOtpEmail").textContent = sentTo;
      $("registrationOtpCode").value = "";
      $("registrationOtpCode").focus();
      startCountdown();
      say("Verification code sent. Check your email.", "ok");
      return true;
    }

    async function resend() {
      say("Sending a new code...");
      await sendCode();
    }

    $("googleBtn").addEventListener("click", async function () {
      if (!A.ON) return off();

      try {
        var c = await A.getClient();
        A.save("devantra_pending_profile", JSON.stringify(details()));
        var r = await c.auth.signInWithOAuth({
          provider: "google",
          options: { redirectTo: after() }
        });
        if (r.error) say(r.error.message, "err");
      } catch (e) {
        say(e.message || "Google sign-in failed.", "err");
      }
    });

    $("regForm").addEventListener("submit", async function (e) {
      e.preventDefault();
      if (!A.ON) return off();

      sentTo = $("fEmail").value.trim();
      if (!sentTo) {
        say("Enter your email address.", "err");
        return;
      }

      A.save("devantra_pending_profile", JSON.stringify(details()));
      say("Sending verification code...");

      try {
        await sendCode();
      } catch (e) {
        say(e.message || "Could not send the verification code.", "err");
      }
    });

    $("registrationOtpBack").addEventListener("click", function () {
      clearInterval(timer);
      otp.style.display = "none";
      $("regForm").style.display = "";
      say("");
    });

    otp.addEventListener("submit", async function (e) {
      e.preventDefault();

      var code = $("registrationOtpCode").value.replace(/\D/g, "");
      if (code.length !== 6) {
        say("Enter all six digits.", "err");
        return;
      }

      say("Verifying your email...");

      try {
        var c = await A.getClient();
        var r = await c.auth.verifyOtp({
          email: sentTo,
          token: code,
          type: "email"
        });

        if (r.error) {
          say("Supabase: " + r.error.message, "err");
          return;
        }

        clearInterval(timer);
        say("Email verified. Checking your faculty registration...", "ok");

        await A.current();
        location.href = after();
      } catch (e) {
        say(e.message || "Verification failed. Please try again.", "err");
      }
    });

    $("askForm").addEventListener("submit", function (e) {
      e.preventDefault();
      var q = $("askInput").value.trim();
      if (!q) return;

      if (!A.ON) {
        location.href = "/chat?q=" + encodeURIComponent(q);
        return;
      }

      try { sessionStorage.setItem("devantra_pending_q", q); } catch (er) {}

      A.current().then(function (st) {
        if (st.session) {
          location.href = "/chat?q=" + encodeURIComponent(q);
        } else {
          say("Please sign in first. Your question will be available after login.", "ok");
          $("googleBtn").focus();
        }
      });
    });
  }
})();

