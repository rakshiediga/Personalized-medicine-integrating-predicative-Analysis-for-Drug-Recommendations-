const chatMessages = document.getElementById("chatMessages");
const chatStream = document.getElementById("chatStream");
const quickReplies = document.getElementById("quickReplies");
const chatForm = document.getElementById("chatForm");
const chatInput = document.getElementById("chatInput");
const sendBtn = document.getElementById("sendBtn");
const newChatBtn = document.getElementById("newChatBtn");
const modelBadge = document.getElementById("modelBadge");
const voiceToggleBtn = document.getElementById("voiceToggleBtn");
const voiceOnIcon = document.getElementById("voiceOnIcon");
const voiceOffIcon = document.getElementById("voiceOffIcon");
const voiceToggleLabel = document.getElementById("voiceToggleLabel");
const micBtn = document.getElementById("micBtn");
const symptomsModal = document.getElementById("symptomsModal");
const closeModalBtn = document.getElementById("closeModalBtn");
const modalSearch = document.getElementById("modalSearch");
const modalCount = document.getElementById("modalCount");
const modalSymptomGrid = document.getElementById("modalSymptomGrid");

let allSymptoms = [];
let voiceEnabled = true;
let recognition = null;
let isListening = false;

function stripHtml(html) {
  const tmp = document.createElement("div");
  tmp.innerHTML = html;
  return (tmp.textContent || tmp.innerText || "").replace(/\s+/g, " ").trim();
}

function stopSpeaking() {
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
}

function speakText(htmlOrText) {
  if (!voiceEnabled || !("speechSynthesis" in window)) return;
  const text = stripHtml(htmlOrText);
  if (!text) return;
  stopSpeaking();
  const utter = new SpeechSynthesisUtterance(text);
  utter.lang = "en-US";
  utter.rate = 1.0;
  utter.pitch = 1.0;
  window.speechSynthesis.speak(utter);
}

function updateVoiceUI() {
  voiceToggleBtn.classList.toggle("muted", !voiceEnabled);
  voiceToggleBtn.setAttribute("aria-pressed", String(voiceEnabled));
  voiceOnIcon.hidden = !voiceEnabled;
  voiceOffIcon.hidden = voiceEnabled;
  voiceToggleLabel.textContent = voiceEnabled ? "Voice On" : "Muted";
}

function initSpeechRecognition() {
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SR) {
    micBtn.title = "Voice input not supported in this browser (use Chrome or Edge)";
    micBtn.style.opacity = "0.5";
    return;
  }
  recognition = new SR();
  recognition.lang = "en-IN";
  recognition.interimResults = false;
  recognition.maxAlternatives = 1;

  recognition.onstart = () => {
    isListening = true;
    micBtn.classList.add("listening");
    chatInput.placeholder = "Listening... speak now";
  };

  recognition.onresult = (event) => {
    const transcript = event.results[0][0].transcript.trim();
    if (transcript) {
      chatInput.value = transcript;
      handleUserInput(transcript);
    }
  };

  recognition.onerror = () => {
    isListening = false;
    micBtn.classList.remove("listening");
    chatInput.placeholder = "Couldn't hear clearly — try again...";
  };

  recognition.onend = () => {
    isListening = false;
    micBtn.classList.remove("listening");
  };
}

const COMMON_SYMPTOMS = [
  "Fever",
  "Cough",
  "Headache",
  "Itching",
  "Stomach Pain",
  "Fatigue",
  "Vomiting",
];

function getSymptomQuickReplies() {
  return [
    ...COMMON_SYMPTOMS.map((s) => ({ label: s, value: s })),
    { label: `All Symptoms (${allSymptoms.length || 132})`, value: "__SHOW_ALL__", cls: "browse" },
  ];
}

function renderModalSymptoms() {
  const q = modalSearch.value.trim().toLowerCase();
  const filtered = allSymptoms.filter(
    (s) => s.label.toLowerCase().includes(q) || s.id.toLowerCase().includes(q)
  );
  modalCount.textContent = `${filtered.length} of ${allSymptoms.length} symptoms — click one to select`;
  modalSymptomGrid.innerHTML = "";
  if (filtered.length === 0) {
    const empty = document.createElement("div");
    empty.className = "modal-empty";
    empty.textContent = "No matching symptoms found.";
    modalSymptomGrid.appendChild(empty);
    return;
  }
  filtered.forEach((s) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "modal-sym-btn";
    btn.textContent = s.label;
    btn.addEventListener("click", () => {
      closeSymptomsModal();
      handleUserInput(s.id, s.label);
    });
    modalSymptomGrid.appendChild(btn);
  });
}

function openSymptomsModal() {
  modalSearch.value = "";
  renderModalSymptoms();
  symptomsModal.hidden = false;
  symptomsModal.setAttribute("aria-hidden", "false");
  setTimeout(() => modalSearch.focus(), 50);
}

function closeSymptomsModal() {
  symptomsModal.hidden = true;
  symptomsModal.setAttribute("aria-hidden", "true");
}

let state = {};

function resetState() {
  state = {
    step: "name", // name -> age -> symptom -> pick_symptom -> days -> followup -> done
    name: "",
    age: null,
    initialSymptom: null,
    confirmedSymptoms: [],
    followupQueue: [],
    followupIndex: 0,
    days: 1,
    busy: false,
  };
}

function scrollToBottom() {
  requestAnimationFrame(() => {
    chatStream.scrollTop = chatStream.scrollHeight;
  });
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function addMessage(sender, htmlContent, stepLabel = "") {
  const row = document.createElement("div");
  row.className = `msg-row ${sender}`;

  const avatar = document.createElement("div");
  avatar.className = `avatar ${sender}`;
  avatar.textContent = sender === "bot" ? "AI" : (state.name ? state.name[0].toUpperCase() : "U");

  const body = document.createElement("div");
  body.className = "msg-body";

  if (stepLabel && sender === "bot") {
    const tag = document.createElement("span");
    tag.className = "step-tag";
    tag.textContent = stepLabel;
    body.appendChild(tag);
  }

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.innerHTML = htmlContent;
  body.appendChild(bubble);

  row.append(avatar, body);
  chatMessages.appendChild(row);
  scrollToBottom();
  return row;
}

function showTyping() {
  const row = document.createElement("div");
  row.className = "msg-row bot";
  row.id = "typingIndicator";

  const avatar = document.createElement("div");
  avatar.className = "avatar bot";
  avatar.textContent = "AI";

  const body = document.createElement("div");
  body.className = "msg-body";

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.innerHTML = `<span class="typing-dots"><span></span><span></span><span></span></span>`;

  body.appendChild(bubble);
  row.append(avatar, body);
  chatMessages.appendChild(row);
  scrollToBottom();
}

function hideTyping() {
  const el = document.getElementById("typingIndicator");
  if (el) el.remove();
}

async function botSay(htmlContent, stepLabel = "", delay = 380) {
  state.busy = true;
  sendBtn.disabled = true;
  showTyping();
  await new Promise((r) => setTimeout(r, delay));
  hideTyping();
  addMessage("bot", htmlContent, stepLabel);
  speakText(htmlContent);
  state.busy = false;
  sendBtn.disabled = false;
}

function setQuickReplies(items) {
  quickReplies.innerHTML = "";
  if (!items || items.length === 0) {
    quickReplies.hidden = true;
    return;
  }
  quickReplies.hidden = false;
  items.forEach(({ label, value, cls = "" }) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = `qr-btn ${cls}`.trim();
    btn.textContent = label;
    btn.addEventListener("click", () => handleUserInput(value, label));
    quickReplies.appendChild(btn);
  });
}

function clearQuickReplies() {
  quickReplies.innerHTML = "";
  quickReplies.hidden = true;
}

function addResultCard(data) {
  const row = document.createElement("div");
  row.className = "msg-row bot";

  const avatar = document.createElement("div");
  avatar.className = "avatar bot";
  avatar.textContent = "AI";

  const body = document.createElement("div");
  body.className = "msg-body";
  body.style.maxWidth = "min(92%, 660px)";

  const medsHtml = (data.medications || [])
    .map((m) => `<span class="med-chip">${escapeHtml(m)}</span>`)
    .join("");

  const precsHtml = (data.precautions || [])
    .map(
      (p, i) =>
        `<li><span class="prec-num">${i + 1}</span><span>${escapeHtml(p)}</span></li>`
    )
    .join("");

  const barsHtml = (data.top_predictions || [])
    .map(
      (p) => `
      <div class="cbar-row">
        <span>${escapeHtml(p.disease)}</span>
        <div class="cbar-track"><div class="cbar-fill" style="width:${Math.max(4, p.confidence)}%"></div></div>
        <span class="cbar-pct">${p.confidence}%</span>
      </div>`
    )
    .join("");

  const card = document.createElement("div");
  card.className = "result-card";
  const ageSuffix = data.age ? ` &middot; ${escapeHtml(data.age)} yrs` : "";
  card.innerHTML = `
    <div class="result-header">
      <div>
        <div class="result-eyebrow">Assessment for ${escapeHtml(data.patient_name)}${ageSuffix}</div>
        <div class="result-title">${escapeHtml(data.display_disease)}</div>
      </div>
      <span class="status-pill ${data.models_agree ? "" : "warn"}">
        ${data.models_agree ? "Models Agree" : "Models Differ"}
      </span>
    </div>

    <div class="urgency-banner ${data.urgency_level === "high" ? "high" : ""}">
      <strong>${data.urgency_level === "high" ? "Doctor Consultation Recommended" : "Moderate Severity"} &middot; Score ${data.severity_score}</strong>
      ${escapeHtml(data.urgency_message)}
    </div>

    <div class="result-section">
      <h4>About This Condition</h4>
      <p>${escapeHtml(data.description)}</p>
    </div>

    <div class="result-section">
      <h4>Recommended Medications (${escapeHtml(data.drug_source)})</h4>
      <div class="meds-wrap">${medsHtml || "<p>Consult a doctor for appropriate medication.</p>"}</div>
    </div>

    <div class="result-section">
      <h4>Precautionary Measures</h4>
      <ul class="prec-list">${precsHtml}</ul>
    </div>

    <div class="result-section">
      <h4>Model Confidence</h4>
      <div class="confidence-bars">${barsHtml}</div>
    </div>

    <div class="result-footer">
      <span>SVM: <strong>${escapeHtml(data.svm_prediction)}</strong> &middot; DT: <strong>${escapeHtml(data.decision_tree_prediction)}</strong></span>
      <button type="button" class="restart-inline-btn" id="inlineRestartBtn">Start New Check</button>
    </div>
  `;

  body.appendChild(card);
  row.append(avatar, body);
  chatMessages.appendChild(row);

  card.querySelector("#inlineRestartBtn").addEventListener("click", startConversation);
  scrollToBottom();
}

async function askNextFollowup() {
  if (state.followupIndex >= state.followupQueue.length) {
    await finishAndPredict();
    return;
  }

  const sym = state.followupQueue[state.followupIndex];
  const stepText = `Follow-up ${state.followupIndex + 1} of ${state.followupQueue.length}`;
  await botSay(
    `Are you also experiencing <strong>${escapeHtml(sym.label)}</strong>?`,
    stepText,
    340
  );
  chatInput.placeholder = "Reply Yes or No...";
  setQuickReplies([
    { label: "Yes", value: "yes", cls: "yes" },
    { label: "No", value: "no", cls: "no" },
  ]);
}

async function finishAndPredict() {
  clearQuickReplies();
  state.step = "done";
  chatInput.placeholder = "Type anything to start a new check...";

  state.busy = true;
  sendBtn.disabled = true;
  showTyping();

  try {
    const res = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: state.name,
        age: state.age,
        days: state.days,
        symptoms: state.confirmedSymptoms,
      }),
    });
    const data = await res.json();
    hideTyping();
    if (!res.ok) {
      throw new Error(data.error || "Prediction failed.");
    }
    addMessage(
      "bot",
      `Thanks for answering all the questions, <strong>${escapeHtml(state.name)}</strong>! Here's your personalized assessment:`,
      "Complete"
    );
    addResultCard(data);
    speakText(
      `Based on your answers, you may have ${data.display_disease}. ${data.urgency_message}`
    );
  } catch (err) {
    hideTyping();
    addMessage("bot", `Sorry, something went wrong: ${escapeHtml(err.message)}`);
  } finally {
    state.busy = false;
    sendBtn.disabled = false;
  }
}

async function resolveSymptom(input) {
  state.busy = true;
  sendBtn.disabled = true;
  showTyping();

  try {
    const res = await fetch("/api/followups", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ symptom: input }),
    });
    const data = await res.json();
    hideTyping();
    state.busy = false;
    sendBtn.disabled = false;

    if (data.resolved) {
      state.initialSymptom = data.symptom;
      state.confirmedSymptoms = [data.symptom.id];
      state.followupQueue = data.followups || [];
      state.followupIndex = 0;
      state.step = "days";

      await botSay(
        `Got it — <strong>${escapeHtml(data.symptom.label)}</strong>. For how many days have you been experiencing this?`,
        "Duration",
        300
      );
      chatInput.placeholder = "Enter number of days (e.g. 3)...";
      setQuickReplies([
        { label: "1 day", value: "1" },
        { label: "2 days", value: "2" },
        { label: "3 days", value: "3" },
        { label: "5 days", value: "5" },
        { label: "7 days (1 week)", value: "7" },
      ]);
      return;
    }

    if (data.matches && data.matches.length > 1) {
      state.step = "pick_symptom";
      await botSay(
        "I found a few matching symptoms. Which one best describes what you feel?",
        "Clarify Symptom",
        260
      );
      setQuickReplies(
        data.matches.map((m) => ({
          label: m.label,
          value: m.id,
        }))
      );
      return;
    }

    await botSay(
      escapeHtml(
        data.message ||
          "I couldn't match that symptom. Try typing something like fever, cough, itching, or tap All Symptoms below."
      ),
      "Symptom",
      260
    );
    setQuickReplies(getSymptomQuickReplies());
  } catch {
    hideTyping();
    state.busy = false;
    sendBtn.disabled = false;
    addMessage("bot", "Could not reach the server. Please make sure `app.py` is running.");
  }
}

async function handleUserInput(rawValue, displayLabel = null) {
  if (state.busy) return;
  const text = String(rawValue || "").trim();
  if (!text) return;

  if (text === "__SHOW_ALL__") {
    openSymptomsModal();
    return;
  }

  chatInput.value = "";
  clearQuickReplies();

  if (state.step === "done") {
    startConversation();
    return;
  }

  if (
    (state.step === "symptom" || state.step === "pick_symptom") &&
    ["show all", "all symptoms", "list", "symptoms", "all"].includes(text.toLowerCase())
  ) {
    openSymptomsModal();
    setQuickReplies(getSymptomQuickReplies());
    return;
  }

  addMessage("user", escapeHtml(displayLabel || text));

  if (state.step === "name") {
    state.name = text;
    state.step = "age";
    await botSay(
      `Nice to meet you, <strong>${escapeHtml(state.name)}</strong>! How old are you (in years)?`,
      "Age"
    );
    chatInput.placeholder = "Enter your age in years (e.g. 22)...";
    setQuickReplies([
      { label: "Under 12", value: "10" },
      { label: "18–25", value: "22" },
      { label: "26–40", value: "32" },
      { label: "41–60", value: "50" },
      { label: "60+", value: "65" },
    ]);
    return;
  }

  if (state.step === "age") {
    const match = text.match(/\d+/);
    const age = match ? parseInt(match[0], 10) : NaN;
    if (!Number.isFinite(age) || age < 1 || age > 120) {
      await botSay(
        "Please enter a valid age between <strong>1</strong> and <strong>120</strong> years.",
        "Age",
        240
      );
      setQuickReplies([
        { label: "Under 12", value: "10" },
        { label: "18–25", value: "22" },
        { label: "26–40", value: "32" },
        { label: "41–60", value: "50" },
        { label: "60+", value: "65" },
      ]);
      return;
    }

    state.age = age;
    state.step = "symptom";
    await botSay(
      `Got it, <strong>${age} years</strong>. What's the main symptom you're experiencing right now?`,
      "Main Symptom"
    );
    chatInput.placeholder = "Type a symptom (e.g. fever, itching, cough)...";
    setQuickReplies(getSymptomQuickReplies());
    return;
  }

  if (state.step === "symptom" || state.step === "pick_symptom") {
    await resolveSymptom(text);
    return;
  }

  if (state.step === "days") {
    const match = text.match(/\d+/);
    const days = match ? Math.max(1, parseInt(match[0], 10)) : NaN;
    if (!Number.isFinite(days)) {
      await botSay("Please enter a valid number of days (for example: <strong>2</strong> or <strong>5</strong>).", "Duration", 260);
      setQuickReplies([
        { label: "1 day", value: "1" },
        { label: "3 days", value: "3" },
        { label: "7 days", value: "7" },
      ]);
      return;
    }

    state.days = days;
    state.step = "followup";

    if (state.followupQueue.length === 0) {
      await finishAndPredict();
      return;
    }

    await botSay(
      `Okay, <strong>${days} day${days === 1 ? "" : "s"}</strong>. Let me ask a few quick Yes/No questions to narrow it down.`,
      "Assessment",
      320
    );
    await askNextFollowup();
    return;
  }

  if (state.step === "followup") {
    const ans = text.toLowerCase();
    const isYes = ["y", "yes", "yeah", "yep", "ha", "hu", "haan", "houdu", "ok", "true"].includes(ans);
    const isNo = ["n", "no", "nope", "nah", "illa", "false"].includes(ans);

    if (!isYes && !isNo) {
      await botSay("Please reply with <strong>Yes</strong> or <strong>No</strong>.", "Follow-up", 220);
      setQuickReplies([
        { label: "Yes", value: "yes", cls: "yes" },
        { label: "No", value: "no", cls: "no" },
      ]);
      return;
    }

    if (isYes) {
      const sym = state.followupQueue[state.followupIndex];
      if (!state.confirmedSymptoms.includes(sym.id)) {
        state.confirmedSymptoms.push(sym.id);
      }
    }

    state.followupIndex += 1;
    await askNextFollowup();
  }
}

async function startConversation() {
  chatMessages.innerHTML = "";
  clearQuickReplies();
  resetState();
  chatInput.placeholder = "Enter your name...";
  await botSay(
    "Hi! I'm <strong>MedPredict AI</strong>. I'll ask you a few quick questions one by one to predict possible conditions and suggest precautions &amp; medications.<br><br>To get started, <strong>what's your name?</strong>",
    "Welcome",
    320
  );
  chatInput.focus();
}

async function loadMeta() {
  try {
    const res = await fetch("/api/meta");
    const meta = await res.json();
    allSymptoms = meta.symptoms || [];
    modelBadge.textContent = `SVM ${meta.models.svm}% · DT ${meta.models.decision_tree}%`;
  } catch {
    modelBadge.textContent = "Offline";
  }
}

closeModalBtn.addEventListener("click", closeSymptomsModal);
symptomsModal.addEventListener("click", (e) => {
  if (e.target === symptomsModal) closeSymptomsModal();
});
modalSearch.addEventListener("input", renderModalSymptoms);
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && !symptomsModal.hidden) closeSymptomsModal();
});

chatForm.addEventListener("submit", (e) => {
  e.preventDefault();
  handleUserInput(chatInput.value);
});

newChatBtn.addEventListener("click", () => {
  stopSpeaking();
  startConversation();
});

voiceToggleBtn.addEventListener("click", () => {
  voiceEnabled = !voiceEnabled;
  if (!voiceEnabled) stopSpeaking();
  updateVoiceUI();
});

micBtn.addEventListener("click", () => {
  stopSpeaking();
  if (!recognition) {
    addMessage(
      "bot",
      "Voice input isn't supported in this browser. Please use <strong>Google Chrome</strong> or <strong>Microsoft Edge</strong>."
    );
    return;
  }
  if (isListening) {
    recognition.stop();
  } else {
    try {
      recognition.start();
    } catch {
      recognition.stop();
    }
  }
});

initSpeechRecognition();
updateVoiceUI();
loadMeta();
startConversation();
