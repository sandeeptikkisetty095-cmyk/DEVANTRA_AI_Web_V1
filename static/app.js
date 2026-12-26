
const form = document.getElementById("chatForm");
const input = document.getElementById("messageInput");
const chat = document.getElementById("chat");
const intro = document.getElementById("intro");
const sendButton = document.getElementById("sendButton");
const statusBox = document.querySelector(".status");
const statusText = document.getElementById("statusText");
// DEVANTRA sidebar toggle
const appShell = document.querySelector(".app-shell");
const sidebarToggle = document.getElementById("sidebarToggle");
const sidebarBackdrop = document.getElementById("sidebarBackdrop");
const mobileSidebarQuery = window.matchMedia("(max-width: 900px)");

function setSidebarOpen(open) {
  if (!appShell) return;

  appShell.classList.toggle("sidebar-open", mobileSidebarQuery.matches && open);
  appShell.classList.toggle("sidebar-collapsed", !mobileSidebarQuery.matches && !open);

  if (sidebarToggle) {
    sidebarToggle.setAttribute("aria-expanded", String(open));
    sidebarToggle.setAttribute("aria-label", open ? "Close sidebar" : "Open sidebar");
  }
}

function toggleSidebar() {
  const isOpen = mobileSidebarQuery.matches
    ? appShell?.classList.contains("sidebar-open")
    : !appShell?.classList.contains("sidebar-collapsed");

  setSidebarOpen(!isOpen);
}

sidebarToggle?.addEventListener("click", toggleSidebar);
sidebarBackdrop?.addEventListener("click", () => setSidebarOpen(false));

document.addEventListener("keydown", event => {
  if (event.key === "Escape") setSidebarOpen(false);
});

mobileSidebarQuery.addEventListener("change", () => setSidebarOpen(!mobileSidebarQuery.matches));

setSidebarOpen(!mobileSidebarQuery.matches);


const history = [];
window.devantraHistory = history;

// Send message when Enter is pressed
input.addEventListener("keydown", function (event) {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    form.requestSubmit();
  }
});


/* =========================================
   MATHEMATICAL EQUATION RENDERING
========================================= */

async function renderMath(element) {
  const deadline = Date.now() + 10000;

  while (
    typeof window.MathJax?.typesetPromise !== "function" &&
    Date.now() < deadline
  ) {
    await new Promise(resolve => setTimeout(resolve, 100));
  }

  if (typeof window.MathJax?.typesetPromise !== "function") {
    console.warn("MathJax did not load.");
    return;
  }

  try {
    await window.MathJax.typesetPromise([element]);
  } catch (error) {
    console.error("MathJax rendering failed:", error);
  }
}


/* =========================================
   MARKDOWN AND TABLE RENDERING
========================================= */

function escapeHtml(s) {
  return s
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function renderMarkdown(element, content) {
  if (
    window.marked &&
    typeof window.marked.parse === "function" &&
    window.DOMPurify &&
    typeof window.DOMPurify.sanitize === "function"
  ) {
    try {
      // 1. Hide mathematical equations from Markdown
      const store = [];

      const stash = (match) => {
        store.push(match);
        return `@@MATH${store.length - 1}@@`;
      };

      const protectedText = content
        // Display equations
        .replace(
          /\\\[(?:(?!\n\s*\n)[\s\S])+?\\\]/g,
          stash
        )
        // Inline equations
        .replace(/\\\([^\n]+?\\\)/g, stash);

      // 2. Convert Markdown into HTML
      const html = window.marked.parse(protectedText, {
        gfm: true,
        breaks: false
      });

      // 3. Sanitize HTML
      let safeHTML = window.DOMPurify.sanitize(html);

      // 4. Restore protected equations
      safeHTML = safeHTML.replace(
        /@@MATH(\d+)@@/g,
        (_, index) => escapeHtml(store[Number(index)])
      );

      element.innerHTML = safeHTML;

    } catch (error) {
      console.error("Markdown rendering failed:", error);
      element.textContent = content;
    }

  } else {
    console.warn("Markdown or DOMPurify library unavailable.");
    element.textContent = content;
  }
}

// Make Markdown rendering available to other scripts
window.renderMarkdown = renderMarkdown;


/* =========================================
   ADD CHAT MESSAGE
========================================= */

function addMessage(role, content) {
  chat.classList.add("active");
  intro.style.display = "none";
  document.querySelector(".assistant-main")?.classList.add("chat-started");

  const row = document.createElement("div");
  row.className = `message ${role}`;

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = content;

  row.append(bubble);

  chat.appendChild(row);

  row.scrollIntoView({
    behavior: "smooth",
    block: "end"
  });

  return bubble;
}


/* =========================================
   ACTIONS UNDER COMPLETED AI ANSWERS
========================================= */

function addAnswerToolbar(bubble, answer) {
  const row = bubble.closest(".message");
  if (!row || row.querySelector(".answer-toolbar")) return;

  const bar = document.createElement("div");
  bar.className = "answer-toolbar";

  const icons = {
    copy: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="8" y="8" width="13" height="13" rx="2"/><path d="M16 8V5a2 2 0 0 0-2-2H5a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h3"/></svg>',
    like: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M7 10v11H4a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2h3Z"/><path d="M7 10 12 3a2 2 0 0 1 2 2v5h5a2 2 0 0 1 2 2l-2 7a2 2 0 0 1-2 2H7"/></svg>',
    share: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="m8.7 10.7 6.6-4.4M8.7 13.3l6.6 4.4"/></svg>'
  };

  function makeButton(name, icon) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "answer-action";
    button.title = name;
    button.setAttribute("aria-label", name);
    button.innerHTML = icon;
    bar.appendChild(button);
    return button;
  }

  async function copyAnswer() {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(answer);
      } else {
        const field = document.createElement("textarea");
        field.value = answer;
        field.style.position = "fixed";
        field.style.opacity = "0";
        document.body.appendChild(field);
        field.select();
        const copied = document.execCommand("copy");
        field.remove();
        if (!copied) throw new Error("Copy was not successful.");
      }
      return true;
    } catch (error) {
      console.error("DEVANTRA copy error:", error);
      return false;
    }
  }

  const copyButton = makeButton("Copy", icons.copy);
  copyButton.addEventListener("click", async () => {
    const copied = await copyAnswer();
    copyButton.title = copied ? "Copied" : "Copy failed";
    copyButton.setAttribute("aria-label", copyButton.title);
  });

  const likeButton = makeButton("Like", icons.like);
  likeButton.setAttribute("aria-pressed", "false");
  likeButton.addEventListener("click", () => {
    const liked = likeButton.getAttribute("aria-pressed") !== "true";
    likeButton.setAttribute("aria-pressed", String(liked));
    likeButton.classList.toggle("is-active", liked);
    likeButton.title = liked ? "Liked" : "Like";
    likeButton.setAttribute("aria-label", likeButton.title);
  });

  const shareButton = makeButton("Share", icons.share);
  shareButton.addEventListener("click", async () => {
    if (navigator.share) {
      try {
        await navigator.share({
          title: "DEVANTRA AI answer",
          text: answer
        });
        shareButton.title = "Shared";
        return;
      } catch (error) {
        if (error.name === "AbortError") return;
      }
    }

    const copied = await copyAnswer();
    shareButton.title = copied ? "Copied to share" : "Share failed";
  });

  const readButton = bubble.__devantraReadButton;
  if (readButton) bar.appendChild(readButton);

  row.appendChild(bar);

  if (readButton && readButton.dataset.autoRead === "true") {
    readButton.dataset.autoRead = "false";
    readButton.click();
  }
}


/* =========================================
   CHECK BACKEND AND AI STATUS
========================================= */

async function checkHealth() {
  try {
    const response = await fetch("/api/health");

    if (!response.ok) {
      throw new Error("Health check failed.");
    }

    const data = await response.json();

    const geminiReady =
      data.ai_provider === "gemini" &&
      data.gemini === "configured";

    const ollamaReady =
      data.ollama === "connected" &&
      Array.isArray(data.available_models) &&
      data.available_models.some(
        model => model.startsWith(data.model)
      );

    if (geminiReady || ollamaReady) {
      if (statusBox) statusBox.classList.add("ready");

      if (statusText) {
        statusText.textContent =
          geminiReady ? "Gemini AI ready" : "AI ready";
      }

    } else if (data.ollama === "connected") {
      if (statusText) {
        statusText.textContent = "Model not installed";
      }

    } else {
      if (statusText) {
        statusText.textContent = "AI setup needed";
      }
    }

  } catch (error) {
    if (statusText) {
      statusText.textContent = "Server unavailable";
    }

    console.error("Health check error:", error);
  }
}


/* =========================================
   SEND MESSAGE TO DEVANTRA
========================================= */

async function sendMessage(text) {
  const clean = String(text || "").trim();

  if (!clean || sendButton.disabled) {
    return false;
  }

  addMessage("user", clean);

  history.push({
    role: "user",
    content: clean
  });

  input.value = "";
  input.style.height = "auto";

  sendButton.disabled = true;

  const thinking = addMessage("assistant", "Thinking...");

  let success = false;
  let finalAnswer = "";

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        messages: history
      })
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail || "Something went wrong."
      );
    }

    const answer =
      typeof data.answer === "string"
        ? data.answer
        : String(data.answer ?? "");

    // Render Markdown
    renderMarkdown(thinking, answer);

    // Render mathematical equations
    await renderMath(thinking);

    addAnswerToolbar(thinking, answer);

    history.push({
      role: "assistant",
      content: answer
    });
    if (typeof window.saveDevantraConversation === "function") {
      window.saveDevantraConversation(history);
    }

    finalAnswer = answer;
    success = true;

  } catch (error) {
    finalAnswer =
      `I couldn't answer just now. ${error.message}`;

    thinking.textContent = finalAnswer;

    history.pop();

    console.error("DEVANTRA chat error:", error);

  } finally {
    sendButton.disabled = false;
    input.focus();

    // Notify Voice Mode when the AI response is complete
    if (typeof window.onDevantraAnswer === "function") {
      window.onDevantraAnswer(finalAnswer, success);
    }
  }

  return success;
}


/* =========================================
   MAKE CHAT AVAILABLE TO VOICE MODE
========================================= */

window.sendMessage = sendMessage;


/* =========================================
   CHAT FORM EVENTS
========================================= */

form.addEventListener("submit", event => {
  event.preventDefault();
  sendMessage(input.value);
});


/* =========================================
   TEXTAREA AUTO RESIZE
========================================= */

input.addEventListener("input", () => {
  input.style.height = "auto";

  input.style.height =
    Math.min(input.scrollHeight, 150) + "px";
});


/* =========================================
   SUGGESTION BUTTONS
========================================= */

document.querySelectorAll(".suggestion").forEach(button => {
  button.addEventListener("click", () => {
    sendMessage(button.dataset.prompt);
  });
});


/* =========================================
   INITIALIZE DEVANTRA
========================================= */

checkHealth();


/* =========================================
   HOMEPAGE AND LIBRARY QUESTION SUPPORT
========================================= */

(function () {
  const q = new URLSearchParams(location.search).get("q");

  if (q && q.trim()) {
    history.replaceState(null, "", location.pathname);
    sendMessage(q.trim());
  }
})();








