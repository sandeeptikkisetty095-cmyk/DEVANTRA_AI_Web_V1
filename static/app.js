
const form = document.getElementById("chatForm");
const input = document.getElementById("messageInput");
const chat = document.getElementById("chat");
const intro = document.getElementById("intro");
const sendButton = document.getElementById("sendButton");
const statusBox = document.querySelector(".status");
const statusText = document.getElementById("statusText");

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




