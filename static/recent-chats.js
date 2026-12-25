(function () {
  const STORAGE_KEY = "devantra_recent_chats_v1";
  const list = document.getElementById("recentChatList");
  const chat = document.getElementById("chat");
  const intro = document.getElementById("intro");
  let currentId = null;

  function getChats() {
    try {
      return JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");
    } catch {
      return [];
    }
  }

  function saveConversation(messages) {
    if (!Array.isArray(messages)) return;

    const copy = messages.map(m => ({
      role: m.role,
      content: m.content
    }));

    const firstUser = copy.find(m => m.role === "user");
    const lastMessage = copy[copy.length - 1];

    if (!firstUser || !lastMessage || lastMessage.role !== "assistant") return;

    const chats = getChats();
    const id = currentId || (Date.now().toString());
    currentId = id;

    const title = firstUser.content.trim().replace(/\s+/g, " ").slice(0, 55);

    const conversation = {
      id,
      title: title || "New conversation",
      messages: copy,
      updatedAt: Date.now()
    };

    const index = chats.findIndex(c => c.id === id);

    if (index >= 0) chats[index] = conversation;
    else chats.unshift(conversation);

    chats.sort((a, b) => b.updatedAt - a.updatedAt);

    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(chats.slice(0, 30)));
    } catch (error) {
      console.error("Could not save recent chats:", error);
    }

    renderList();
  }

  async function openConversation(conversation) {
    const history = window.devantraHistory;
    if (!history) return;

    currentId = conversation.id;
    history.splice(0, history.length, ...conversation.messages);

    chat.innerHTML = "";
    chat.classList.add("active");
    if (intro) intro.style.display = "none";

    for (const message of conversation.messages) {
      const row = document.createElement("div");
      row.className = "message " + message.role;

      const avatar = document.createElement("div");
      avatar.className = "avatar";
      avatar.textContent = message.role === "user" ? "You" : "D";

      const bubble = document.createElement("div");
      bubble.className = "bubble";

      row.appendChild(avatar);
      row.appendChild(bubble);
      chat.appendChild(row);

      if (message.role === "assistant" && window.renderMarkdown) {
        window.renderMarkdown(bubble, message.content);
        if (typeof window.renderMath === "function") {
          await window.renderMath(bubble);
        }
      } else {
        bubble.textContent = message.content;
      }
    }

    chat.scrollTop = chat.scrollHeight;
  }

  function renderList() {
    if (!list) return;

    list.innerHTML = "";
    const chats = getChats();

    if (!chats.length) {
      const empty = document.createElement("p");
      empty.textContent = "Your recent conversations will appear here.";
      list.appendChild(empty);
      return;
    }

    chats.forEach(conversation => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "recent-chat-item";
      button.textContent = conversation.title;
      button.title = conversation.title;
      button.addEventListener("click", () => openConversation(conversation));
      list.appendChild(button);
    });
  }

  window.saveDevantraConversation = saveConversation;
  renderList();
})();
