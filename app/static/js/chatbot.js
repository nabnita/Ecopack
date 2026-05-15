"use strict";
document.addEventListener("DOMContentLoaded", () => {
  const input = document.getElementById("chat-input");
  const sendBtn = document.getElementById("send-btn");
  const messagesEl = document.getElementById("chat-messages");
  const quickBtns = document.querySelectorAll(".quick-prompt-btn");
  let sessionId = null;

  function getTimestamp() {
    return new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }

  function appendMessage(text, role) {
    const wrap = document.createElement("div");
    wrap.className = "chat-bubble " + role;
    if (role === "bot") {
      wrap.innerHTML = `<span class="bot-message-text">${escapeHtml(text)}</span><div class="chat-timestamp">${getTimestamp()}</div>`;
    } else {
      wrap.innerHTML = `${escapeHtml(text)}<div class="chat-timestamp">${getTimestamp()}</div>`;
    }
    messagesEl.appendChild(wrap);
    messagesEl.scrollTop = messagesEl.scrollHeight;
    return wrap;
  }

  function appendTyping() {
    const wrap = document.createElement("div");
    wrap.className = "chat-bubble bot typing";
    wrap.id = "typing-indicator";
    wrap.innerHTML = `<span class="typing-dot"></span><span class="typing-dot"></span><span class="typing-dot"></span>`;
    messagesEl.appendChild(wrap);
    messagesEl.scrollTop = messagesEl.scrollHeight;
    return wrap;
  }

  function escapeHtml(str) {
    return str.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/\n/g,"<br>");
  }

  async function sendMessage(text) {
    if (!text.trim()) return;
    appendMessage(text, "user");
    input.value = "";
    sendBtn.disabled = true;
    const typingEl = appendTyping();
    try {
      const data = await apiPost("/api/chat", { message: text, session_id: sessionId });
      sessionId = data.session_id;
      typingEl.remove();
      appendMessage(data.reply, "bot");
    } catch (err) {
      typingEl.remove();
      appendMessage("Sorry, I encountered an error. Please try again.", "bot");
      showNotification(err.message, "error");
    } finally {
      sendBtn.disabled = false;
      input.focus();
    }
  }

  sendBtn.addEventListener("click", () => sendMessage(input.value));
  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendMessage(input.value); }
  });
  quickBtns.forEach((btn) => {
    btn.addEventListener("click", () => sendMessage(btn.dataset.prompt));
  });

  // Auto-greet
  setTimeout(() => {
    appendMessage("👋 Hi! I'm EcoBot, your sustainable packaging expert. Ask me anything about packaging materials, eco scores, or what-if scenarios!", "bot");
  }, 400);
});
