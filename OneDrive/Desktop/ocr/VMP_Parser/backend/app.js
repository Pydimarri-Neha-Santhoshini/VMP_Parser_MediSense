/**
 * VMP Parser — Frontend Application Logic
 * Handles: File Upload, OCR, AI Explanation, TTS
 */

const API_BASE = "http://localhost:5000";

// ── State ──
let selectedFile = null;
let currentLanguage = "English";
let currentOCRText = "";
let currentExplainText = "";

// ── DOM Ready ──
document.addEventListener("DOMContentLoaded", () => {
  initDragDrop();
  checkServerHealth();
  setProgress(10);
});

// ────────────────────────────────────────────────
// Language Selection
// ────────────────────────────────────────────────
function setLanguage(lang) {
  currentLanguage = lang;
  document.querySelectorAll(".lang-btn").forEach(btn => btn.classList.remove("active"));
  const ids = { English: "lang-en", Telugu: "lang-te", Hindi: "lang-hi" };
  document.getElementById(ids[lang])?.classList.add("active");
  showToast(`Language set to ${lang}`, "info");

  // Update the lang badge if explanation exists
  const langBadge = document.getElementById("lang-badge");
  if (langBadge) {
    languageLabels = { English: "EN", Telugu: "తె", Hindi: "हि" };
    langBadge.textContent = languageLabels[lang];
  }
}

// ────────────────────────────────────────────────
// Drag & Drop
// ────────────────────────────────────────────────
function initDragDrop() {
  const zone = document.getElementById("upload-zone");
  if (!zone) return;

  zone.addEventListener("dragover", (e) => {
    e.preventDefault();
    zone.classList.add("dragover");
  });

  zone.addEventListener("dragleave", () => zone.classList.remove("dragover"));

  zone.addEventListener("drop", (e) => {
    e.preventDefault();
    zone.classList.remove("dragover");
    const file = e.dataTransfer.files[0];
    if (file && file.type.startsWith("image/")) {
      loadFile(file);
    } else {
      showToast("Please drop an image file (JPG, PNG, WEBP)", "error");
    }
  });
}

// ────────────────────────────────────────────────
// File Selection
// ────────────────────────────────────────────────
function handleFileSelect(event) {
  const file = event.target.files[0];
  if (file) loadFile(file);
}

function loadFile(file) {
  selectedFile = file;
  const reader = new FileReader();
  reader.onload = (e) => {
    const previewImg = document.getElementById("preview-img");
    const previewContainer = document.getElementById("image-preview-container");
    const previewPlaceholder = document.getElementById("preview-placeholder");

    previewImg.src = e.target.result;
    previewContainer.classList.add("visible");
    if (previewPlaceholder) previewPlaceholder.style.display = "none";

    // Update upload zone
    const zone = document.getElementById("upload-zone");
    zone.querySelector(".upload-icon").textContent = "✅";
    zone.querySelector("p").textContent = file.name;
    zone.querySelector("p:last-child").textContent = `${(file.size / 1024).toFixed(1)} KB`;

    // Enable OCR button
    document.getElementById("btn-ocr").disabled = false;
    setProgress(25);
    setStep(1, "active");
    showToast("Image loaded! Click 'Extract Text' to run OCR.", "success");
  };
  reader.readAsDataURL(file);
}

function clearImage() {
  selectedFile = null;
  document.getElementById("preview-img").src = "";
  document.getElementById("image-preview-container").classList.remove("visible");
  document.getElementById("preview-placeholder").style.display = "flex";

  const zone = document.getElementById("upload-zone");
  zone.querySelector(".upload-icon").textContent = "📋";
  zone.querySelector("p").textContent = "Drop your prescription here";
  zone.querySelector("p:last-child").textContent = "or click to browse · JPG, PNG, WEBP";
  document.getElementById("file-input").value = "";

  document.getElementById("btn-ocr").disabled = true;
  document.getElementById("btn-explain").disabled = true;
  document.getElementById("btn-tts").disabled = true;
  setProgress(10);
  resetAllPanels();
}

// ────────────────────────────────────────────────
// OCR
// ────────────────────────────────────────────────
async function runOCR() {
  if (!selectedFile) {
    showToast("Please upload an image first!", "error");
    return;
  }

  const btn = document.getElementById("btn-ocr");
  const spinner = document.getElementById("ocr-spinner");
  const panel = document.getElementById("ocr-panel");
  const textEl = document.getElementById("ocr-text");

  btn.disabled = true;
  btn.innerHTML = '<span class="spinner" style="width:16px;height:16px;border-width:2px;"></span> Extracting…';
  if (spinner) spinner.style.display = "inline-block";
  setProgress(40);
  setStep(2, "active");

  // Show skeleton
  textEl.innerHTML = `
    <div class="skeleton" style="height:14px;margin-bottom:8px;width:90%;"></div>
    <div class="skeleton" style="height:14px;margin-bottom:8px;width:75%;"></div>
    <div class="skeleton" style="height:14px;width:60%;"></div>
  `;

  const formData = new FormData();
  formData.append("image", selectedFile);

  try {
    // Using relative path since it's now served from the same Flask server
    const res = await fetch(`/api/ocr`, { method: "POST", body: formData });
    const data = await res.json();

    if (data.success) {
      currentOCRText = data.text;

      // Build HTML for text + structured data
      let html = `<div style="margin-bottom:1rem;">${data.text}</div>`;

      if (data.structured && data.structured.length > 0) {
        html += `
          <div style="margin-top:1.5rem; padding-top:1rem; border-top:1px solid rgba(255,255,255,0.1);">
            <div style="font-size:0.75rem; color:var(--gold); font-weight:700; text-transform:uppercase; margin-bottom:0.75rem;">Parsed Prescription Data</div>
            <div style="display:grid; gap:0.75rem;">
        `;

        data.structured.forEach(med => {
          html += `
            <div style="background:rgba(255,255,255,0.03); border-radius:8px; padding:0.75rem; border-left:3px solid var(--emerald);">
              <div style="font-weight:600; color:var(--light);">${med.medicine}</div>
              <div style="font-size:0.85rem; color:var(--muted); margin-top:0.25rem;">
                ${med.dosage} · ${med.frequency} · ${med.duration}
              </div>
            </div>
          `;
        });

        html += `</div></div>`;
      }

      textEl.classList.add("populated");
      textEl.innerHTML = html;
      panel.classList.add("has-content");
      document.getElementById("ocr-badge").style.display = "inline-flex";
      document.getElementById("btn-copy-ocr").style.display = "inline-flex";

      // Enable next step
      document.getElementById("btn-explain").disabled = false;
      setProgress(55);
      setStep(2, "done");
      setStep(3, "active");
      document.getElementById("line-1").classList.add("done");
      showToast("Text extracted & parsed successfully!", "success");
      document.getElementById("dot-ocr").className = "status-dot ok";
    } else {
      textEl.innerHTML = `<div class="empty-state"><span>❌</span><span>${data.error || "OCR failed"}</span></div>`;
      showToast(data.error || "OCR failed.", "error");
    }
  } catch (err) {
    textEl.innerHTML = `<div class="empty-state"><span>🔌</span><span>Cannot reach server.</span></div>`;
    showToast("Server error. Please check backend logs.", "error");
  } finally {
    btn.disabled = false;
    btn.innerHTML = "🔍 Extract Text (OCR)";
    if (spinner) spinner.style.display = "none";
  }
}

// ────────────────────────────────────────────────
// AI Explain
// ────────────────────────────────────────────────
async function runExplain() {
  if (!currentOCRText) {
    showToast("Please run OCR first to extract text!", "error");
    return;
  }

  const btn = document.getElementById("btn-explain");
  const spinner = document.getElementById("explain-spinner");
  const panel = document.getElementById("explain-panel");
  const textEl = document.getElementById("explain-text");

  btn.disabled = true;
  btn.innerHTML = '<span class="spinner" style="width:16px;height:16px;border-width:2px;"></span> Analyzing…';
  spinner.style.display = "inline-block";
  setProgress(70);

  // Skeleton
  textEl.innerHTML = `
    <div class="skeleton" style="height:14px;margin-bottom:8px;width:95%;"></div>
    <div class="skeleton" style="height:14px;margin-bottom:8px;width:80%;"></div>
    <div class="skeleton" style="height:14px;margin-bottom:8px;width:90%;"></div>
    <div class="skeleton" style="height:14px;margin-bottom:8px;width:70%;"></div>
    <div class="skeleton" style="height:14px;width:85%;"></div>
  `;

  try {
    const res = await fetch(`/api/explain`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: currentOCRText, language: currentLanguage }),
    });
    const data = await res.json();

    if (data.success) {
      currentExplainText = data.explanation;
      textEl.classList.add("populated");
      textEl.textContent = data.explanation;
      panel.classList.add("has-content");

      const langBadge = document.getElementById("lang-badge");
      const labels = { English: "EN", Telugu: "తె", Hindi: "हि" };
      langBadge.textContent = labels[currentLanguage] || "EN";
      langBadge.style.display = "inline-flex";
      document.getElementById("btn-copy-explain").style.display = "inline-flex";

      document.getElementById("btn-tts").disabled = false;
      setProgress(85);
      setStep(3, "done");
      setStep(4, "active");
      document.getElementById("line-2").classList.add("done");

      if (data.demo) {
        showToast("Demo mode: Add Gemini API key in .env for full AI output", "info");
        document.getElementById("dot-gemini").className = "status-dot warn";
      } else {
        showToast("AI explanation ready!", "success");
        document.getElementById("dot-gemini").className = "status-dot ok";
      }
    } else {
      textEl.innerHTML = `<div class="empty-state"><span>❌</span><span>${data.error || "Explanation failed"}</span></div>`;
      showToast(data.error || "AI explanation failed.", "error");
    }
  } catch (err) {
    textEl.innerHTML = `<div class="empty-state"><span>🔌</span><span>Server unreachable.</span></div>`;
    showToast("Server offline. Run: python app.py", "error");
  } finally {
    btn.disabled = false;
    btn.innerHTML = "🤖 Explain with AI";
    spinner.style.display = "none";
  }
}

// ────────────────────────────────────────────────
// Text-to-Speech
// ────────────────────────────────────────────────
async function runTTS() {
  const textToSpeak = currentExplainText || currentOCRText;
  if (!textToSpeak) {
    showToast("Please extract or explain text first!", "error");
    return;
  }

  const btn = document.getElementById("btn-tts");
  const spinner = document.getElementById("tts-spinner");
  const ttsSection = document.getElementById("tts-section");

  btn.disabled = true;
  btn.innerHTML = '<span class="spinner" style="width:16px;height:16px;border-width:2px;"></span> Generating…';
  if (spinner) spinner.style.display = "inline-block";
  ttsSection.style.display = "block";

  try {
    const res = await fetch(`/api/tts`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: textToSpeak, language: currentLanguage }),
    });

    if (!res.ok) {
      const errData = await res.json();
      throw new Error(errData.error || "TTS failed");
    }

    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const audioPlayer = document.getElementById("audio-player");
    audioPlayer.src = url;
    audioPlayer.play();

    setProgress(100);
    setStep(4, "done");
    document.getElementById("line-3").classList.add("done");
    showToast("Audio ready! Playing now… 🔊", "success");
    document.getElementById("dot-tts").className = "status-dot ok";
  } catch (err) {
    showToast(err.message || "TTS failed. Check gTTS installation.", "error");
    ttsSection.style.display = "none";
  } finally {
    btn.disabled = false;
    btn.innerHTML = "🔊 Speak It";
    if (spinner) spinner.style.display = "none";
  }
}

// ────────────────────────────────────────────────
// Reset
// ────────────────────────────────────────────────
function resetAll() {
  clearImage();
  currentOCRText = "";
  currentExplainText = "";
  resetAllPanels();
  setProgress(10);
  setStep(1, "active");
  [2, 3, 4].forEach(n => setStep(n, ""));
  ["line-1", "line-2", "line-3"].forEach(id => {
    document.getElementById(id)?.classList.remove("done");
  });
  document.getElementById("tts-section").style.display = "none";
  showToast("Reset complete. Ready for a new prescription.", "info");
}

function resetAllPanels() {
  const panels = [
    { panel: "ocr-panel", text: "ocr-text", empty: "📝", msg: "OCR text will appear here after extraction" },
    { panel: "explain-panel", text: "explain-text", empty: "🧠", msg: "AI explanation will appear here" },
  ];
  panels.forEach(({ panel, text, empty, msg }) => {
    document.getElementById(panel)?.classList.remove("has-content");
    const el = document.getElementById(text);
    if (el) {
      el.classList.remove("populated");
      el.innerHTML = `<div class="empty-state"><span>${empty}</span><span>${msg}</span></div>`;
    }
  });
  document.getElementById("ocr-badge").style.display = "none";
  document.getElementById("lang-badge").style.display = "none";
  document.getElementById("btn-copy-ocr").style.display = "none";
  document.getElementById("btn-copy-explain").style.display = "none";
  document.getElementById("audio-player").src = "";
}

// ────────────────────────────────────────────────
// Progress & Steps
// ────────────────────────────────────────────────
function setProgress(pct) {
  const bar = document.getElementById("progress-bar");
  if (bar) bar.style.width = pct + "%";
}

function setStep(num, state) {
  const el = document.getElementById(`step-${num}`);
  if (!el) return;
  el.classList.remove("active", "done");
  if (state === "active") {
    el.classList.add("active");
    el.textContent = num;
  } else if (state === "done") {
    el.classList.add("done");
    el.textContent = "✓";
  } else {
    el.textContent = num;
  }
}

// ────────────────────────────────────────────────
// Health Check
// ────────────────────────────────────────────────
async function checkServerHealth() {
  try {
    const res = await fetch(`/api/health`);
    const data = await res.json();
    if (data.status === "ok") {
      document.getElementById("dot-backend").className = "status-dot ok";
      document.getElementById("server-badge").innerHTML =
        '<span class="status-dot ok" style="width:6px;height:6px;margin-right:2px;"></span> Connected';
    }
  } catch (e) {
    document.getElementById("dot-backend").className = "status-dot offline";
    document.getElementById("server-badge").innerHTML =
      '<span class="status-dot offline" style="width:6px;height:6px;margin-right:2px;"></span> Offline';
    showToast("Backend offline. Start with: python app.py", "error");
  }
}

// ────────────────────────────────────────────────
// Toast
// ────────────────────────────────────────────────
function showToast(message, type = "info") {
  const container = document.getElementById("toast-container");
  const icons = { success: "✅", error: "❌", info: "💡" };
  const toast = document.createElement("div");
  toast.className = `toast ${type} fade-in`;
  toast.innerHTML = `<span>${icons[type] || "💡"}</span><span>${message}</span>`;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.animation = "slideOutRight 0.35s cubic-bezier(0.4, 0, 0.2, 1) forwards";
    setTimeout(() => toast.remove(), 350);
  }, 4000);
}

// ────────────────────────────────────────────────
// Copy to Clipboard
// ────────────────────────────────────────────────
async function copyText(elementId) {
  const el = document.getElementById(elementId);
  const text = el?.textContent?.trim();
  if (!text) return;
  try {
    await navigator.clipboard.writeText(text);
    showToast("Copied to clipboard!", "success");
  } catch {
    showToast("Copy failed. Please select and copy manually.", "error");
  }
}

// ────────────────────────────────────────────────
// Scroll to Section
// ────────────────────────────────────────────────
function scrollToSection(id) {
  document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
  document.querySelectorAll(".sidebar-nav-item").forEach(btn => btn.classList.remove("active"));
  event.currentTarget?.classList.add("active");
}
