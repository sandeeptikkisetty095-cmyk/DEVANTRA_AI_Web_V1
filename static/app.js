const form = document.getElementById("chatForm");
const input = document.getElementById("messageInput");
const chat = document.getElementById("chat");
const intro = document.getElementById("intro");
const sendButton = document.getElementById("sendButton");
const statusBox = document.querySelector(".status");
const statusText = document.getElementById("statusText");
const history = [];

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
  row.scrollIntoView({ behavior: "smooth", block: "end" });
  return bubble;
}

async function checkHealth() {
  try {
    const response = await fetch("/api/health");
    const data = await response.json();
    if (data.ollama === "connected" && data.available_models.some(m => m.startsWith(data.model))) {
      statusBox.classList.add("ready");
      statusText.textContent = "AI ready";
    } else if (data.ollama === "connected") {
      statusText.textContent = "Model not installed";
    } else {
      statusText.textContent = "AI setup needed";
    }
  } catch {
    statusText.textContent = "Server unavailable";
  }
}

async function sendMessage(text) {
  const clean = text.trim();
  if (!clean || sendButton.disabled) return;
  addMessage("user", clean);
  history.push({ role: "user", content: clean });
  input.value = "";
  input.style.height = "auto";
  sendButton.disabled = true;
  const thinking = addMessage("assistant", "Thinking...");
  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messages: history })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Something went wrong.");
    thinking.textContent = data.answer;
    history.push({ role: "assistant", content: data.answer });
  } catch (error) {
    thinking.textContent = `I couldn't answer just now. ${error.message}`;
    history.pop();
  } finally {
    sendButton.disabled = false;
    input.focus();
  }
}

form.addEventListener("submit", event => {
  event.preventDefault();
  sendMessage(input.value);
});
input.addEventListener("input", () => {
  input.style.height = "auto";
  input.style.height = Math.min(input.scrollHeight, 150) + "px";
});
document.querySelectorAll(".suggestion").forEach(button => {
  button.addEventListener("click", () => sendMessage(button.dataset.prompt));
});
checkHealth();
