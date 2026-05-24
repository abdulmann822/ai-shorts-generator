/* ═══════════════════════════════════════════════════════════
   ShortsAI — Frontend Logic
═══════════════════════════════════════════════════════════ */

// ── State ─────────────────────────────────────────────────
const state = {
  platform: "youtube_shorts",
  category: "tech",
  isLoading: false,
};

// ── DOM refs ──────────────────────────────────────────────
const $ = (id) => document.getElementById(id);
const topicInput   = $("topicInput");
const sendBtn      = $("sendBtn");
const messages     = $("messages");
const chatContainer= $("chatContainer");
const welcome      = $("welcome");
const sidebar      = $("sidebar");
const hamburger    = $("hamburger");
const statusDot    = $("statusDot");
const statusText   = $("statusText");
const toneInput    = $("toneInput");

// ── Init ──────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  checkApiHealth();
  bindEvents();
  autoResizeTextarea();
});

// ── Health check ─────────────────────────────────────────
async function checkApiHealth() {
  try {
    const res  = await fetch("/api/health");
    const data = await res.json();
    if (data.api_configured) {
      statusDot.className  = "status-dot ok";
      statusText.textContent = "API connected";
    } else {
      statusDot.className  = "status-dot warn";
      statusText.textContent = "API key missing";
    }
  } catch {
    statusDot.className  = "status-dot err";
    statusText.textContent = "Server offline";
  }
}

// ── Event bindings ────────────────────────────────────────
function bindEvents() {
  // Platform pills
  document.querySelectorAll(".pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".pill").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.platform = btn.dataset.platform;
    });
  });

  // Category buttons
  document.querySelectorAll(".cat-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".cat-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.category = btn.dataset.category;
    });
  });

  // Quick prompts
  document.querySelectorAll(".qp-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      topicInput.value = btn.textContent.trim();
      autoResizeTextarea();
      topicInput.focus();
    });
  });

  // Send button
  sendBtn.addEventListener("click", handleSend);

  // Enter key (Shift+Enter = newline)
  topicInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  });

  // Textarea auto-resize
  topicInput.addEventListener("input", autoResizeTextarea);

  // Hamburger
  hamburger.addEventListener("click", toggleSidebar);

  // Overlay click closes sidebar
  document.querySelector(".overlay")?.addEventListener("click", closeSidebar);
}

// ── Textarea auto-resize ──────────────────────────────────
function autoResizeTextarea() {
  topicInput.style.height = "auto";
  topicInput.style.height = Math.min(topicInput.scrollHeight, 140) + "px";
}

// ── Sidebar toggle (mobile) ───────────────────────────────
function toggleSidebar() {
  const isOpen = sidebar.classList.contains("open");
  isOpen ? closeSidebar() : openSidebar();
}
function openSidebar() {
  sidebar.classList.add("open");
  let overlay = document.querySelector(".overlay");
  if (!overlay) {
    overlay = document.createElement("div");
    overlay.className = "overlay";
    overlay.addEventListener("click", closeSidebar);
    document.body.appendChild(overlay);
  }
  overlay.classList.add("show");
}
function closeSidebar() {
  sidebar.classList.remove("open");
  document.querySelector(".overlay")?.classList.remove("show");
}

// ── Main send handler ─────────────────────────────────────
async function handleSend() {
  const topic = topicInput.value.trim();
  if (!topic || state.isLoading) return;

  // Hide welcome
  if (welcome) welcome.style.display = "none";

  // Append user bubble
  appendUserMessage(topic);
  topicInput.value = "";
  autoResizeTextarea();

  // Show loading
  const loadingEl = appendLoading();
  setLoading(true);

  try {
    const res = await fetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        topic,
        category: state.category,
        platform: state.platform,
        tone_override: toneInput.value.trim(),
      }),
    });

    const json = await res.json();
    loadingEl.remove();

    if (json.success) {
      appendScriptCard(json.data, json.meta);
    } else {
      appendError(json.error || "Unknown error from server.");
    }
  } catch (err) {
    loadingEl.remove();
    appendError("Could not reach the server. Is Flask running on port 5000?");
  } finally {
    setLoading(false);
    scrollToBottom();
  }
}

// ── Append helpers ────────────────────────────────────────
function appendUserMessage(text) {
  const el = document.createElement("div");
  el.className = "msg-user";
  el.textContent = text;
  messages.appendChild(el);
  scrollToBottom();
}

function appendLoading() {
  const el = document.createElement("div");
  el.className = "msg-loading";
  el.innerHTML = `<div class="spinner"></div> <span>Writing your script…</span>`;
  messages.appendChild(el);
  scrollToBottom();
  return el;
}

function appendError(msg) {
  const el = document.createElement("div");
  el.className = "msg-error";
  el.innerHTML = `<span>⚠️</span> <span>${escapeHtml(msg)}</span>`;
  messages.appendChild(el);
}

function appendScriptCard(data, meta) {
  const tagsHtml = (data.hashtags || [])
    .map((t) => `<span class="tag">${escapeHtml(t)}</span>`)
    .join("");

  // Format script with stage directions highlighted
  const scriptFormatted = escapeHtml(data.script || "")
    .replace(/\[([^\]]+)\]/g, '<span class="stage">[$1]</span>');

  const el = document.createElement("div");
  el.className = "msg-ai";
  el.innerHTML = `
    <div class="script-card">
      <div class="card-header">
        <div class="card-title">${escapeHtml(data.title || "Your Script")}</div>
        <div class="card-meta">
          <span class="badge badge-plat">${escapeHtml(meta?.platform || "")}</span>
          ${data.estimated_duration ? `<span class="badge badge-dur">⏱ ${escapeHtml(data.estimated_duration)}</span>` : ""}
        </div>
      </div>

      <div class="card-body">
        <!-- Hook -->
        <div class="section-hook">
          <p class="section-label">🪝 Hook</p>
          <p class="hook-text">${escapeHtml(data.hook || "")}</p>
        </div>

        <!-- Script -->
        <div class="section-script">
          <p class="section-label">📝 Script</p>
          <div class="script-text">${scriptFormatted}</div>
        </div>

        <!-- CTA -->
        <div class="section-cta">
          <p class="section-label">📣 Call to Action</p>
          <div class="cta-text">
            <span>→</span>
            <span>${escapeHtml(data.cta || "")}</span>
          </div>
        </div>

        <!-- Hashtags -->
        ${tagsHtml ? `
        <div class="section-tags">
          <p class="section-label">🏷️ Hashtags</p>
          <div class="tags-wrap">${tagsHtml}</div>
        </div>` : ""}

        <!-- Pro tip -->
        ${data.pro_tip ? `
        <div class="pro-tip">
          <span class="pro-tip-icon">💡</span>
          <span>${escapeHtml(data.pro_tip)}</span>
        </div>` : ""}
      </div>

      <!-- Copy row -->
      <div class="copy-row">
        <button class="copy-btn" onclick="copySection(this, 'hook', \`${escapeBt(data.hook)}\`)">
          📋 Hook
        </button>
        <button class="copy-btn" onclick="copySection(this, 'script', \`${escapeBt(data.script)}\`)">
          📋 Script
        </button>
        <button class="copy-btn" onclick="copySection(this, 'cta', \`${escapeBt(data.cta)}\`)">
          📋 CTA
        </button>
        <button class="copy-btn" onclick="copySection(this, 'hashtags', \`${escapeBt((data.hashtags||[]).join(' '))}\`)">
          📋 Hashtags
        </button>
        <button class="copy-btn" onclick="copyAll(this, ${JSON.stringify(JSON.stringify(data))})">
          📋 Copy All
        </button>
      </div>
    </div>`;

  messages.appendChild(el);
}

// ── Copy helpers ──────────────────────────────────────────
async function copySection(btn, label, text) {
  try {
    await navigator.clipboard.writeText(text);
    const original = btn.innerHTML;
    btn.innerHTML = `✅ Copied!`;
    btn.classList.add("copied");
    setTimeout(() => { btn.innerHTML = original; btn.classList.remove("copied"); }, 1800);
  } catch {
    alert("Copy failed – please copy manually.");
  }
}

async function copyAll(btn, jsonStr) {
  try {
    const d = JSON.parse(jsonStr);
    const full = [
      `TITLE: ${d.title}`,
      `\n🪝 HOOK:\n${d.hook}`,
      `\n📝 SCRIPT:\n${d.script}`,
      `\n📣 CTA:\n${d.cta}`,
      `\n🏷️ HASHTAGS:\n${(d.hashtags||[]).join(" ")}`,
      d.pro_tip ? `\n💡 PRO TIP:\n${d.pro_tip}` : "",
    ].join("\n");
    await navigator.clipboard.writeText(full.trim());
    const original = btn.innerHTML;
    btn.innerHTML = `✅ All Copied!`;
    btn.classList.add("copied");
    setTimeout(() => { btn.innerHTML = original; btn.classList.remove("copied"); }, 2000);
  } catch {
    alert("Copy failed.");
  }
}

// ── Utilities ─────────────────────────────────────────────
function setLoading(val) {
  state.isLoading = val;
  sendBtn.disabled = val;
  topicInput.disabled = val;
}

function scrollToBottom() {
  requestAnimationFrame(() => {
    chatContainer.scrollTop = chatContainer.scrollHeight;
  });
}

function escapeHtml(str) {
  if (!str) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

// Escape backticks for template literal inline onclick
function escapeBt(str) {
  if (!str) return "";
  return String(str).replace(/`/g, "\\`").replace(/\$/g, "\\$");
}
