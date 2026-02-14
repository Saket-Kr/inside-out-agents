let sessionId = null;

const sse = new SSEConnection();

// --- SSE event handlers ---

sse.on("session_created", (data) => {
  sessionId = data.session_id;
  UI.showRestartBtn();
});

sse.on("phase_change", (data) => {
  if (data.phase === "dialogue") {
    UI.hideGatheringInput();
    UI.showSection("dialogue-section");
  } else if (data.phase === "summary") {
    // summary section is shown by startSummary
  }
});

sse.on("gatherer_message", (data) => {
  UI.addGathererMessage(data.text);
  UI.setLoading(false);
});

sse.on("emotions_selected", (data) => {
  UI.setupEmotionRoster(data.emotions);
});

sse.on("emotion_start", (data) => {
  UI.startEmotionMessage(data.emotion);
});

sse.on("token", (data) => {
  UI.appendToken(data.text);
});

sse.on("emotion_end", () => {
  UI.endEmotionMessage();
});

sse.on("summary_start", () => {
  UI.startSummary();
});

sse.on("summary_end", () => {
  UI.endSummary();
});

sse.on("conversation_end", () => {
  UI.setLoading(false);
});

sse.on("error", (data) => {
  UI.setLoading(false);
  alert("Error: " + data.message);
});

// --- User interactions ---

document.getElementById("start-btn").addEventListener("click", async () => {
  const input = document.getElementById("situation-input");
  const situation = input.value.trim();
  if (!situation) return;

  UI.hideSection("input-section");
  UI.showSection("gathering-section");
  UI.addUserMessage(situation, "gathering-messages");
  UI.setLoading(true);

  try {
    await sse.connect("/api/start", { situation });
  } catch (e) {
    UI.setLoading(false);
    alert("Connection error: " + e.message);
  }
});

document
  .getElementById("situation-input")
  .addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      document.getElementById("start-btn").click();
    }
  });

document
  .getElementById("gathering-send-btn")
  .addEventListener("click", async () => {
    const input = document.getElementById("gathering-input");
    const message = input.value.trim();
    if (!message || !sessionId) return;

    input.value = "";
    UI.addUserMessage(message, "gathering-messages");
    UI.setLoading(true);

    try {
      await sse.connect("/api/message", {
        session_id: sessionId,
        message,
      });
    } catch (e) {
      UI.setLoading(false);
      alert("Connection error: " + e.message);
    }
  });

document
  .getElementById("gathering-input")
  .addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      document.getElementById("gathering-send-btn").click();
    }
  });

document.getElementById("restart-btn").addEventListener("click", () => {
  sessionId = null;
  UI.reset();
});
