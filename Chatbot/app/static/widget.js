(function () {
  const API_KEY = (window.CLINIC_CHAT_CONFIG && window.CLINIC_CHAT_CONFIG.apiKey) || "test-clinic-key-12345";
  const API = "http://localhost:8000";
  
  let history = [];
  let lang = "en";

  const btn = document.createElement("button");
  btn.id = "dc-chat-btn";
  btn.innerHTML = '<i class="fa-solid fa-comment-dots"></i>'; // Uses FontAwesome icon
  document.body.appendChild(btn);

  const box = document.createElement("div");
  box.id = "dc-chat-box";
  
  box.innerHTML = [
    '<div class="dc-header"><span>Al-Shifa Clinic</span><button id="dc-close-btn">&times;</button></div>',
    '<div class="dc-messages" id="dc-messages">',
    '  <div class="dc-msg bot">Hello! How can I help you today?</div>',
    '</div>',
    '<form class="dc-form" id="dc-form">',
    '  <input id="dc-input" placeholder="Type your message..." autocomplete="off"/>',
    '  <button type="submit"><i class="fa-solid fa-paper-plane"></i></button>',
    '</form>'
  ].join("");
  
  document.body.appendChild(box);
  box.style.display = "none";

  const msgs = box.querySelector("#dc-messages");
  const form = box.querySelector("#dc-form");
  const input = box.querySelector("#dc-input");
  const closeBtn = box.querySelector("#dc-close-btn");

  function addMsg(text, cls) {
    const d = document.createElement("div");
    d.className = "dc-msg " + cls;
    d.innerText = text;
    msgs.appendChild(d);
    msgs.scrollTop = msgs.scrollHeight;
  }

    function showTyping() {
    const d = document.createElement("div");
    d.className = "dc-msg bot typing-indicator";
    d.id = "dc-typing";
    // Changed to actual dots
    d.innerHTML = '<div class="dot"></div><div class="dot"></div><div class="dot"></div>';
    msgs.appendChild(d);
    msgs.scrollTop = msgs.scrollHeight;
  }

  function removeTyping() {
    const typing = document.getElementById("dc-typing");
    if (typing) typing.remove();
  }

  btn.onclick = function () {
    box.style.display = box.style.display === "none" ? "flex" : "none";
    input.focus();
  };

  closeBtn.onclick = function () {
    box.style.display = "none";
  };

  form.onsubmit = async function (e) {
    e.preventDefault();
    const text = input.value.trim();
    if (!text) return;
    
    addMsg(text, "user");
    input.value = "";
    input.disabled = true; // Prevent multiple sends while loading
    
    lang = /[\u0600-\u06FF]/.test(text) ? "ar" : "en";
    history.push({ role: "user", content: text });

    // Show typing animation
    showTyping();

    try {
      const res = await fetch(API + "/v1/chat", {
        method: "POST",
        headers: { 
          "Content-Type": "application/json",
          "X-API-Key": API_KEY 
        },
        body: JSON.stringify({ message: text, history: history, lang: lang }),
      });
      
      if (!res.ok) {
        removeTyping();
        addMsg("Error: Unable to connect to the assistant.", "bot");
        input.disabled = false;
        return;
      }
      
      const data = await res.json();
      
      // Simulate a slight delay so the typing indicator is visible
      setTimeout(() => {
        removeTyping();
        addMsg(data.reply, "bot");
        history.push({ role: "bot", content: data.reply });
        input.disabled = false;
        input.focus();
      }, 800); // 800ms delay
      
    } catch (err) {
      removeTyping();
      addMsg("Network error. Please try again.", "bot");
      input.disabled = false;
    }
  };
})();