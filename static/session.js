/* DEVANTRA session helper. Without Supabase keys in config.js the site stays open (no login required). */
(function () {
  var cfg = window.DEVANTRA_CONFIG || {};
  var ON = !!(cfg.SUPABASE_URL && cfg.SUPABASE_ANON_KEY);
  var client = null;

  function loadLib() {
    return new Promise(function (res, rej) {
      if (window.supabase) return res();
      var s = document.createElement("script");
      s.src = "https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2.45.4/dist/umd/supabase.min.js";
      s.onload = res; s.onerror = function () { rej(new Error("Could not load the login library.")); };
      document.head.appendChild(s);
    });
  }
  async function getClient() {
    if (!ON) return null;
    if (client) return client;
    await loadLib();
    client = window.supabase.createClient(cfg.SUPABASE_URL, cfg.SUPABASE_ANON_KEY, { auth: { persistSession: true, detectSessionInUrl: true } });
    return client;
  }
  function save(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function load(k) { try { return localStorage.getItem(k) || ""; } catch (e) { return ""; } }

  /* After login: create the profile row once (status pending) from the details typed on the login page. */
  async function syncProfile(c, user) {
    var p = {};
    try { p = JSON.parse(load("devantra_pending_profile") || "{}"); } catch (e) {}
    var got = await c.from("profiles").select("id,full_name,status,role").eq("id", user.id).maybeSingle();
    if (!got.data) {
      var name = p.name || (user.user_metadata && (user.user_metadata.full_name || user.user_metadata.name)) || (user.email || "").split("@")[0] || "Faculty";
      await c.from("profiles").insert({ id: user.id, email: user.email, full_name: name, college: p.college || null,
        department: p.department || null, subjects: p.subjects || null, phone: p.phone || user.phone || null });
      got = await c.from("profiles").select("id,full_name,status,role").eq("id", user.id).maybeSingle();
    }
    return got.data || { status: "pending" };
  }

  async function current() {
    var c = await getClient(); if (!c) return { open: true };
    var s = await c.auth.getSession(); var sess = s.data && s.data.session;
    if (!sess) return { open: false, session: null };
    var profile = await syncProfile(c, sess.user);
    if (profile.full_name) save("devantra_name", profile.full_name);
    return { open: false, session: sess, profile: profile, client: c };
  }

  /* Use on protected pages. Shows the sign-in screen to visitors, and a notice if access was paused. */
  async function guard() {
    var st = await current();
    if (st.open) return st;
    if (!st.session) {
      if (window.DevantraLogin) { window.DevantraLogin.open({ gate: true }); return new Promise(function () {}); }
      try { sessionStorage.setItem("devantra_next", location.pathname + location.search); } catch (e) {}
      location.replace("/?login=1"); return new Promise(function () {});
    }
    if (st.profile.status !== "approved") {
      document.body.innerHTML = '<div style="max-width:520px;margin:18vh auto;padding:24px;text-align:center;font-family:system-ui;color:#061826">' +
        '<h1 style="font:600 28px Georgia">Access paused</h1><p style="color:#3b627f;margin:12px 0 20px">' +
        (st.profile.status === "rejected" ? "Your registration was not approved. Please contact the DEVANTRA team." :
          "Your access is not active right now. Please contact the DEVANTRA team.") +
        '</p><button id="so" style="padding:10px 18px;border:1px solid #9bbbd0;border-radius:9px;background:#fff;cursor:pointer">Sign out</button></div>';
      document.getElementById("so").onclick = function () { signOut().then(function () { location.href = "/"; }); };
      return new Promise(function () {});
    }
    return st;
  }
  async function signOut() { var c = await getClient(); if (c) await c.auth.signOut(); save("devantra_name", ""); }
  async function token() { var c = await getClient(); if (!c) return ""; var s = await c.auth.getSession(); return s.data.session ? s.data.session.access_token : ""; }

  window.DevantraAuth = { ON: ON, getClient: getClient, current: current, guard: guard, signOut: signOut, token: token, save: save, load: load };
})();
