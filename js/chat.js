/* ==========================================================================
   Chat logic
   How it works:
   1. The visitor taps a suggested question or types one.
   2. If CHAT_API is set, the question goes to the AI (Cloudflare Worker).
   3. If CHAT_API is empty or the AI fails, the best prewritten answer is used.
   The settings and answers are in js/chat-answers.js.
   ========================================================================== */

(function () {
  // Elements in index.html
  const log      = document.getElementById("chat-log");
  const scroller = document.getElementById("chat-scroller");
  const typing   = document.getElementById("chat-typing");
  const chips    = document.getElementById("chat-chips");
  const form     = document.getElementById("chat-form");
  const input    = document.getElementById("chat-input");
  const modeNote = document.getElementById("chat-mode");

  const history = [];              // conversation sent to the AI
  const askedQuestions = new Set(); // suggested questions already used
  let isBusy = false;

  /** Adds a message bubble. who = "harsh" or "visitor". */
  function addBubble(who, text) {
    const row = document.createElement("div");
    row.className = "bubble-row from-" + who;

    const bubble = document.createElement("p");
    bubble.className = "bubble";
    bubble.textContent = text; // textContent keeps visitor input safe

    row.appendChild(bubble);
    log.appendChild(row);
    scrollToBottom();
  }

  function scrollToBottom() {
    scroller.scrollTop = scroller.scrollHeight;
  }

  /** Picks the prewritten answer whose keywords best match the question. */
  function findPrewrittenAnswer(question) {
    const text = question.toLowerCase();
    let best = null;
    let bestScore = 0;

    for (const item of CHAT_ANSWERS) {
      let score = item.keywords.filter((word) => text.includes(word)).length;
      if (text === item.question.toLowerCase()) score += 5; // exact chip match
      if (score > bestScore) {
        bestScore = score;
        best = item.answer;
      }
    }
    return best || CHAT_FALLBACK;
  }

  /** Sends the conversation to the AI Worker and returns its reply. */
  async function askAI() {
    const response = await fetch(CHAT_API, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messages: history.slice(-10) }),
    });
    if (!response.ok) throw new Error("Chat API returned " + response.status);

    const data = await response.json();
    if (!data.reply) throw new Error("Chat API sent an empty reply");
    return data.reply;
  }

  const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

  /** Handles one question from start to finish. */
  async function send(question) {
    question = question.trim();
    if (!question || isBusy) return;
    isBusy = true;

    addBubble("visitor", question);
    history.push({ role: "user", content: question });

    typing.hidden = false;
    scrollToBottom();

    let reply = null;
    let usedAI = false;

    if (CHAT_API) {
      try {
        reply = await askAI();
        usedAI = true;
      } catch (error) {
        reply = null; // fall back to prewritten answers
      }
    }

    if (!reply) {
      reply = findPrewrittenAnswer(question);
      await wait(700); // short pause so it feels like typing
    }

    typing.hidden = true;
    addBubble("harsh", reply);
    history.push({ role: "assistant", content: reply });

    if (usedAI) {
      modeNote.textContent = "Answers are AI-generated from Harsh's résumé and may not be perfect.";
    } else if (CHAT_API) {
      modeNote.textContent = "AI is taking a break, so these are Harsh's prewritten answers.";
    } else {
      modeNote.textContent = "";
    }

    isBusy = false;
    renderSuggestions();
  }

  /** Shows the suggested questions that have not been asked yet. */
  function renderSuggestions() {
    chips.innerHTML = "";
    CHAT_ANSWERS.forEach((item, index) => {
      if (askedQuestions.has(index) || item.button === false) return;

      const button = document.createElement("button");
      button.type = "button";
      button.className = "chip";
      button.textContent = item.question;
      button.addEventListener("click", () => {
        askedQuestions.add(index);
        send(item.question);
      });
      chips.appendChild(button);
    });
  }

  // Typing a question and pressing Enter (or Send)
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const question = input.value;
    input.value = "";
    send(question);
  });

  // Pressing "/" anywhere on the page jumps to the chat box
  document.addEventListener("keydown", (event) => {
    const typingSomewhere = /INPUT|TEXTAREA/.test(document.activeElement.tagName);
    if (event.key === "/" && !typingSomewhere) {
      event.preventDefault();
      input.focus();
    }
  });

  // Start the conversation
  addBubble("harsh", CHAT_GREETING);
  renderSuggestions();
})();
