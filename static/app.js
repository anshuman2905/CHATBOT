document.addEventListener("DOMContentLoaded", () => { 
  // ----------------------------
  // Chatbot Elements
  // ----------------------------
  const chatWindow = document.getElementById("chat-window");
  const chatInput = document.getElementById("chat-input");
  const chatSend = document.getElementById("chat-send");

  // Stable session id for conversation
  let sessionId = localStorage.getItem("chat_session_id");
  if (!sessionId) {
    sessionId = "sess-" + Math.random().toString(36).substring(2, 10);
    localStorage.setItem("chat_session_id", sessionId);
  }

  // Append messages to chat window
  function appendMessage(sender, message) {
    const msgDiv = document.createElement("div");
    msgDiv.className = sender === "You" ? "message user" : "message bot";
    msgDiv.textContent = message;
    chatWindow.appendChild(msgDiv);
    chatWindow.scrollTop = chatWindow.scrollHeight;
  }

  // ----------------------------
  // Send message to backend
  // ----------------------------
  async function sendMessage() {
    const message = chatInput.value.trim();
    if (!message) return;
    appendMessage("You", message);
    chatInput.value = "";
    chatSend.disabled = true;

    try {
      const response = await fetch("http://127.0.0.1:8000/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, session_id: sessionId })
      });

      const data = await response.json();
      appendMessage("Bot", data.reply || "No response from bot.");
    } catch (err) {
      appendMessage("Bot", "Error: Could not connect to chat server.");
      console.error(err);
    } finally {
      chatSend.disabled = false;
      chatInput.focus();
    }
  }

  // ----------------------------
  // Event listeners
  // ----------------------------
  chatSend.addEventListener("click", sendMessage);
  chatInput.addEventListener("keypress", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      sendMessage();
    }
  });
}); 