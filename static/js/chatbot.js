const chatForm = document.getElementById("chat-form");
const chatWindow = document.getElementById("chat-window");
const questionInput = document.getElementById("question-input");
const submitButton = chatForm?.querySelector("button[type='submit']");

if (!chatForm || !chatWindow || !questionInput) {
  // The chatbot script is also loaded on non-chat pages.
  void 0;
} else {
  function addBubble(text, sender) {
    const emptyState = chatWindow.querySelector(".empty-state");
    if (emptyState) emptyState.remove();

    const bubble = document.createElement("div");
    bubble.className = `chat-bubble ${sender}`;
    bubble.textContent = text;
    chatWindow.appendChild(bubble);
    chatWindow.scrollTop = chatWindow.scrollHeight;
    return bubble;
  }

  function addGroundingBadge(bubble, text) {
    const badge = document.createElement("div");
    badge.className = "chat-badge";
    badge.textContent = text;
    bubble.appendChild(badge);
  }

  function setLoading(isLoading) {
    if (!submitButton) return;
    submitButton.disabled = isLoading;
    submitButton.setAttribute("aria-busy", isLoading ? "true" : "false");
  }

  chatForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const question = questionInput.value.trim();
    if (!question) return;

    addBubble(question, "user");
    questionInput.value = "";
    const thinkingBubble = addBubble("Thinking...", "ai");
    setLoading(true);

    try {
      const csrfToken = document.querySelector('meta[name="csrf-token"]')?.content;
      const headers = { "Content-Type": "application/json" };
      if (csrfToken) headers["X-CSRFToken"] = csrfToken;

      const response = await fetch("/chatbot/ask", {
        method: "POST",
        headers,
        body: JSON.stringify({ question }),
      });

      if (!response.ok) {
        const contentType = response.headers.get("content-type") || "";
        const error = contentType.includes("application/json")
          ? (await response.json()).error
          : await response.text();
        thinkingBubble.textContent = error || "Something went wrong. Please try again.";
        return;
      }

      const grounded = response.headers.get("x-note-grounded") === "true";
      if (grounded) {
        addGroundingBadge(thinkingBubble, "Grounded in your notes where relevant.");
      }

      const reader = response.body?.getReader();
      if (!reader) {
        thinkingBubble.textContent = "Your browser does not support streaming responses.";
        return;
      }

      const decoder = new TextDecoder();
      let answerText = "";

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        answerText += decoder.decode(value, { stream: true });
        thinkingBubble.textContent = answerText;
        chatWindow.scrollTop = chatWindow.scrollHeight;
      }

      if (!answerText.trim()) {
        thinkingBubble.textContent = "The assistant did not return an answer. Please try again.";
      }
    } catch (err) {
      thinkingBubble.textContent = "Network error — please check your connection and try again.";
    } finally {
      setLoading(false);
    }
  });
}
