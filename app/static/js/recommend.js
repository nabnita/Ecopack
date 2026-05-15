"use strict";
document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("recommend-form");
  const resultSection = document.getElementById("result-section");
  const btn = document.getElementById("submit-btn");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    setLoading(btn, true);
    hideEl(resultSection);
    try {
      const data = await apiPost("/api/predict", serializeForm(form));
      renderResult(data);
      showEl(resultSection);
      showNotification("Recommendation ready!", "success");
      resultSection.scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (err) {
      showNotification(err.message, "error");
    } finally {
      setLoading(btn, false);
    }
  });

  function renderResult(d) {
    document.getElementById("res-material").textContent = d.recommended_material;
    const pct = Math.round(d.prediction_confidence * 100);
    document.getElementById("res-confidence-text").textContent = `${pct}%`;
    animateBar(document.getElementById("res-confidence-bar"), pct);
    document.getElementById("res-explanation").textContent = d.explanation_summary;

    const props = d.material_properties || {};
    document.getElementById("prop-eco").textContent = props.eco_rating || "—";
    document.getElementById("prop-cost").textContent = props.cost || "—";
    document.getElementById("prop-recyclable").textContent = props.recyclable ? "Yes ♻️" : "No";
    document.getElementById("prop-biodegradable").textContent = props.biodegradable ? "Yes 🌿" : "No";
    const bestFor = (props.best_for || []).join(", ") || "—";
    document.getElementById("prop-bestfor").textContent = bestFor;
  }
});
