/* EcoPack — app.js: Shared utilities */
"use strict";

// ── Notification System ──────────────────────────────────────────────────────
function showNotification(message, type = "info", duration = 4000) {
  let container = document.getElementById("notification-container");
  if (!container) {
    container = document.createElement("div");
    container.id = "notification-container";
    document.body.appendChild(container);
  }
  const icons = { success: "✅", error: "❌", info: "ℹ️" };
  const el = document.createElement("div");
  el.className = `notification ${type}`;
  el.innerHTML = `<span>${icons[type] || "ℹ️"}</span><span>${message}</span>`;
  container.appendChild(el);
  setTimeout(() => {
    el.style.animation = "slideOut 0.3s ease forwards";
    setTimeout(() => el.remove(), 300);
  }, duration);
}

// ── Loading State ────────────────────────────────────────────────────────────
function setLoading(btn, isLoading, text = "Submit") {
  if (isLoading) {
    btn.disabled = true;
    btn.dataset.originalText = btn.innerHTML;
    btn.innerHTML = `<span class="loading-spinner"></span> Processing…`;
  } else {
    btn.disabled = false;
    btn.innerHTML = btn.dataset.originalText || text;
  }
}

// ── API Fetch Wrapper ────────────────────────────────────────────────────────
async function apiPost(url, body) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.error || `HTTP ${res.status}`);
  return data;
}

// ── Form Serializer ──────────────────────────────────────────────────────────
function serializeForm(formEl) {
  const data = {};
  new FormData(formEl).forEach((val, key) => {
    data[key] = val;
  });
  return data;
}

// ── Toggle visibility ────────────────────────────────────────────────────────
function showEl(el) {
  el.classList.remove("result-hidden");
  el.classList.add("result-visible");
}
function hideEl(el) {
  el.classList.add("result-hidden");
  el.classList.remove("result-visible");
}

// ── Animate progress bar ─────────────────────────────────────────────────────
function animateBar(barEl, pct) {
  barEl.style.width = "0%";
  requestAnimationFrame(() => {
    setTimeout(() => { barEl.style.width = pct + "%"; }, 50);
  });
}

// ── Active nav link ──────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  const path = window.location.pathname.replace(/\/$/, "") || "/";
  document.querySelectorAll(".nav-link").forEach((link) => {
    const href = link.getAttribute("href").replace(/\/$/, "") || "/";
    if (href === path) link.classList.add("active");
  });
});
