"use strict";
document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("alt-form");
  const resultSection = document.getElementById("result-section");
  const btn = document.getElementById("submit-btn");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    setLoading(btn, true);
    hideEl(resultSection);
    try {
      const data = await apiPost("/api/alternatives", serializeForm(form));
      renderResult(data);
      showEl(resultSection);
      showNotification("Alternatives found!", "success");
      resultSection.scrollIntoView({ behavior: "smooth" });
    } catch (err) {
      showNotification(err.message, "error");
    } finally {
      setLoading(btn, false);
    }
  });

  function renderResult(d) {
    document.getElementById("summary-box").textContent = d.comparison_summary;
    const container = document.getElementById("alternatives-container");
    container.innerHTML = "";
    d.alternatives.forEach((alt) => {
      const rankClass = alt.rank <= 3 ? `rank-${alt.rank}` : "";
      const prosHTML = alt.pros.map(p => `<li>${p}</li>`).join("");
      const consHTML = alt.cons.map(c => `<li>${c}</li>`).join("");
      const card = document.createElement("div");
      card.className = "alt-card";
      card.innerHTML = `
        <div class="alt-card-header">
          <span class="alt-material-name">${alt.material}</span>
          <span class="rank-badge ${rankClass}">#${alt.rank}</span>
        </div>
        <div class="alt-scores">
          <span class="score-pill score-pill-eco">🌿 Eco ${alt.eco_score}/10</span>
          <span class="score-pill score-pill-cost">💰 Cost ${alt.cost_index}/10</span>
          <span class="score-pill score-pill-prot">🛡️ ${alt.protection_rating}</span>
        </div>
        <div class="pros-cons">
          <div><strong class="pros-label">Pros</strong><ul class="pros-list">${prosHTML}</ul></div>
          <div><strong class="cons-label">Cons</strong><ul class="cons-list">${consHTML}</ul></div>
        </div>
        <div class="alt-reasoning">${alt.reasoning}</div>
      `;
      container.appendChild(card);
    });
  }
});
