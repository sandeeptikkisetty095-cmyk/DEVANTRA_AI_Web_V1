/* DEVANTRA: "+" menu beside the chat box. Loads after app.js / voice.js / video.js. */
(function () {
  var form = document.getElementById("chatForm");
  var input = document.getElementById("messageInput");
  if (!form || !input || document.getElementById("plusButton")) return;

  var css = document.createElement("style");
  css.textContent =
    ".px-btn{flex:none;width:44px;height:44px;border-radius:50%;display:inline-grid;place-items:center;margin-right:8px;" +
    "border:1px solid rgba(150,200,240,.32);background:rgba(150,200,240,.07);color:#cfe6f5;cursor:pointer;padding:0;" +
    "transition:background .2s,transform .2s}" +
    ".px-btn:hover{background:rgba(150,200,240,.16)}.px-btn svg{width:20px;height:20px}" +
    ".px-btn.open{transform:rotate(45deg);background:rgba(88,201,243,.18);border-color:#58c9f3;color:#58c9f3}" +
    ".px-menu{position:absolute;left:0;bottom:calc(100% + 10px);z-index:85;width:min(380px,92vw);max-height:60vh;overflow:auto;" +
    "padding:8px;border-radius:16px;background:#0b2234;border:1px solid rgba(88,201,243,.35);" +
    "box-shadow:0 18px 50px rgba(0,0,0,.55);display:none}" +
    ".px-menu.show{display:block}" +
    ".px-item{display:flex;align-items:center;gap:12px;width:100%;text-align:left;padding:10px 12px;border:0;border-radius:10px;" +
    "background:transparent;color:#eaf6ff;font:inherit;cursor:pointer}" +
    ".px-item:hover:not([disabled]){background:rgba(88,201,243,.13)}" +
    ".px-item[disabled]{opacity:.5;cursor:not-allowed}" +
    ".px-item svg{flex:none;width:20px;height:20px;color:#58c9f3}" +
    ".px-t{font-size:14.5px}.px-d{font-size:12.5px;color:#8fb4cc;margin-left:6px}" +
    ".px-soon{margin-left:auto;font-size:11px;padding:2px 8px;border-radius:99px;background:rgba(150,200,240,.15);color:#bde5ff}" +
    ".px-sep{height:1px;background:rgba(150,200,240,.15);margin:6px 4px}" +
    ".px-link{display:none;gap:8px;padding:8px 12px 10px}.px-link.show{display:flex}" +
    ".px-link input{flex:1;min-width:0;padding:9px 12px;border-radius:10px;border:1px solid rgba(150,200,240,.35);" +
    "background:#061826;color:#eaf6ff;font:inherit;font-size:14px}" +
    ".px-link button{padding:9px 14px;border:0;border-radius:10px;background:#2FA0C6;color:#061826;font-weight:600;cursor:pointer}";
  document.head.appendChild(css);

  var I = function (d) {
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">' + d + "</svg>";
  };
  var ICON = {
    plus: I('<path d="M12 5v14M5 12h14"/>'),
    yt: I('<rect x="3" y="6" width="18" height="12" rx="3"/><path d="m10 9.5 5 2.5-5 2.5z"/>'),
    up: I('<path d="M12 16V4m0 0-4 4m4-4 4 4M5 20h14"/>'),
    doc: I('<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v5h4"/>'),
    book: I('<path d="M5 4h10a3 3 0 0 1 3 3v13H8a3 3 0 0 1-3-3z"/><path d="M5 17a3 3 0 0 1 3-3h10"/>'),
    teach: I('<circle cx="9" cy="8" r="3.2"/><path d="M3 20a6 6 0 0 1 12 0M16 11h5M18.5 8.5v5"/>'),
    play: I('<circle cx="12" cy="12" r="9"/><path d="m10 8.5 5 3.5-5 3.5z"/>'),
    mic: I('<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3"/>'),
    spk: I('<path d="M4 9v6h4l5 4V5L8 9H4Z"/><path d="M16.5 8.5a5 5 0 0 1 0 7"/>')
  };

  if (getComputedStyle(form).position === "static") form.style.position = "relative";

  var btn = document.createElement("button");
  btn.type = "button"; btn.id = "plusButton"; btn.className = "px-btn";
  btn.innerHTML = ICON.plus; btn.title = "Add or open tools"; btn.setAttribute("aria-label", "Add or open tools");
  btn.setAttribute("aria-haspopup", "true"); btn.setAttribute("aria-expanded", "false");
  form.insertBefore(btn, form.firstChild);

  var menu = document.createElement("div");
  menu.className = "px-menu"; menu.setAttribute("role", "menu");
  form.appendChild(menu);

  var linkRow = document.createElement("div");
  linkRow.className = "px-link";
  linkRow.innerHTML = '<input type="url" placeholder="Paste a public YouTube link" aria-label="YouTube link"><button type="button">Add</button>';

  function item(icon, title, desc, onClick, soon) {
    var b = document.createElement("button");
    b.type = "button"; b.className = "px-item"; b.setAttribute("role", "menuitem");
    b.innerHTML = icon + '<span><span class="px-t">' + title + '</span><span class="px-d">' + desc + "</span></span>" +
      (soon ? '<span class="px-soon">Soon</span>' : "");
    if (soon) b.disabled = true; else b.addEventListener("click", onClick);
    menu.appendChild(b); return b;
  }
  function sep() { var s = document.createElement("div"); s.className = "px-sep"; menu.appendChild(s); }
  function close() { menu.classList.remove("show"); btn.classList.remove("open"); btn.setAttribute("aria-expanded", "false"); }
  function open() { menu.classList.add("show"); btn.classList.add("open"); btn.setAttribute("aria-expanded", "true"); }
  function clickOther(match) {
    var all = form.querySelectorAll("button.vz-btn"), i;
    for (i = 0; i < all.length; i++) if ((all[i].title || "").toLowerCase().indexOf(match) === 0) { all[i].click(); return true; }
    return false;
  }

  item(ICON.yt, "Ask about a video", "public YouTube link", function () {
    linkRow.classList.add("show"); var f = linkRow.querySelector("input"); f.focus();
  });
  menu.appendChild(linkRow);
  item(ICON.up, "Upload a video", "your own lecture", null, true);
  item(ICON.doc, "Upload notes or PDF", "", null, true);
  sep();
  item(ICON.book, "Subject Library", "verified topics", function () { location.href = "/library"; });
  item(ICON.teach, "Ask an experienced teacher", "", null, true);
  item(ICON.play, "Watch videos on this topic", "", null, true);
  sep();
  item(ICON.mic, "Ask by voice", "speak your question", function () { close(); if (!clickOther("ask by voice")) alert("Voice input needs Chrome or Edge."); });
  item(ICON.spk, "Read answers aloud", "turn on or off", function () { close(); if (!clickOther("read")) alert("Read-aloud is not available in this browser."); });

  function addLink() {
    var f = linkRow.querySelector("input"), v = f.value.trim();
    if (!/^https?:\/\/(www\.|m\.)?(youtube\.com|youtu\.be)\//i.test(v)) { f.style.borderColor = "#ff6b5a"; return; }
    f.style.borderColor = ""; f.value = "";
    input.value = v + " " + (input.value || "");
    linkRow.classList.remove("show"); close();
    input.focus();
    input.dispatchEvent(new Event("input", { bubbles: true }));
    try { input.setSelectionRange(input.value.length, input.value.length); } catch (e) {}
  }
  linkRow.querySelector("button").addEventListener("click", addLink);
  linkRow.querySelector("input").addEventListener("keydown", function (e) {
    if (e.key === "Enter") { e.preventDefault(); e.stopPropagation(); addLink(); }
  });

  btn.addEventListener("click", function (e) { e.stopPropagation(); menu.classList.contains("show") ? close() : open(); });
  document.addEventListener("click", function (e) { if (!menu.contains(e.target) && e.target !== btn) close(); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") close(); });
})();
