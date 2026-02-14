const UI = {
  showSection(sectionId) {
    document.getElementById(sectionId).style.display = "block";
  },

  hideSection(sectionId) {
    document.getElementById(sectionId).style.display = "none";
  },

  showRestartBtn() {
    document.getElementById("restart-btn").style.display = "inline-block";
  },

  addGathererMessage(text) {
    const container = document.getElementById("gathering-messages");
    const div = document.createElement("div");
    div.className = "message gatherer-message";
    div.textContent = text;
    container.appendChild(div);
    this._scrollIntoView(div);
  },

  addUserMessage(text, containerId) {
    const container = document.getElementById(containerId);
    const div = document.createElement("div");
    div.className = "message user-message";
    div.textContent = text;
    container.appendChild(div);
    this._scrollIntoView(div);
  },

  hideGatheringInput() {
    document.getElementById("gathering-input-area").style.display = "none";
  },

  setupEmotionRoster(emotions) {
    const roster = document.getElementById("emotion-roster");
    roster.innerHTML = "";
    for (const key of emotions) {
      const meta = EMOTIONS[key];
      if (!meta) continue;
      const chip = document.createElement("div");
      chip.className = "emotion-chip";
      chip.id = `chip-${key}`;
      chip.style.borderColor = meta.color;
      chip.innerHTML = `<span class="emotion-icon">${meta.icon}</span><span class="emotion-name">${meta.name}</span>`;
      roster.appendChild(chip);
    }
  },

  startEmotionMessage(emotionKey) {
    // Highlight the active chip
    document
      .querySelectorAll(".emotion-chip")
      .forEach((c) => c.classList.remove("active"));
    const chip = document.getElementById(`chip-${emotionKey}`);
    if (chip) chip.classList.add("active");

    // Create message bubble
    const container = document.getElementById("dialogue-messages");
    const meta = EMOTIONS[emotionKey] || {
      name: emotionKey,
      color: "#888",
      bgColor: "#f5f5f5",
      icon: "",
    };

    const div = document.createElement("div");
    div.className = "message emotion-message";
    div.id = "current-emotion-message";
    div.style.borderLeftColor = meta.color;
    div.style.backgroundColor = meta.bgColor;
    div.innerHTML = `
      <div class="emotion-label" style="color: ${meta.color}">
        ${meta.icon} ${meta.name}
      </div>
      <div class="emotion-text"></div>
    `;
    container.appendChild(div);
    this._scrollIntoView(div);
  },

  appendToken(text) {
    const textEl = document.querySelector(
      "#current-emotion-message .emotion-text"
    );
    if (textEl) {
      textEl.textContent += text;
      this._scrollIntoView(textEl);
    }
  },

  endEmotionMessage() {
    const msg = document.getElementById("current-emotion-message");
    if (msg) msg.removeAttribute("id");
    document
      .querySelectorAll(".emotion-chip")
      .forEach((c) => c.classList.remove("active"));
  },

  startSummary() {
    this.showSection("summary-section");
    const container = document.getElementById("summary-content");
    container.innerHTML = "";
    const div = document.createElement("div");
    div.className = "message summary-message";
    div.id = "current-emotion-message";
    div.innerHTML = `<div class="emotion-text"></div>`;
    container.appendChild(div);
    this._scrollIntoView(div);
  },

  endSummary() {
    const msg = document.getElementById("current-emotion-message");
    if (msg) msg.removeAttribute("id");
  },

  setLoading(loading) {
    const btns = document.querySelectorAll(
      "#start-btn, #gathering-send-btn"
    );
    btns.forEach((btn) => (btn.disabled = loading));
  },

  reset() {
    document.getElementById("gathering-messages").innerHTML = "";
    document.getElementById("dialogue-messages").innerHTML = "";
    document.getElementById("summary-content").innerHTML = "";
    document.getElementById("emotion-roster").innerHTML = "";
    document.getElementById("situation-input").value = "";
    document.getElementById("gathering-input-area").style.display = "flex";
    this.hideSection("gathering-section");
    this.hideSection("dialogue-section");
    this.hideSection("summary-section");
    document.getElementById("input-section").style.display = "block";
    document.getElementById("restart-btn").style.display = "none";
  },

  _scrollIntoView(el) {
    el.scrollIntoView({ behavior: "smooth", block: "end" });
  },
};
