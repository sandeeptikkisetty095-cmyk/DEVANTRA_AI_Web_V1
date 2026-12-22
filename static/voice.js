/* =========================================================
   DEVANTRA voice: microphone input + read-aloud output
   Loaded after app.js. Uses the browser's own speech tools
   (Chrome and Edge). Nothing here changes how answers are made.
========================================================= */
(function () {
  "use strict";

  var LANG = "en-IN";               // speech language (English, India)
  var STORE_KEY = "devantra_autoread";

  var form = document.getElementById("chatForm");
  var input = document.getElementById("messageInput");
  var sendBtn = document.getElementById("sendButton");
  if (!form || !input || !sendBtn) return;

  var Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  var synth = window.speechSynthesis;
  var canListen = !!Recognition;
  var canSpeak = !!synth && typeof window.SpeechSynthesisUtterance === "function";
  if (!canListen && !canSpeak) return;

  /* ---------- state ---------- */
  var recognizer = null;
  var listening = false;
  var voiceAsked = false;          // the current question came from the mic
  var autoRead = false;
  var speakingBtn = null;
  var voice = null;

  try { autoRead = localStorage.getItem(STORE_KEY) === "1"; } catch (e) {}

  /* ---------- styles ---------- */
  var css = document.createElement("style");
  css.textContent =
    ".vz-btn{flex:none;width:44px;height:44px;border-radius:50%;display:inline-grid;place-items:center;" +
    "border:1px solid rgba(150,200,240,.32);background:rgba(150,200,240,.07);color:#cfe6f5;cursor:pointer;" +
    "transition:background .2s,border-color .2s,transform .2s;margin-right:8px;padding:0}" +
    ".vz-btn:hover{background:rgba(150,200,240,.16);border-color:rgba(150,200,240,.6)}" +
    ".vz-btn svg{width:20px;height:20px}" +
    ".vz-btn.on{background:rgba(88,201,243,.18);border-color:#58c9f3;color:#58c9f3}" +
    ".vz-btn.rec{background:#c0392b;border-color:#ff6b5a;color:#fff;animation:vzpulse 1.2s infinite}" +
    "@keyframes vzpulse{0%{box-shadow:0 0 0 0 rgba(255,107,90,.55)}100%{box-shadow:0 0 0 14px rgba(255,107,90,0)}}" +
    ".vz-actions{margin-top:12px;display:flex;gap:10px;flex-wrap:wrap}" +
    ".vz-listen{display:inline-flex;align-items:center;gap:7px;font:inherit;font-size:13px;padding:6px 12px;" +
    "border-radius:99px;border:1px solid rgba(150,200,240,.35);background:transparent;color:#bde5ff;cursor:pointer}" +
    ".vz-listen:hover{background:rgba(150,200,240,.12)}" +
    ".vz-listen svg{width:15px;height:15px}" +
    ".vz-stop{position:fixed;left:50%;bottom:118px;transform:translateX(-50%);z-index:80;display:none;" +
    "align-items:center;gap:8px;padding:10px 18px;border-radius:99px;border:1px solid #58c9f3;" +
    "background:#0b2a42;color:#eaf6ff;font:inherit;font-size:14px;cursor:pointer;box-shadow:0 10px 30px rgba(0,0,0,.5)}" +
    ".vz-stop.show{display:inline-flex}" +
    ".vz-toast{position:fixed;left:50%;bottom:118px;transform:translateX(-50%);z-index:90;max-width:min(92vw,460px);" +
    "padding:11px 16px;border-radius:10px;background:#0b2a42;border:1px solid rgba(88,201,243,.5);color:#eaf6ff;" +
    "font-size:14px;display:none;text-align:center}" +
    ".vz-toast.show{display:block}";
  document.head.appendChild(css);

  var ICON_MIC = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/></svg>';
  var ICON_SPK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9v6h4l5 4V5L8 9H4Z"/><path d="M16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12"/></svg>';
  var ICON_STOP = '<svg viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="6" width="12" height="12" rx="2"/></svg>';

  /* ---------- small helpers ---------- */
  var toastEl = document.createElement("div");
  toastEl.className = "vz-toast";
  toastEl.setAttribute("role", "status");
  document.body.appendChild(toastEl);
  var toastTimer = null;
  function toast(msg) {
    toastEl.textContent = msg;
    toastEl.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove("show"); }, 4200);
  }

  var stopPill = document.createElement("button");
  stopPill.type = "button";
  stopPill.className = "vz-stop";
  stopPill.innerHTML = ICON_STOP + "<span>Stop speaking</span>";
  stopPill.addEventListener("click", stopSpeaking);
  document.body.appendChild(stopPill);

  /* ---------- turn an answer into speakable text ---------- */
  function texToWords(x) {
    var greek = { alpha: "alpha", beta: "beta", gamma: "gamma", delta: "delta", epsilon: "epsilon", theta: "theta",
      lambda: "lambda", mu: "mu", pi: "pi", sigma: "sigma", tau: "tau", phi: "phi", omega: "omega", Omega: "ohm",
      Delta: "delta", rho: "rho", eta: "eta", omega0: "omega" };
    x = x
      .replace(/\\(?:text|mathrm|mathit|mathbf|operatorname)\{([^}]*)\}/g, "$1")
      .replace(/\\frac\{([^{}]*)\}\{([^{}]*)\}/g, " $1 over $2 ")
      .replace(/\\sqrt\{([^{}]*)\}/g, " square root of $1 ")
      .replace(/\^\{?2\}?/g, " squared ")
      .replace(/\^\{?3\}?/g, " cubed ")
      .replace(/\^\{([^{}]*)\}/g, " to the power $1 ")
      .replace(/\^(\w)/g, " to the power $1 ")
      .replace(/_\{([^{}]*)\}/g, " $1 ")
      .replace(/_(\w)/g, " $1 ")
      .replace(/\\(?:cdot|times)/g, " times ")
      .replace(/\\leq?/g, " less than or equal to ")
      .replace(/\\geq?/g, " greater than or equal to ")
      .replace(/\\(?:rightarrow|to)\b/g, " gives ")
      .replace(/\\([A-Za-z]+)/g, function (m, name) { return " " + (greek[name] || name) + " "; })
      .replace(/[{}]/g, "")
      .replace(/=/g, " equals ")
      .replace(/\+/g, " plus ")
      .replace(/\s-\s/g, " minus ")
      .replace(/\//g, " divided by ");
    return x.replace(/\s+/g, " ").trim();
  }

  function speakable(md) {
    var t = String(md || "");
    t = t.replace(/```[\s\S]*?```/g, " . code block . ");
    t = t.replace(/\\\[[\s\S]*?\\\]/g, " . Equation shown on screen. ");
    t = t.replace(/\$\$[\s\S]*?\$\$/g, " . Equation shown on screen. ");
    t = t.replace(/\\\(([\s\S]*?)\\\)/g, function (m, x) { return " " + texToWords(x) + " "; });
    t = t.replace(/^[ \t]*\|?[ \t:|-]{3,}\|?[ \t]*\n?/gm, "");
    t = t.replace(/^[ \t]*\|(.*)\|[ \t]*$/gm, function (m, row) {
      return row.split("|").map(function (c) { return c.trim(); }).join(", ") + ".";
    });
    t = t.replace(/\|/g, ", ");
    t = t.replace(/\[([^\]]+)\]\([^)]+\)/g, "$1");
    t = t.replace(/^#{1,6}\s*/gm, "");
    t = t.replace(/^\s*[-*+]\s+/gm, "");
    t = t.replace(/(\*\*|__|\*|`)/g, "");
    t = t.replace(/\n{2,}/g, ". ");
    t = t.replace(/([^.!?:;,])\n/g, "$1. ");
    t = t.replace(/\s+/g, " ");
    t = t.replace(/(\s*[.,]){2,}/g, function (m) { return /\./.test(m) ? ". " : ", "; });
    t = t.replace(/\s+([.,])/g, "$1").trim();
    return t;
  }

  function chunks(text) {
    var parts = text.split(/(?<=[.!?])\s+/), out = [], cur = "";
    parts.forEach(function (p) {
      if ((cur + " " + p).length > 220 && cur) { out.push(cur); cur = p; }
      else { cur = cur ? cur + " " + p : p; }
    });
    if (cur) out.push(cur);
    return out;
  }

  /* ---------- speaking ---------- */
  function pickVoice() {
    if (!canSpeak) return;
    var list = synth.getVoices() || [];
    if (!list.length) return;
    function score(v) {
      var s = 0, n = (v.name || "") + " " + (v.lang || "");
      if (/^en-IN/i.test(v.lang)) s += 30;
      else if (/^en-GB/i.test(v.lang)) s += 18;
      else if (/^en/i.test(v.lang)) s += 10;
      if (/natural|neural|online/i.test(n)) s += 8;
      if (/google/i.test(n)) s += 4;
      return s;
    }
    voice = list.slice().sort(function (a, b) { return score(b) - score(a); })[0] || null;
  }
  if (canSpeak) {
    pickVoice();
    if (synth.addEventListener) synth.addEventListener("voiceschanged", pickVoice);
  }

  function setListenState(btn, on) {
    if (!btn) return;
    btn.innerHTML = (on ? ICON_STOP : ICON_SPK) + "<span>" + (on ? "Stop" : "Listen") + "</span>";
  }

  function stopSpeaking() {
    if (!canSpeak) return;
    synth.cancel();
    setListenState(speakingBtn, false);
    speakingBtn = null;
    stopPill.classList.remove("show");
  }

  function speak(markdown, btn) {
    if (!canSpeak) return;
    synth.cancel();
    setListenState(speakingBtn, false);
    var text = speakable(markdown);
    if (!text) return;
    var list = chunks(text), i = 0;
    speakingBtn = btn || null;
    setListenState(speakingBtn, true);
    stopPill.classList.add("show");
    function next() {
      if (i >= list.length) { stopSpeaking(); return; }
      var u = new SpeechSynthesisUtterance(list[i++]);
      u.lang = (voice && voice.lang) || LANG;
      if (voice) u.voice = voice;
      u.rate = 1;
      u.onend = next;
      u.onerror = function () { stopSpeaking(); };
      synth.speak(u);
    }
    next();
  }

  /* ---------- Listen button + auto-read on every answer ---------- */
  var originalRender = window.renderMarkdown;
  if (typeof originalRender === "function" && canSpeak) {
    window.renderMarkdown = function (element, content) {
      originalRender.apply(this, arguments);
      try {
        element.dataset.raw = content;
        var bar = document.createElement("div");
        bar.className = "vz-actions";
        var btn = document.createElement("button");
        btn.type = "button";
        btn.className = "vz-listen";
        setListenState(btn, false);
        btn.addEventListener("click", function () {
          if (speakingBtn === btn) { stopSpeaking(); } else { speak(content, btn); }
        });
        bar.appendChild(btn);
        element.appendChild(bar);
        if (voiceAsked || autoRead) { voiceAsked = false; speak(content, btn); }
      } catch (e) { console.warn("Voice add-on:", e); }
    };
  }

  /* ---------- buttons next to Send ---------- */
  var parent = sendBtn.parentNode;

  if (canSpeak) {
    var spk = document.createElement("button");
    spk.type = "button";
    spk.className = "vz-btn" + (autoRead ? " on" : "");
    spk.innerHTML = ICON_SPK;
    function labelSpk() {
      spk.title = autoRead ? "Reading answers aloud: on (click to turn off)" : "Read answers aloud: off (click to turn on)";
      spk.setAttribute("aria-label", spk.title);
      spk.setAttribute("aria-pressed", autoRead ? "true" : "false");
    }
    labelSpk();
    spk.addEventListener("click", function () {
      autoRead = !autoRead;
      spk.classList.toggle("on", autoRead);
      try { localStorage.setItem(STORE_KEY, autoRead ? "1" : "0"); } catch (e) {}
      if (!autoRead) stopSpeaking();
      labelSpk();
      toast(autoRead ? "Answers will be read aloud." : "Read-aloud is off. Questions asked by voice are still read.");
    });
    parent.insertBefore(spk, sendBtn);
  }

  /* ---------- microphone ---------- */
  var mic = null;
  if (canListen) {
    mic = document.createElement("button");
    mic.type = "button";
    mic.className = "vz-btn";
    mic.innerHTML = ICON_MIC;
    mic.title = "Ask by voice";
    mic.setAttribute("aria-label", "Ask by voice");
    parent.insertBefore(mic, sendBtn);

    mic.addEventListener("click", function () {
      if (listening) { try { recognizer.stop(); } catch (e) {} return; }
      if (sendBtn.disabled) { toast("Please wait for the current answer to finish."); return; }
      stopSpeaking();
      startListening();
    });
  }

  function setListening(on) {
    listening = on;
    if (!mic) return;
    mic.classList.toggle("rec", on);
    mic.title = on ? "Listening... click to stop" : "Ask by voice";
    mic.setAttribute("aria-label", mic.title);
  }

  function startListening() {
    var heard = "";
    recognizer = new Recognition();
    recognizer.lang = LANG;
    recognizer.interimResults = true;
    recognizer.continuous = false;
    recognizer.maxAlternatives = 1;

    recognizer.onstart = function () { setListening(true); };

    recognizer.onresult = function (e) {
      var text = "";
      for (var i = 0; i < e.results.length; i++) text += e.results[i][0].transcript;
      heard = text.trim();
      input.value = heard;
      input.dispatchEvent(new Event("input"));
    };

    recognizer.onerror = function (e) {
      setListening(false);
      if (e.error === "not-allowed" || e.error === "service-not-allowed") {
        toast("Microphone is blocked. Click the lock icon in the address bar and allow the microphone.");
      } else if (e.error === "no-speech") {
        toast("I did not hear anything. Please try again.");
      } else if (e.error === "audio-capture") {
        toast("No microphone was found on this device.");
      } else if (e.error === "network") {
        toast("Voice needs an internet connection.");
      } else if (e.error !== "aborted") {
        toast("Voice input stopped (" + e.error + ").");
      }
    };

    recognizer.onend = function () {
      setListening(false);
      if (heard && typeof window.sendMessage === "function") {
        voiceAsked = true;
        window.sendMessage(heard);
      }
    };

    try { recognizer.start(); }
    catch (err) { setListening(false); toast("Could not start the microphone."); }
  }

  /* ---------- typing a new question stops the voice ---------- */
  form.addEventListener("submit", function () { voiceAsked = false; stopSpeaking(); }, true);
  window.addEventListener("beforeunload", function () { if (canSpeak) synth.cancel(); });
})();
