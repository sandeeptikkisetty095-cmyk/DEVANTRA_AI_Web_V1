const form = document.getElementById("chatForm");
const input = document.getElementById("messageInput");
const chat = document.getElementById("chat");
const intro = document.getElementById("intro");
const sendButton = document.getElementById("sendButton");
const statusBox = document.querySelector(".status");
const statusText = document.getElementById("statusText");

const history = [];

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
   (math is hidden from Markdown so that
   backslashes in \( \) and \[ \] survive)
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
      // 1. Hide math from Markdown
      const store = [];
      const stash = (m) => {
        store.push(m);
        return `@@MATH${store.length - 1}@@`;
      };

      const protectedText = content
        // display math \[ ... \] (may span lines, but never crosses a blank line)
        .replace(/\\\[(?:(?!\n\s*\n)[\s\S])+?\\\]/g, stash)
        // inline math \( ... \) (single line only)
        .replace(/\\\([^\n]+?\\\)/g, stash);

      // 2. Markdown, then sanitize
      const html = window.marked.parse(protectedText, {
        gfm: true,
        breaks: false
      });

      let safeHTML = window.DOMPurify.sanitize(html);

      // 3. Put math back (HTML-escaped, so it stays safe)
      safeHTML = safeHTML.replace(
        /@@MATH(\d+)@@/g,
        (_, i) => escapeHtml(store[Number(i)])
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


/* =========================================
   ADD CHAT MESSAGE
========================================= */

function addMessage(role, content) {
  chat.classList.add("active");
  intro.style.display = "none";

  const row = document.createElement("div");
  row.className = `message ${role}`;

  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = role === "assistant" ? "D" : "You";

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = content;

  row.append(avatar, bubble);

  chat.appendChild(row);

  row.scrollIntoView({
    behavior: "smooth",
    block: "end"
  });

  return bubble;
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
      statusBox.classList.add("ready");
      statusText.textContent =
        geminiReady ? "Gemini AI ready" : "AI ready";

    } else if (data.ollama === "connected") {
      statusText.textContent = "Model not installed";

    } else {
      statusText.textContent = "AI setup needed";
    }

  } catch (error) {
    statusText.textContent = "Server unavailable";
    console.error("Health check error:", error);
  }
}


/* =========================================
   SEND MESSAGE TO DEVANTRA
========================================= */

async function sendMessage(text) {
  const clean = text.trim();

  if (!clean || sendButton.disabled) {
    return;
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

    // Convert Markdown into safe HTML (math is protected inside).
    renderMarkdown(thinking, answer);

    // Render mathematical equations after Markdown.
    await renderMath(thinking);

    history.push({
      role: "assistant",
      content: answer
    });

  } catch (error) {
    thinking.textContent =
      `I couldn't answer just now. ${error.message}`;

    history.pop();

    console.error("DEVANTRA chat error:", error);

  } finally {
    sendButton.disabled = false;
    input.focus();
  }
}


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


/* DEVANTRA_ASK_FROM_HOME: question sent from the homepage ask bar or the library */
(function () {
  const q = new URLSearchParams(location.search).get("q");
  if (q && q.trim()) {
    history.replaceState(null, "", location.pathname);
    sendMessage(q.trim());
  }
})();
