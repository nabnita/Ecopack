"use strict";
document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("dim-form");
  const resultSection = document.getElementById("result-section");
  const btn = document.getElementById("submit-btn");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    setLoading(btn, true);
    hideEl(resultSection);
    try {
      const raw = serializeForm(form);
      const payload = {
        product_length: parseFloat(raw.product_length),
        product_width: parseFloat(raw.product_width),
        product_height: parseFloat(raw.product_height),
        product_weight: parseFloat(raw.product_weight),
        fragility: raw.fragility,
      };
      const data = await apiPost("/api/dimensions", payload);
      renderResult(data);
      showEl(resultSection);
      showNotification("Dimensions calculated!", "success");
      resultSection.scrollIntoView({ behavior: "smooth" });
    } catch (err) {
      showNotification(err.message, "error");
    } finally {
      setLoading(btn, false);
    }
  });

  function renderResult(d) {
    document.getElementById("pkg-length").textContent = d.package_length.toFixed(1);
    document.getElementById("pkg-width").textContent = d.package_width.toFixed(1);
    document.getElementById("pkg-height").textContent = d.package_height.toFixed(1);
    document.getElementById("padding-val").textContent = d.padding_thickness.toFixed(1);
    document.getElementById("empty-space").textContent = d.empty_space_percentage.toFixed(1) + "%";
    document.getElementById("material-saved").textContent = d.material_saved_estimate;
    document.getElementById("efficiency-score").textContent = d.shipping_efficiency_score.toFixed(1);
    animateBar(document.getElementById("efficiency-bar"), d.shipping_efficiency_score);
    document.getElementById("vol-product").textContent = d.volume_product.toFixed(1) + " cm³";
    document.getElementById("vol-package").textContent = d.volume_package.toFixed(1) + " cm³";
    document.getElementById("dim-note").textContent = d.recommendation_note;
  }
});
