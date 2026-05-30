// Chatbot Widget - Reusable component
(function() {
  // Create chatbot widget HTML
  const chatbotHTML = `
    <div class="chatbot-widget">
      <button class="chatbot-button" id="chatbotToggle">
        <i class="fas fa-robot"></i>
      </button>
      <div class="chatbot-container" id="chatbotContainer">
        <div class="chatbot-header">
          <h3><i class="fas fa-robot"></i> AI Assistant</h3>
          <button class="chatbot-close" id="chatbotClose">
            <i class="fas fa-times"></i>
          </button>
        </div>
        <div class="chatbot-messages" id="chatbotMessages">
          <div class="message bot">
            <div class="message-content">
              Hello! I'm your Flood Rescue Assistant. I can help you with flood safety, rescue operations, and emergency preparedness. How can I assist you today?
            </div>
          </div>
        </div>
        <div class="chatbot-input-area">
          <input
            type="text"
            class="chatbot-input"
            id="chatbotInput"
            placeholder="Ask about flood safety..."
            autocomplete="off"
          />
          <button class="chatbot-send" id="chatbotSend">
            <i class="fas fa-paper-plane"></i>
          </button>
        </div>
      </div>
    </div>
  `;

  // Chatbot widget CSS
  const chatbotCSS = `
      .chatbot-widget {
        position: fixed;
        bottom: 20px;
        right: 20px;
        z-index: 1000;
      }

      .chatbot-button {
        width: 60px;
        height: 60px;
        border-radius: 50%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border: none;
        color: white;
        font-size: 1.5rem;
        cursor: pointer;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        transition: all 0.3s ease;
        display: flex;
        align-items: center;
        justify-content: center;
      }

      .chatbot-button:hover {
        transform: scale(1.1);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
      }

      .chatbot-container {
        position: fixed;
        bottom: 90px;
        right: 20px;
        width: 400px;
        height: 600px;
        background: white;
        border-radius: 15px;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
        display: none;
        flex-direction: column;
        z-index: 1001;
        overflow: hidden;
      }

      .chatbot-container.active {
        display: flex;
      }

      .chatbot-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 20px;
        display: flex;
        justify-content: space-between;
        align-items: center;
      }

      .chatbot-header h3 {
        margin: 0;
        font-size: 1.2rem;
      }

      .chatbot-close {
        background: none;
        border: none;
        color: white;
        font-size: 1.5rem;
        cursor: pointer;
        padding: 0;
        width: 30px;
        height: 30px;
        display: flex;
        align-items: center;
        justify-content: center;
      }

      .chatbot-close:hover {
        opacity: 0.8;
      }

      .chatbot-messages {
        flex: 1;
        overflow-y: auto;
        padding: 20px;
        background: #f8f9fa;
      }

      .message {
        margin-bottom: 15px;
        display: flex;
        flex-direction: column;
      }

      .message.user {
        align-items: flex-end;
      }

      .message.bot {
        align-items: flex-start;
      }

      .message-content {
        max-width: 80%;
        padding: 12px 16px;
        border-radius: 15px;
        word-wrap: break-word;
      }

      .message.user .message-content {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
      }

      .message.bot .message-content {
        background: white;
        color: #333;
        border: 1px solid #e0e0e0;
      }

      .message-content p {
        margin: 0 0 10px 0;
        line-height: 1.6;
      }

      .message-content p:last-child {
        margin-bottom: 0;
      }

      .message-content strong {
        color: #667eea;
        font-weight: 600;
      }

      .list-item {
        margin: 8px 0;
        padding-left: 5px;
        display: flex;
        align-items: flex-start;
        line-height: 1.6;
      }

      .list-number {
        font-weight: 600;
        color: #667eea;
        margin-right: 8px;
        min-width: 20px;
      }

      .bullet {
        color: #667eea;
        font-weight: bold;
        margin-right: 8px;
        min-width: 15px;
      }

      .list-text {
        flex: 1;
      }

      .message-list {
        margin: 10px 0;
      }

      .chatbot-input-area {
        padding: 20px;
        border-top: 1px solid #e0e0e0;
        display: flex;
        gap: 10px;
      }

      .chatbot-input {
        flex: 1;
        padding: 12px 16px;
        border: 2px solid #e0e0e0;
        border-radius: 25px;
        font-size: 0.95rem;
        outline: none;
      }

      .chatbot-input:focus {
        border-color: #667eea;
      }

      .chatbot-send {
        width: 45px;
        height: 45px;
        border-radius: 50%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border: none;
        color: white;
        cursor: pointer;
        display: flex;
        align-items: center;
        justify-content: center;
        transition: all 0.3s ease;
      }

      .chatbot-send:hover {
        transform: scale(1.05);
      }

      .chatbot-send:disabled {
        opacity: 0.5;
        cursor: not-allowed;
      }

      @media (max-width: 768px) {
        .chatbot-container {
          width: calc(100% - 40px);
          height: calc(100vh - 120px);
          bottom: 90px;
          right: 20px;
          left: 20px;
        }
      }
  `;

  // Initialize chatbot when DOM is ready
  function initChatbot() {
    // Add CSS
    if (!document.getElementById('chatbot-widget-styles')) {
      const styleElement = document.createElement('style');
      styleElement.id = 'chatbot-widget-styles';
      styleElement.textContent = chatbotCSS;
      document.head.appendChild(styleElement);
    }

    // Add HTML
    if (!document.querySelector('.chatbot-widget')) {
      document.body.insertAdjacentHTML('beforeend', chatbotHTML);
    }

    // Initialize functionality
    const chatbotToggle = document.getElementById("chatbotToggle");
    const chatbotContainer = document.getElementById("chatbotContainer");
    const chatbotClose = document.getElementById("chatbotClose");
    const chatbotInput = document.getElementById("chatbotInput");
    const chatbotSend = document.getElementById("chatbotSend");
    const chatbotMessages = document.getElementById("chatbotMessages");

    if (!chatbotToggle) return;

    chatbotToggle.addEventListener("click", () => {
      chatbotContainer.classList.toggle("active");
      if (chatbotContainer.classList.contains("active")) {
        chatbotInput.focus();
      }
    });

    chatbotClose.addEventListener("click", () => {
      chatbotContainer.classList.remove("active");
    });

    function formatMessage(text) {
      // Split by lines for better processing
      const lines = text.split('\n');
      let formatted = '';
      let inList = false;
      
      lines.forEach((line, index) => {
        line = line.trim();
        if (!line) {
          if (inList) {
            formatted += '</div>';
            inList = false;
          }
          formatted += '<br>';
          return;
        }
        
        // Check for numbered list items (1. **text** or 1. text)
        const numberedMatch = line.match(/^(\d+)\.\s+(.+)$/);
        if (numberedMatch) {
          if (!inList) {
            formatted += '<div class="message-list">';
            inList = true;
          }
          const content = numberedMatch[2].replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
          formatted += `<div class="list-item"><span class="list-number">${numberedMatch[1]}.</span><span class="list-text">${content}</span></div>`;
          return;
        }
        
        // Check for bullet points (* text or - text)
        const bulletMatch = line.match(/^[\*\-]\s+(.+)$/);
        if (bulletMatch) {
          if (!inList) {
            formatted += '<div class="message-list">';
            inList = true;
          }
          const content = bulletMatch[1].replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
          formatted += `<div class="list-item"><span class="bullet">•</span><span class="list-text">${content}</span></div>`;
          return;
        }
        
        // Close list if we were in one
        if (inList) {
          formatted += '</div>';
          inList = false;
        }
        
        // Regular paragraph text
        let paraText = line.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
        formatted += `<p>${paraText}</p>`;
      });
      
      // Close any open list
      if (inList) {
        formatted += '</div>';
      }
      
      return formatted || '<p>' + text + '</p>';
    }

    function addMessage(text, isUser) {
      const messageDiv = document.createElement("div");
      messageDiv.className = `message ${isUser ? "user" : "bot"}`;
      const contentDiv = document.createElement("div");
      contentDiv.className = "message-content";
      
      if (isUser) {
        contentDiv.textContent = text;
      } else {
        contentDiv.innerHTML = formatMessage(text);
      }
      
      messageDiv.appendChild(contentDiv);
      chatbotMessages.appendChild(messageDiv);
      chatbotMessages.scrollTop = chatbotMessages.scrollHeight;
    }

    async function sendMessage() {
      const message = chatbotInput.value.trim();
      if (!message) return;

      console.log("📤 [CHATBOT] Sending message to server:", message);
      addMessage(message, true);
      chatbotInput.value = "";
      chatbotSend.disabled = true;

      try {
        const requestBody = { message };
        console.log("📤 [CHATBOT] Request body:", JSON.stringify(requestBody));
        
        const response = await fetch("/chatbot", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(requestBody),
        });

        console.log("📥 [CHATBOT] Response status:", response.status);
        console.log("📥 [CHATBOT] Response headers:", Object.fromEntries(response.headers.entries()));

        // Check if response is JSON
        const contentType = response.headers.get("content-type");
        console.log("📥 [CHATBOT] Content-Type:", contentType);
        
        if (!contentType || !contentType.includes("application/json")) {
          const text = await response.text();
          console.error("❌ [CHATBOT] Non-JSON response received:", text);
          addMessage("Server error: Invalid response format. Please try again.", false);
          chatbotSend.disabled = false;
          return;
        }

        const result = await response.json();
        console.log("📥 [CHATBOT] Response data:", JSON.stringify(result, null, 2));
        chatbotSend.disabled = false;

        if (result.success) {
          console.log("✅ [CHATBOT] Success! Response text:", result.response);
          addMessage(result.response, false);
        } else {
          // Show the actual error message
          const errorMsg = result.error || "Sorry, I encountered an error. Please try again.";
          console.error("❌ [CHATBOT] Error in response:", errorMsg);
          console.error("❌ [CHATBOT] Full error object:", result);
          addMessage(`Error: ${errorMsg}`, false);
        }
      } catch (error) {
        chatbotSend.disabled = false;
        console.error("❌ [CHATBOT] Network/Exception error:", error);
        console.error("❌ [CHATBOT] Error stack:", error.stack);
        addMessage(`Network error: ${error.message}. Please check your connection.`, false);
      }
    }

    chatbotSend.addEventListener("click", sendMessage);
    chatbotInput.addEventListener("keypress", (e) => {
      if (e.key === "Enter") {
        sendMessage();
      }
    });
  }

  // Initialize when DOM is ready
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initChatbot);
  } else {
    initChatbot();
  }
})();

