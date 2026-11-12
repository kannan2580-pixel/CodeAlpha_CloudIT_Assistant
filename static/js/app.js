/**
 * AI Cloud & IT Support Assistant - Frontend JavaScript Client (Phase 10)
 * 
 * Features:
 * - Asynchronous Fetch API POST communication with Flask endpoint /chat
 * - In-memory and SQLite-backed persistent conversation sessions (Phase 7)
 * - Animated typing and status indicators
 * - Enhanced Markdown rendering with syntax-highlighted code blocks & one-click copy buttons (Phase 10)
 * - Message action controls: Copy response, Regenerate response, Speak (TTS), Thumbs up/down feedback (Phase 10)
 * - Document attachment & QA upload: PDF, TXT, MD validation, preview pill, deletion (Phase 10)
 * - Browser-native Speech-to-Text (STT) and Text-to-Speech (TTS) with zero external APIs (Phase 10)
 * - Interactive SVG Architecture Diagram Viewer & Fullscreen Modal (Phase 8)
 * - Responsive off-canvas mobile sidebar drawer navigation
 * - Toast notification feedback system (Phase 10)
 * - 100% Vanilla JavaScript, zero external paid dependencies
 */

document.addEventListener("DOMContentLoaded", () => {
  // =========================================================================
  // DOM ELEMENT REFERENCES
  // =========================================================================
  const chatForm = document.getElementById("chatForm");
  const chatInput = document.getElementById("chatInput");
  const sendBtn = document.getElementById("sendBtn");
  const messagesList = document.getElementById("messagesList");
  const messagesViewport = document.getElementById("messagesViewport");
  const welcomeScreen = document.getElementById("welcomeScreen");
  const typingIndicator = document.getElementById("typingIndicator");
  const newChatBtn = document.getElementById("newChatBtn") || document.getElementById("clearChatBtn");
  const headerClearBtn = document.getElementById("headerClearBtn");
  const headerRenameBtn = document.getElementById("headerRenameBtn");
  const headerDeleteBtn = document.getElementById("headerDeleteBtn");
  const activeConvTitle = document.getElementById("activeConvTitle");
  const conversationsList = document.getElementById("conversationsList");
  const convCountBadge = document.getElementById("convCountBadge");
  const menuToggle = document.getElementById("menuToggle");
  const sidebar = document.getElementById("sidebar");
  const sidebarBackdrop = document.getElementById("sidebarBackdrop");
  const toggleOnlineBtn = document.getElementById("toggleOnlineBtn");
  const onlineToggleLabel = document.getElementById("onlineToggleLabel");
  const typingLabel = document.querySelector(".typing-label");

  // Phase 10 DOM References (Attachments, Voice, Feedback, Toasts)
  const attachBtn = document.getElementById("attachBtn");
  const fileInput = document.getElementById("fileInput");
  const attachmentPreview = document.getElementById("attachmentPreview");
  const attachmentName = document.getElementById("attachmentName");
  const attachmentSize = document.getElementById("attachmentSize");
  const attachmentIcon = document.getElementById("attachmentIcon");
  const attachmentRemoveBtn = document.getElementById("attachmentRemoveBtn");
  const micBtn = document.getElementById("micBtn");
  const documentsList = document.getElementById("documentsList");
  const docCountBadge = document.getElementById("docCountBadge");
  const toastContainer = document.getElementById("toastContainer");

  // =========================================================================
  // STATE MANAGEMENT
  // =========================================================================
  let isOnlineEnabled = true;
  let currentConversationId = localStorage.getItem("cloud_assistant_active_conv") || null;
  let currentConversationTitle = "New Chat";
  const chatSessionHistory = [];
  let activeDocument = null;
  let isRecordingVoice = false;

  // =========================================================================
  // TOAST NOTIFICATIONS (Phase 10)
  // =========================================================================
  function showToast(message, type = "info") {
    if (!toastContainer) return;
    const toast = document.createElement("div");
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    toastContainer.appendChild(toast);

    setTimeout(() => {
      toast.style.opacity = "0";
      toast.style.transform = "translateY(12px)";
      setTimeout(() => toast.remove(), 250);
    }, 3200);
  }

  // =========================================================================
  // ONLINE DOCUMENTATION SEARCH TOGGLE
  // =========================================================================
  if (toggleOnlineBtn) {
    toggleOnlineBtn.addEventListener("click", () => {
      isOnlineEnabled = !isOnlineEnabled;
      toggleOnlineBtn.classList.toggle("active", isOnlineEnabled);
      if (onlineToggleLabel) {
        onlineToggleLabel.textContent = isOnlineEnabled ? "Live Official Docs: ON" : "Live Official Docs: OFF";
      }
      showToast(isOnlineEnabled ? "Official live documentation enabled" : "Official live documentation disabled", "info");
    });
  }

  // Update sidebar status badge from /llm/status
  async function updateLLMStatusBadge() {
    try {
      const resp = await fetch("/llm/status");
      if (resp.ok) {
        const st = await resp.json();
        const badge = document.querySelector(".badge-status");
        if (badge) {
          if (st.external_llm_configured) {
            badge.textContent = `LLM Active • ${st.model || st.active_provider}`;
            badge.style.backgroundColor = "rgba(139, 92, 246, 0.2)";
            badge.style.color = "#c084fc";
          } else {
            badge.textContent = "Local AI • Offline";
          }
        }
      }
    } catch (e) {
      // Ignore network errors on initial badge fetch
    }
  }
  updateLLMStatusBadge();

  // =========================================================================
  // CONVERSATION MANAGEMENT & PERSISTENCE (Phase 7)
  // =========================================================================
  async function loadConversations() {
    try {
      const resp = await fetch("/api/conversations");
      if (!resp.ok) return;
      const data = await resp.json();
      const conversations = data.conversations || [];

      if (convCountBadge) {
        convCountBadge.textContent = conversations.length;
      }

      if (!conversationsList) return;
      conversationsList.innerHTML = "";

      if (conversations.length === 0) {
        conversationsList.innerHTML = '<div class="empty-conv-notice">No conversations yet</div>';
        if (!currentConversationId) {
          await createNewConversation("New Conversation", false);
        }
        return;
      }

      conversations.forEach((conv) => {
        const item = document.createElement("div");
        item.className = `conversation-item ${conv.id === currentConversationId ? "active" : ""}`;
        item.setAttribute("data-conv-id", conv.id);

        item.innerHTML = `
          <div class="conv-item-main" title="${escapeHtml(conv.title)}">
            <span class="conv-item-icon">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
              </svg>
            </span>
            <span class="conv-item-title">${escapeHtml(conv.title)}</span>
          </div>
          <div class="conv-item-actions">
            <button class="conv-item-btn rename" data-action="rename" title="Rename conversation">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 20h9"></path>
                <path d="M16.5 3.5a2.121 2.121 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5z"></path>
              </svg>
            </button>
            <button class="conv-item-btn delete" data-action="delete" title="Delete conversation">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="18" y1="6" x2="6" y2="18"></line>
                <line x1="6" y1="6" x2="18" y2="18"></line>
              </svg>
            </button>
          </div>
        `;

        item.addEventListener("click", (e) => {
          const actionBtn = e.target.closest(".conv-item-btn");
          if (actionBtn) {
            e.stopPropagation();
            const action = actionBtn.getAttribute("data-action");
            if (action === "rename") {
              renameConversation(conv.id, conv.title);
            } else if (action === "delete") {
              deleteConversation(conv.id);
            }
            return;
          }
          selectConversation(conv.id);
          closeMobileSidebar();
        });

        conversationsList.appendChild(item);
      });

      // Ensure active conversation is selected
      const exists = conversations.some((c) => c.id === currentConversationId);
      if (!exists && conversations.length > 0) {
        selectConversation(conversations[0].id);
      } else if (currentConversationId) {
        const active = conversations.find((c) => c.id === currentConversationId);
        if (active && activeConvTitle) {
          activeConvTitle.textContent = active.title;
        }
      }
    } catch (e) {
      console.error("Error loading conversations:", e);
    }
  }

  async function selectConversation(convId) {
    if (!convId) return;
    currentConversationId = convId;
    localStorage.setItem("cloud_assistant_active_conv", convId);

    document.querySelectorAll(".conversation-item").forEach((el) => {
      el.classList.toggle("active", el.getAttribute("data-conv-id") === convId);
    });

    try {
      const resp = await fetch(`/api/conversations/${convId}`);
      if (!resp.ok) return;
      const data = await resp.json();
      const conv = data.conversation;
      const messages = data.messages || [];

      currentConversationTitle = conv.title || "New Chat";
      if (activeConvTitle) {
        activeConvTitle.textContent = currentConversationTitle;
      }

      messagesList.innerHTML = "";
      chatSessionHistory.length = 0;

      if (messages.length === 0) {
        if (welcomeScreen) welcomeScreen.classList.remove("hidden");
      } else {
        if (welcomeScreen) welcomeScreen.classList.add("hidden");
        messages.forEach((msg) => {
          appendMessage(msg.sender, msg.content, {
            confidence: msg.confidence,
            tag: msg.tag,
            domain: msg.domain,
            source_type: msg.source_type,
            sources: msg.sources,
            online_sources: msg.online_sources,
            llm_provider: msg.llm_provider,
            has_external_llm: msg.has_external_llm,
            is_fallback: msg.is_fallback,
            diagram: msg.diagram,
            user_query: msg.sender === "user" ? msg.content : undefined,
          }, false);
        });
      }
      scrollToBottom();
    } catch (e) {
      console.error("Error selecting conversation:", e);
    }
  }

  async function createNewConversation(title = "New Conversation", focus = true) {
    try {
      const resp = await fetch("/api/conversations", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title }),
      });
      if (resp.ok) {
        const data = await resp.json();
        const conv = data.conversation;
        await selectConversation(conv.id);
        await loadConversations();
        showToast("Started a new conversation", "info");
        if (focus) {
          chatInput.focus();
          closeMobileSidebar();
        }
      }
    } catch (e) {
      console.error("Error creating conversation:", e);
    }
  }

  async function renameConversation(convId, currentTitle) {
    const newTitle = prompt("Enter new title for this conversation:", currentTitle || "");
    if (!newTitle || !newTitle.trim() || newTitle.trim() === currentTitle) return;

    try {
      const resp = await fetch(`/api/conversations/${convId}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title: newTitle.trim() }),
      });
      if (resp.ok) {
        if (convId === currentConversationId && activeConvTitle) {
          activeConvTitle.textContent = newTitle.trim();
        }
        await loadConversations();
        showToast("Conversation renamed", "success");
      }
    } catch (e) {
      console.error("Error renaming conversation:", e);
    }
  }

  async function deleteConversation(convId) {
    if (!confirm("Are you sure you want to delete this conversation?")) return;

    try {
      const resp = await fetch(`/api/conversations/${convId}`, {
        method: "DELETE",
      });
      if (resp.ok) {
        if (convId === currentConversationId) {
          currentConversationId = null;
          localStorage.removeItem("cloud_assistant_active_conv");
        }
        await loadConversations();
        showToast("Conversation deleted", "info");
      }
    } catch (e) {
      console.error("Error deleting conversation:", e);
    }
  }

  async function clearCurrentConversation() {
    if (!currentConversationId) return;
    if (!confirm("Clear all messages in this conversation?")) return;

    try {
      const resp = await fetch(`/api/conversations/${currentConversationId}/clear`, {
        method: "POST",
      });
      if (resp.ok) {
        messagesList.innerHTML = "";
        chatSessionHistory.length = 0;
        if (welcomeScreen) welcomeScreen.classList.remove("hidden");
        await loadConversations();
        showToast("Conversation cleared", "info");
      }
    } catch (e) {
      console.error("Error clearing conversation:", e);
    }
  }

  // =========================================================================
  // HELPER: Auto-scroll messages container to bottom
  // =========================================================================
  function scrollToBottom() {
    requestAnimationFrame(() => {
      messagesViewport.scrollTop = messagesViewport.scrollHeight;
    });
  }

  function escapeHtml(str) {
    if (!str) return "";
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  // =========================================================================
  // HELPER: Format message text (Markdown rendering with Code Blocks & Copy)
  // =========================================================================
  function formatMessageText(text) {
    if (!text) return "";

    // Step 1: Escape HTML to prevent injection
    let escaped = text
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");

    // Step 2: Format fenced code blocks: ```lang\ncode``` with code header & copy button
    escaped = escaped.replace(/```([a-zA-Z0-9_\-\.]*)\n?([\s\S]*?)```/g, (match, lang, codeContent) => {
      const language = (lang || "code").trim();
      const codeTrimmed = codeContent.trim();
      return `
        <div class="code-block-wrapper">
          <div class="code-header">
            <span class="code-lang-tag">${language}</span>
            <button type="button" class="btn-copy-code" title="Copy code snippet">
              <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
                <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
              </svg>
              <span>Copy</span>
            </button>
          </div>
          <pre><code class="language-${language}">${codeTrimmed}</code></pre>
        </div>
      `;
    });

    // Step 3: Format inline code: `code`
    escaped = escaped.replace(/`([^`]+)`/g, "<code>$1</code>");

    // Step 4: Format bold text: **text**
    escaped = escaped.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");

    // Step 5: Format bullet points: lines starting with • or -
    const lines = escaped.split("\n");
    const formattedLines = [];
    let inList = false;

    for (const line of lines) {
      const trimmed = line.trim();
      if (trimmed.startsWith("•") || trimmed.startsWith("- ")) {
        if (!inList) {
          formattedLines.push("<ul>");
          inList = true;
        }
        const itemContent = trimmed.replace(/^[•\-]\s*/, "");
        formattedLines.push(`<li>${itemContent}</li>`);
      } else {
        if (inList) {
          formattedLines.push("</ul>");
          inList = false;
        }
        if (trimmed.length > 0) {
          formattedLines.push(`<p>${line}</p>`);
        }
      }
    }

    if (inList) {
      formattedLines.push("</ul>");
    }

    return formattedLines.join("");
  }

  // =========================================================================
  // TEXT-TO-SPEECH (TTS) - Browser-Native Web Speech API (Phase 10)
  // =========================================================================
  function cleanTextForSpeech(raw) {
    return raw
      .replace(/```[\s\S]*?```/g, "Code block omitted.")
      .replace(/`([^`]+)`/g, "$1")
      .replace(/\*\*([^*]+)\*\*/g, "$1")
      .replace(/[*_~#]/g, "")
      .replace(/https?:\/\/\S+/g, "")
      .replace(/[📄📕🌐✨🛡️⚡ℹ️💡•]/g, "")
      .trim();
  }

  function toggleSpeakMessage(text, buttonElement) {
    if (!("speechSynthesis" in window)) {
      showToast("Text-to-Speech is not supported in this browser.", "error");
      return;
    }

    if (window.speechSynthesis.speaking) {
      window.speechSynthesis.cancel();
      document.querySelectorAll(".btn-msg-action.speaking").forEach(b => b.classList.remove("speaking"));
      if (buttonElement && buttonElement.dataset.speaking === "true") {
        buttonElement.dataset.speaking = "false";
        return;
      }
    }

    const clean = cleanTextForSpeech(text);
    if (!clean) return;

    const utterance = new SpeechSynthesisUtterance(clean);
    utterance.rate = 1.0;
    utterance.pitch = 1.0;
    utterance.lang = "en-US";

    if (buttonElement) {
      buttonElement.classList.add("speaking");
      buttonElement.dataset.speaking = "true";
      utterance.onend = () => {
        buttonElement.classList.remove("speaking");
        buttonElement.dataset.speaking = "false";
      };
      utterance.onerror = () => {
        buttonElement.classList.remove("speaking");
        buttonElement.dataset.speaking = "false";
      };
    }

    window.speechSynthesis.speak(utterance);
  }

  // =========================================================================
  // MESSAGE ACTIONS BAR (Copy, Regenerate, Speak, Feedback) (Phase 10)
  // =========================================================================
  function createMessageActionBar(text, rawUserQuery) {
    const bar = document.createElement("div");
    bar.className = "message-actions-bar";

    // 1. Copy Full Response
    const btnCopy = document.createElement("button");
    btnCopy.type = "button";
    btnCopy.className = "btn-msg-action";
    btnCopy.title = "Copy full response to clipboard";
    btnCopy.innerHTML = `
      <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
        <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
      </svg>
      <span>Copy</span>
    `;
    btnCopy.addEventListener("click", () => {
      navigator.clipboard.writeText(text).then(() => {
        const span = btnCopy.querySelector("span");
        if (span) span.textContent = "Copied!";
        showToast("Response copied to clipboard!", "success");
        setTimeout(() => {
          if (span) span.textContent = "Copy";
        }, 2000);
      }).catch(() => {
        showToast("Failed to copy response.", "error");
      });
    });
    bar.appendChild(btnCopy);

    // 2. Regenerate Response
    const btnRegen = document.createElement("button");
    btnRegen.type = "button";
    btnRegen.className = "btn-msg-action";
    btnRegen.title = "Regenerate answer";
    btnRegen.innerHTML = `
      <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"></path>
        <path d="M21 3v5h-5"></path>
        <path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"></path>
        <path d="M8 16H3v5"></path>
      </svg>
      <span>Regenerate</span>
    `;
    btnRegen.addEventListener("click", () => {
      let queryToReplay = rawUserQuery;
      if (!queryToReplay) {
        for (let i = chatSessionHistory.length - 1; i >= 0; i--) {
          if (chatSessionHistory[i].sender === "user") {
            queryToReplay = chatSessionHistory[i].text;
            break;
          }
        }
      }
      if (queryToReplay) {
        showToast("Regenerating response...", "info");
        handleSendMessage(queryToReplay);
      } else {
        showToast("No query found to regenerate.", "error");
      }
    });
    bar.appendChild(btnRegen);

    // 3. Speak (Text-to-Speech)
    const btnSpeak = document.createElement("button");
    btnSpeak.type = "button";
    btnSpeak.className = "btn-msg-action";
    btnSpeak.title = "Listen to response";
    btnSpeak.innerHTML = `
      <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
        <path d="M15.54 8.46a5 5 0 0 1 0 7.07"></path>
        <path d="M19.07 4.93a10 10 0 0 1 0 14.14"></path>
      </svg>
      <span>Speak</span>
    `;
    btnSpeak.addEventListener("click", () => toggleSpeakMessage(text, btnSpeak));
    bar.appendChild(btnSpeak);

    // 4. Thumbs Up Feedback
    const btnThumbsUp = document.createElement("button");
    btnThumbsUp.type = "button";
    btnThumbsUp.className = "btn-msg-action";
    btnThumbsUp.title = "Helpful answer";
    btnThumbsUp.innerHTML = `
      <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M14 9V5a3 3 0 0 0-3-3l-4 9v11h11.28a2 2 0 0 0 2-1.7l1.38-9a2 2 0 0 0-2-2.3zM7 22H4a2 2 0 0 1-2-2v-7a2 2 0 0 1 2-2h3"></path>
      </svg>
    `;
    btnThumbsUp.addEventListener("click", async () => {
      try {
        const resp = await fetch("/api/feedback", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            conversation_id: currentConversationId,
            feedback: "thumbs_up",
            message_content: text.slice(0, 100),
          }),
        });
        if (resp.ok) {
          btnThumbsUp.classList.add("active-feedback");
          btnThumbsDown.classList.remove("active-feedback");
          showToast("Thank you for your feedback!", "success");
        }
      } catch (err) {
        showToast("Could not record feedback", "error");
      }
    });
    bar.appendChild(btnThumbsUp);

    // 5. Thumbs Down Feedback
    const btnThumbsDown = document.createElement("button");
    btnThumbsDown.type = "button";
    btnThumbsDown.className = "btn-msg-action";
    btnThumbsDown.title = "Not helpful";
    btnThumbsDown.innerHTML = `
      <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
        <path d="M10 15v4a3 3 0 0 0 3 3l4-9V2H5.72a2 2 0 0 0-2 1.7l-1.38 9a2 2 0 0 0 2 2.3zm7-13h3a2 2 0 0 1 2 2v7a2 2 0 0 1-2 2h-3"></path>
      </svg>
    `;
    btnThumbsDown.addEventListener("click", async () => {
      try {
        const resp = await fetch("/api/feedback", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            conversation_id: currentConversationId,
            feedback: "thumbs_down",
            message_content: text.slice(0, 100),
          }),
        });
        if (resp.ok) {
          btnThumbsDown.classList.add("active-feedback");
          btnThumbsUp.classList.remove("active-feedback");
          showToast("Thank you for your feedback!", "info");
        }
      } catch (err) {
        showToast("Could not record feedback", "error");
      }
    });
    bar.appendChild(btnThumbsDown);

    return bar;
  }

  // =========================================================================
  // RENDER MESSAGE BUBBLE
  // =========================================================================
  function appendMessage(sender, text, metadata = {}, saveToHistory = true) {
    if (welcomeScreen && !welcomeScreen.classList.contains("hidden")) {
      welcomeScreen.classList.add("hidden");
    }

    const row = document.createElement("div");
    row.classList.add("message-row", sender);

    // Timestamp formatting
    const timeStr = new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });

    // Assistant Bot Avatar
    if (sender === "assistant") {
      const avatar = document.createElement("div");
      avatar.classList.add("message-avatar");
      avatar.innerHTML = `
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M12 2a8 8 0 0 0-8 8c0 3.36 2.08 6.23 5 7.42V20a2 2 0 0 0 2 2h2a2 2 0 0 0 2-2v-2.58c2.92-1.19 5-4.06 5-7.42a8 8 0 0 0-8-8z"></path>
        </svg>
      `;
      row.appendChild(avatar);
    }

    // Message Bubble
    const bubble = document.createElement("div");
    bubble.classList.add("message-bubble");

    if (sender === "user") {
      const p = document.createElement("p");
      p.textContent = text;
      bubble.appendChild(p);

      const timeSpan = document.createElement("span");
      timeSpan.className = "message-timestamp";
      timeSpan.textContent = timeStr;
      bubble.appendChild(timeSpan);
    } else {
      bubble.innerHTML = formatMessageText(text);

      // Wire code block copy buttons
      bubble.querySelectorAll(".btn-copy-code").forEach((btn) => {
        btn.addEventListener("click", (e) => {
          e.stopPropagation();
          const pre = btn.closest(".code-block-wrapper")?.querySelector("pre code");
          if (!pre) return;
          navigator.clipboard.writeText(pre.textContent).then(() => {
            const span = btn.querySelector("span");
            if (span) span.textContent = "Copied!";
            showToast("Code snippet copied to clipboard!", "success");
            setTimeout(() => {
              if (span) span.textContent = "Copy";
            }, 2000);
          }).catch(() => {
            showToast("Failed to copy code snippet.", "error");
          });
        });
      });

      // Metadata badges and sources
      const metaDiv = document.createElement("div");
      metaDiv.classList.add("message-meta");

      // Source Badge
      if (metadata.source_type) {
        const sourceBadge = document.createElement("span");
        sourceBadge.className = `badge-source ${metadata.source_type}`;
        if (metadata.source_type === "online") {
          sourceBadge.innerHTML = "🌐 Official Online Documentation";
        } else if (metadata.source_type === "combined") {
          sourceBadge.innerHTML = "⚡ Combined (Local + Official Docs)";
        } else if (metadata.source_type === "local") {
          sourceBadge.innerHTML = "📘 Local Knowledge Base";
        } else if (metadata.source_type === "document") {
          sourceBadge.innerHTML = "📄 Uploaded Document Source";
        }
        metaDiv.appendChild(sourceBadge);
      }

      // LLM Provider Badge
      if (metadata.llm_provider && metadata.llm_provider !== "none" && metadata.llm_provider !== "conversational") {
        const llmBadge = document.createElement("span");
        llmBadge.className = "badge-llm";
        if (metadata.has_external_llm) {
          llmBadge.innerHTML = `✨ LLM: ${metadata.llm_provider.toUpperCase()}`;
        } else {
          llmBadge.innerHTML = "🛡️ Native Grounded Synthesizer";
        }
        metaDiv.appendChild(llmBadge);
      }

      // Confidence badge
      if (metadata.confidence !== undefined && metadata.tag && metadata.tag !== "fallback" && metadata.tag !== "invalid_input") {
        const confSpan = document.createElement("span");
        confSpan.className = "badge-confidence";
        const percent = Math.round(metadata.confidence * 100);
        confSpan.textContent = `Confidence: ${percent}% • ${metadata.tag.toUpperCase()}`;
        metaDiv.appendChild(confSpan);
      }

      if (metaDiv.children.length > 0) {
        bubble.appendChild(metaDiv);
      }

      // Official Online Documentation References Box
      if (metadata.online_sources && metadata.online_sources.length > 0) {
        const refBox = document.createElement("div");
        refBox.className = "doc-references-box";

        const refHeader = document.createElement("div");
        refHeader.className = "doc-ref-header";
        refHeader.innerHTML = `
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="12" r="10"></circle>
            <line x1="2" y1="12" x2="22" y2="12"></line>
            <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path>
          </svg>
          <span>Official Documentation Sources</span>
        `;
        refBox.appendChild(refHeader);

        const refList = document.createElement("ul");
        refList.className = "doc-ref-list";

        metadata.online_sources.forEach((src) => {
          if (!src.url) return;
          const li = document.createElement("li");
          const a = document.createElement("a");
          a.className = "doc-ref-link";
          a.href = src.url;
          a.target = "_blank";
          a.rel = "noopener noreferrer";

          const titleSpan = document.createElement("span");
          titleSpan.className = "doc-ref-title";
          titleSpan.textContent = src.title || "Official Documentation";

          const domainSpan = document.createElement("span");
          domainSpan.className = "doc-ref-domain";
          domainSpan.textContent = `${src.domain || "Official Docs"} ↗`;

          a.appendChild(titleSpan);
          a.appendChild(domainSpan);
          li.appendChild(a);
          refList.appendChild(li);
        });

        refBox.appendChild(refList);
        bubble.appendChild(refBox);
      }

      // Offline notice if documentation was unreachable
      if (metadata.online_status === "failed" || metadata.online_status === "offline_fallback") {
        const noticeDiv = document.createElement("div");
        noticeDiv.className = "doc-notice-pill";
        const reason = metadata.online_error || "network unavailable";
        noticeDiv.textContent = `ℹ️ Live documentation unreachable (${reason}). Answer served from verified documentation.`;
        bubble.appendChild(noticeDiv);
      }

      // Render Visual Architecture Diagram Card (Phase 8)
      if (metadata.diagram) {
        const diagramCard = renderDiagramCard(metadata.diagram);
        bubble.appendChild(diagramCard);
      }

      // Render Message Actions Bar (Phase 10: Copy, Regenerate, Speak, Feedback)
      const actionBar = createMessageActionBar(text, metadata.user_query);
      bubble.appendChild(actionBar);

      // Assistant Timestamp
      const timeSpan = document.createElement("span");
      timeSpan.className = "message-timestamp";
      timeSpan.textContent = timeStr;
      bubble.appendChild(timeSpan);
    }

    row.appendChild(bubble);
    messagesList.appendChild(row);

    // Save to current session history
    if (saveToHistory) {
      chatSessionHistory.push({
        sender,
        text,
        timestamp: new Date().toISOString(),
        metadata,
      });
    }

    scrollToBottom();
  }

  // =========================================================================
  // TYPING INDICATOR CONTROLS
  // =========================================================================
  function showTypingIndicator() {
    if (typingLabel) {
      typingLabel.textContent = isOnlineEnabled ? "Searching official documentation..." : "Assistant is thinking...";
    }
    typingIndicator.classList.remove("hidden");
    scrollToBottom();
  }

  function hideTypingIndicator() {
    typingIndicator.classList.add("hidden");
  }

  // =========================================================================
  // CORE DISPATCH: Send Message to Flask /chat Endpoint
  // =========================================================================
  async function handleSendMessage(messageText) {
    const trimmed = (messageText || "").trim();
    if (!trimmed) return;

    if (!currentConversationId) {
      currentConversationId = "conv_" + Math.random().toString(36).substring(2, 10) + "_" + Date.now();
      localStorage.setItem("cloud_assistant_active_conv", currentConversationId);
    }

    // Prevent duplicate submission while waiting
    chatInput.value = "";
    chatInput.style.height = "auto";
    chatInput.disabled = true;
    sendBtn.disabled = true;

    // Render user message immediately
    appendMessage("user", trimmed);

    // Show assistant typing animation
    showTypingIndicator();

    try {
      const response = await fetch("/chat", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          message: trimmed,
          conversation_id: currentConversationId,
          session_id: currentConversationId,
          use_online: isOnlineEnabled,
          use_llm: true,
          active_document_id: activeDocument ? activeDocument.id : null,
        }),
      });

      if (!response.ok) {
        throw new Error(`Server returned HTTP ${response.status}`);
      }

      const data = await response.json();

      hideTypingIndicator();

      // Extract response string and metadata
      const botReply = data.response || data.reply || "I received your message, but no response text was returned.";
      appendMessage("assistant", botReply, {
        confidence: data.confidence,
        tag: data.tag,
        domain: data.domain,
        is_fallback: data.is_fallback,
        source_type: data.source_type,
        llm_provider: data.llm_provider,
        has_external_llm: data.has_external_llm,
        online_sources: data.online_sources,
        online_status: data.online_status,
        online_error: data.online_error,
        diagram: data.diagram,
        user_query: trimmed,
      });

      // Update header title if updated
      if (data.conversation_title && activeConvTitle) {
        activeConvTitle.textContent = data.conversation_title;
        currentConversationTitle = data.conversation_title;
      }

      // Reload conversations list to show updated title and ordering
      loadConversations();

    } catch (error) {
      hideTypingIndicator();
      console.error("Chat communication error:", error);

      appendMessage(
        "assistant",
        "⚠️ **Connection Notice**: Unable to communicate with the local server.\n\n" +
        "Please ensure your Flask backend is running on `http://127.0.0.1:5000`:\n" +
        "```bash\npython app.py\n```",
        { is_fallback: true, user_query: trimmed }
      );
    } finally {
      chatInput.disabled = false;
      sendBtn.disabled = false;
      chatInput.focus();
    }
  }

  // =========================================================================
  // DOCUMENT ATTACHMENT & UPLOAD MANAGEMENT (Phase 10)
  // =========================================================================
  function showAttachmentPreview(doc) {
    if (!attachmentPreview || !doc) return;
    if (attachmentName) attachmentName.textContent = doc.filename;
    if (attachmentSize) attachmentSize.textContent = `${Math.round((doc.file_size || 0) / 1024)} KB`;
    if (attachmentIcon) {
      attachmentIcon.textContent = doc.file_type === "pdf" ? "📕" : (doc.file_type === "md" ? "📝" : "📄");
    }
    attachmentPreview.classList.remove("hidden");
  }

  function clearActiveAttachment() {
    activeDocument = null;
    if (attachmentPreview) attachmentPreview.classList.add("hidden");
  }

  if (attachmentRemoveBtn) {
    attachmentRemoveBtn.addEventListener("click", clearActiveAttachment);
  }

  if (attachBtn && fileInput) {
    attachBtn.addEventListener("click", () => fileInput.click());

    fileInput.addEventListener("change", async () => {
      if (!fileInput.files || fileInput.files.length === 0) return;
      const file = fileInput.files[0];

      // Enforce 5 MB limit
      if (file.size > 5 * 1024 * 1024) {
        showToast("File exceeds 5 MB limit.", "error");
        fileInput.value = "";
        return;
      }

      // Enforce extension whitelist
      const allowed = [".pdf", ".txt", ".md"];
      const lower = file.name.toLowerCase();
      if (!allowed.some(ext => lower.endsWith(ext))) {
        showToast("Unsupported file type. Allowed: .pdf, .txt, .md", "error");
        fileInput.value = "";
        return;
      }

      const formData = new FormData();
      formData.append("file", file);
      if (currentConversationId) {
        formData.append("conversation_id", currentConversationId);
      }

      try {
        showToast("Uploading and securely parsing document...", "info");
        const resp = await fetch("/api/documents/upload", {
          method: "POST",
          body: formData,
        });
        const data = await resp.json();
        if (resp.ok && data.success) {
          activeDocument = data.document;
          showAttachmentPreview(activeDocument);
          showToast(`Attached "${data.document.filename}". You can now ask questions about it!`, "success");
          await loadDocuments();
        } else {
          showToast(data.error || "Document upload failed", "error");
        }
      } catch (e) {
        showToast("Failed to upload document", "error");
      } finally {
        fileInput.value = "";
      }
    });
  }

  async function loadDocuments() {
    try {
      const resp = await fetch("/api/documents");
      if (!resp.ok) return;
      const data = await resp.json();
      const docs = data.documents || [];

      if (docCountBadge) docCountBadge.textContent = docs.length;
      if (!documentsList) return;
      documentsList.innerHTML = "";

      if (docs.length === 0) {
        documentsList.innerHTML = '<div class="empty-conv-notice">No documents uploaded</div>';
        return;
      }

      docs.forEach((doc) => {
        const item = document.createElement("div");
        item.className = "doc-item";
        item.innerHTML = `
          <span class="doc-item-title" title="${escapeHtml(doc.filename)}">
            ${doc.file_type === "pdf" ? "📕" : "📄"} ${escapeHtml(doc.filename)}
          </span>
          <button class="btn-doc-delete" title="Delete document">
            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="6" x2="6" y2="18"></line>
              <line x1="6" y1="6" x2="18" y2="18"></line>
            </svg>
          </button>
        `;

        item.querySelector(".doc-item-title").addEventListener("click", () => {
          activeDocument = doc;
          showAttachmentPreview(doc);
          showToast(`Selected "${doc.filename}" for Q&A`, "info");
        });

        item.querySelector(".btn-doc-delete").addEventListener("click", async (e) => {
          e.stopPropagation();
          if (!confirm(`Delete "${doc.filename}"?`)) return;
          try {
            const delResp = await fetch(`/api/documents/${doc.id}`, { method: "DELETE" });
            if (delResp.ok) {
              if (activeDocument && activeDocument.id === doc.id) {
                clearActiveAttachment();
              }
              showToast("Document deleted", "info");
              await loadDocuments();
            }
          } catch (err) {
            showToast("Failed to delete document", "error");
          }
        });

        documentsList.appendChild(item);
      });
    } catch (e) {
      console.error("Error loading documents:", e);
    }
  }

  // =========================================================================
  // VOICE INPUT (SPEECH-TO-TEXT) - Web Speech API (Phase 10)
  // =========================================================================
  function initSpeechRecognition() {
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRec) {
      if (micBtn) {
        micBtn.addEventListener("click", () => {
          showToast("Speech recognition is not supported in this browser. Please use Chrome or Edge.", "error");
        });
      }
      return;
    }

    const recognition = new SpeechRec();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = "en-US";

    recognition.onstart = () => {
      isRecordingVoice = true;
      if (micBtn) {
        micBtn.classList.add("recording");
        micBtn.title = "Listening... Click to stop";
      }
      showToast("Listening... Speak your technical question", "info");
    };

    recognition.onresult = (event) => {
      if (event.results && event.results.length > 0) {
        const transcript = event.results[0][0].transcript;
        if (transcript) {
          chatInput.value = (chatInput.value ? chatInput.value + " " : "") + transcript;
          chatInput.style.height = "auto";
          chatInput.style.height = Math.min(chatInput.scrollHeight, 120) + "px";
          chatInput.focus();
          showToast(`Transcribed: "${transcript}"`, "success");
        }
      }
    };

    recognition.onerror = (event) => {
      isRecordingVoice = false;
      if (micBtn) {
        micBtn.classList.remove("recording");
        micBtn.title = "Voice Input (Speech-to-Text)";
      }
      if (event.error !== "no-speech") {
        showToast(`Voice recognition error: ${event.error}`, "error");
      }
    };

    recognition.onend = () => {
      isRecordingVoice = false;
      if (micBtn) {
        micBtn.classList.remove("recording");
        micBtn.title = "Voice Input (Speech-to-Text)";
      }
    };

    if (micBtn) {
      micBtn.addEventListener("click", () => {
        if (isRecordingVoice) {
          recognition.stop();
        } else {
          try {
            recognition.start();
          } catch (e) {
            recognition.stop();
          }
        }
      });
    }
  }
  initSpeechRecognition();

  // =========================================================================
  // FORM SUBMISSION & KEYBOARD SHORTCUTS
  // =========================================================================
  chatForm.addEventListener("submit", (e) => {
    e.preventDefault();
    handleSendMessage(chatInput.value);
  });

  // Enter to send, Shift+Enter for new line
  chatInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage(chatInput.value);
    }
  });

  // Auto-resize textarea as text grows
  chatInput.addEventListener("input", () => {
    chatInput.style.height = "auto";
    chatInput.style.height = Math.min(chatInput.scrollHeight, 120) + "px";
  });

  // =========================================================================
  // ACTION BUTTONS (New Chat, Clear, Rename, Delete)
  // =========================================================================
  if (newChatBtn) {
    newChatBtn.addEventListener("click", () => createNewConversation("New Conversation", true));
  }

  if (headerClearBtn) {
    headerClearBtn.addEventListener("click", clearCurrentConversation);
  }

  if (headerRenameBtn) {
    headerRenameBtn.addEventListener("click", () => {
      renameConversation(currentConversationId, activeConvTitle ? activeConvTitle.textContent : "");
    });
  }

  if (headerDeleteBtn) {
    headerDeleteBtn.addEventListener("click", () => {
      deleteConversation(currentConversationId);
    });
  }

  // =========================================================================
  // SUGGESTION CHIPS & SIDEBAR TOPIC CLICKS
  // =========================================================================
  document.querySelectorAll(".suggestion-chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      const query = chip.getAttribute("data-query");
      if (query) {
        handleSendMessage(query);
      }
    });
  });

  document.querySelectorAll(".topic-item").forEach((item) => {
    item.addEventListener("click", () => {
      const query = item.getAttribute("data-query");
      if (query) {
        closeMobileSidebar();
        handleSendMessage(query);
      }
    });
  });

  // =========================================================================
  // MOBILE NAVIGATION (Off-Canvas Drawer)
  // =========================================================================
  function openMobileSidebar() {
    sidebar.classList.add("open");
    sidebarBackdrop.classList.add("active");
  }

  function closeMobileSidebar() {
    sidebar.classList.remove("open");
    sidebarBackdrop.classList.remove("active");
  }

  if (menuToggle) {
    menuToggle.addEventListener("click", openMobileSidebar);
  }

  if (sidebarBackdrop) {
    sidebarBackdrop.addEventListener("click", closeMobileSidebar);
  }

  // =========================================================================
  // PHASE 8: VISUAL ARCHITECTURE DIAGRAMS & FULL-SCREEN MODAL
  // =========================================================================
  const diagramModal = document.getElementById("diagramModal");
  const diagramModalBackdrop = document.getElementById("diagramModalBackdrop");
  const diagramModalClose = document.getElementById("diagramModalClose");
  const modalDiagramDomain = document.getElementById("modalDiagramDomain");
  const modalDiagramTitle = document.getElementById("modalDiagramTitle");
  const modalDiagramScalable = document.getElementById("modalDiagramScalable");
  const modalDiagramImg = document.getElementById("modalDiagramImg");
  const modalDiagramCaption = document.getElementById("modalDiagramCaption");
  const modalZoomIn = document.getElementById("modalZoomIn");
  const modalZoomOut = document.getElementById("modalZoomOut");
  const modalZoomReset = document.getElementById("modalZoomReset");

  let modalScale = 1.0;

  function setModalScale(scale) {
    modalScale = Math.max(0.4, Math.min(3.0, scale));
    if (modalDiagramScalable) {
      modalDiagramScalable.style.transform = `scale(${modalScale})`;
    }
  }

  function openDiagramModal(diagram) {
    if (!diagramModal) return;
    modalScale = 1.0;
    if (modalDiagramScalable) modalDiagramScalable.style.transform = "scale(1)";

    if (modalDiagramDomain) {
      modalDiagramDomain.textContent = (diagram.domain || "Architecture").toUpperCase();
      modalDiagramDomain.className = `diagram-domain-badge ${diagram.domain || "aws"}`;
    }
    if (modalDiagramTitle) {
      modalDiagramTitle.textContent = diagram.title || "Architecture Diagram";
    }
    if (modalDiagramImg) {
      modalDiagramImg.src = diagram.relative_url;
      modalDiagramImg.alt = diagram.title || "Architecture Diagram";
    }
    if (modalDiagramCaption) {
      modalDiagramCaption.textContent = diagram.caption || "";
    }

    diagramModal.classList.remove("hidden");
    diagramModal.setAttribute("aria-hidden", "false");
    document.body.style.overflow = "hidden";
  }

  function closeDiagramModal() {
    if (!diagramModal) return;
    diagramModal.classList.add("hidden");
    diagramModal.setAttribute("aria-hidden", "true");
    document.body.style.overflow = "";
    if (modalDiagramImg) modalDiagramImg.src = "";
  }

  if (diagramModalClose) {
    diagramModalClose.addEventListener("click", closeDiagramModal);
  }
  if (diagramModalBackdrop) {
    diagramModalBackdrop.addEventListener("click", closeDiagramModal);
  }
  if (modalZoomIn) {
    modalZoomIn.addEventListener("click", () => setModalScale(modalScale + 0.25));
  }
  if (modalZoomOut) {
    modalZoomOut.addEventListener("click", () => setModalScale(modalScale - 0.25));
  }
  if (modalZoomReset) {
    modalZoomReset.addEventListener("click", () => setModalScale(1.0));
  }
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && diagramModal && !diagramModal.classList.contains("hidden")) {
      closeDiagramModal();
    }
  });

  function renderDiagramCard(diagram) {
    const card = document.createElement("div");
    card.className = "tech-diagram-card";

    let currentScale = 1.0;

    // Header
    const header = document.createElement("div");
    header.className = "diagram-card-header";

    const info = document.createElement("div");
    info.className = "diagram-header-info";
    info.innerHTML = `
      <span class="diagram-domain-badge ${diagram.domain || "aws"}">${(diagram.domain || "aws").toUpperCase()}</span>
      <h4 class="diagram-title" title="${escapeHtml(diagram.title)}">${escapeHtml(diagram.title)}</h4>
    `;

    const actions = document.createElement("div");
    actions.className = "diagram-header-actions";

    const btnZoomIn = document.createElement("button");
    btnZoomIn.type = "button";
    btnZoomIn.className = "btn-card-action zoom-in";
    btnZoomIn.title = "Zoom In (+)";
    btnZoomIn.innerHTML = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line><line x1="11" y1="8" x2="11" y2="14"></line><line x1="8" y1="11" x2="14" y2="11"></line></svg>';

    const btnZoomOut = document.createElement("button");
    btnZoomOut.type = "button";
    btnZoomOut.className = "btn-card-action zoom-out";
    btnZoomOut.title = "Zoom Out (-)";
    btnZoomOut.innerHTML = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line><line x1="8" y1="11" x2="14" y2="11"></line></svg>';

    const btnZoomReset = document.createElement("button");
    btnZoomReset.type = "button";
    btnZoomReset.className = "btn-card-action zoom-reset";
    btnZoomReset.title = "Reset Zoom";
    btnZoomReset.innerHTML = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"></path><path d="M3 3v5h5"></path></svg>';

    const btnFullscreen = document.createElement("button");
    btnFullscreen.type = "button";
    btnFullscreen.className = "btn-card-action fullscreen";
    btnFullscreen.title = "View Full Screen";
    btnFullscreen.innerHTML = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M8 3H5a2 2 0 0 0-2 2v3m18 0V5a2 2 0 0 0-2-2h-3m0 18h3a2 2 0 0 0 2-2v-3M3 16v3a2 2 0 0 0 2 2h3"></path></svg>';

    actions.appendChild(btnZoomIn);
    actions.appendChild(btnZoomOut);
    actions.appendChild(btnZoomReset);
    actions.appendChild(btnFullscreen);

    header.appendChild(info);
    header.appendChild(actions);
    card.appendChild(header);

    // Canvas Viewport & Scalable SVG Image
    const viewport = document.createElement("div");
    viewport.className = "diagram-canvas-viewport";

    const scalable = document.createElement("div");
    scalable.className = "diagram-canvas-scalable";

    const img = document.createElement("img");
    img.src = diagram.relative_url;
    img.alt = diagram.title || "Architecture Diagram";
    img.className = "diagram-svg-img";
    img.loading = "lazy";

    scalable.appendChild(img);
    viewport.appendChild(scalable);
    card.appendChild(viewport);

    // Zoom event handlers
    const updateScale = (delta) => {
      currentScale = Math.max(0.5, Math.min(2.5, currentScale + delta));
      scalable.style.transform = `scale(${currentScale})`;
    };

    btnZoomIn.addEventListener("click", () => updateScale(0.25));
    btnZoomOut.addEventListener("click", () => updateScale(-0.25));
    btnZoomReset.addEventListener("click", () => {
      currentScale = 1.0;
      scalable.style.transform = "scale(1)";
    });
    btnFullscreen.addEventListener("click", () => openDiagramModal(diagram));
    viewport.addEventListener("dblclick", () => openDiagramModal(diagram));

    // Caption
    if (diagram.caption) {
      const caption = document.createElement("div");
      caption.className = "diagram-caption";
      caption.innerHTML = `<p>${escapeHtml(diagram.caption)}</p>`;
      card.appendChild(caption);
    }

    // Component Breakdown Accordion
    if (diagram.components && diagram.components.length > 0) {
      const breakdownSection = document.createElement("div");
      breakdownSection.className = "diagram-breakdown-section";

      const toggleBtn = document.createElement("button");
      toggleBtn.type = "button";
      toggleBtn.className = "btn-breakdown-toggle";
      toggleBtn.innerHTML = `
        <span>Major Architecture Components (${diagram.components.length})</span>
        <svg class="chevron-icon" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <polyline points="6 9 12 15 18 9"></polyline>
        </svg>
      `;

      const breakdownContent = document.createElement("div");
      breakdownContent.className = "diagram-breakdown-content";

      const list = document.createElement("ul");
      list.className = "component-list";

      diagram.components.forEach((comp) => {
        const item = document.createElement("li");
        item.className = "component-item";
        item.innerHTML = `
          <strong class="component-name">${escapeHtml(comp.name)}:</strong>
          <span class="component-desc">${escapeHtml(comp.desc)}</span>
        `;
        list.appendChild(item);
      });

      breakdownContent.appendChild(list);
      breakdownSection.appendChild(toggleBtn);
      breakdownSection.appendChild(breakdownContent);
      card.appendChild(breakdownSection);

      toggleBtn.addEventListener("click", () => {
        const isOpen = breakdownContent.classList.toggle("open");
        toggleBtn.classList.toggle("open", isOpen);
      });
    }

    return card;
  }

  // Initial load of conversations and documents
  loadConversations();
  loadDocuments();
});
