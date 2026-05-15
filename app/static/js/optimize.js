"use strict";
let radarChart = null;
let barChart = null;

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("optimize-form");
  const resultSection = document.getElementById("result-section");
  const btn = document.getElementById("submit-btn");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    setLoading(btn, true);
    hideEl(resultSection);
    try {
      const data = await apiPost("/api/optimize", serializeForm(form));
      renderResult(data);
      showEl(resultSection);
      showNotification("Optimization complete!", "success");
      resultSection.scrollIntoView({ behavior: "smooth" });
    } catch (err) {
      showNotification(err.message, "error");
    } finally {
      setLoading(btn, false);
    }
  });

  function renderResult(d) {
    // Top pick banner
    document.getElementById("top-material").textContent = d.top_recommendation;

    // Ranking table
    const tbody = document.getElementById("rank-tbody");
    tbody.innerHTML = "";
    d.ranked_materials.forEach((m) => {
      const rankClass = m.rank <= 3 ? `rank-${m.rank}` : "";
      const row = document.createElement("tr");
      row.innerHTML = `
        <td><span class="rank-badge ${rankClass}">${m.rank}</span></td>
        <td><strong>${m.material}</strong></td>
        <td><div class="score-cell"><span class="score-num">${m.sustainability_score}</span><div class="progress-bar-wrap" style="width:80px"><div class="progress-bar" style="width:${m.sustainability_score}%"></div></div></div></td>
        <td><div class="score-cell"><span class="score-num">${m.protection_score}</span><div class="progress-bar-wrap" style="width:80px"><div class="progress-bar" style="width:${m.protection_score}%"></div></div></div></td>
        <td><div class="score-cell"><span class="score-num">${m.cost_score}</span><div class="progress-bar-wrap" style="width:80px"><div class="progress-bar" style="width:${m.cost_score}%"></div></div></div></td>
        <td><strong class="score-total">${m.total_score.toFixed(1)}</strong></td>
      `;
      tbody.appendChild(row);
    });

    buildBarChart(d.ranked_materials);
    buildRadarChart(d.ranked_materials.slice(0, 4));
  }

  function buildBarChart(materials) {
    const ctx = document.getElementById("bar-chart").getContext("2d");
    if (barChart) barChart.destroy();
    const colors = ["#3ecf7a","#00d4aa","#4a9eff","#9b72ff","#f5a623","#ff4d6d","#26C6DA","#A5D6A7"];
    barChart = new Chart(ctx, {
      type: "bar",
      data: {
        labels: materials.map(m => m.material),
        datasets: [
          { label: "Sustainability", data: materials.map(m => m.sustainability_score), backgroundColor: "rgba(62,207,122,0.7)", borderRadius: 4 },
          { label: "Protection", data: materials.map(m => m.protection_score), backgroundColor: "rgba(74,158,255,0.7)", borderRadius: 4 },
          { label: "Cost", data: materials.map(m => m.cost_score), backgroundColor: "rgba(245,166,35,0.7)", borderRadius: 4 },
        ],
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        plugins: { legend: { labels: { color: "#8899aa", font: { size: 12 } } } },
        scales: {
          x: { ticks: { color: "#8899aa", maxRotation: 30 }, grid: { color: "rgba(255,255,255,0.05)" } },
          y: { ticks: { color: "#8899aa" }, grid: { color: "rgba(255,255,255,0.05)" }, min: 0, max: 100 },
        },
      },
    });
  }

  function buildRadarChart(top4) {
    const ctx = document.getElementById("radar-chart").getContext("2d");
    if (radarChart) radarChart.destroy();
    const palette = ["rgba(62,207,122,0.5)","rgba(74,158,255,0.5)","rgba(245,166,35,0.5)","rgba(155,114,255,0.5)"];
    const datasets = top4.map((m, i) => ({
      label: m.material,
      data: [m.sustainability_score, m.protection_score, m.cost_score],
      backgroundColor: palette[i].replace("0.5","0.15"),
      borderColor: palette[i].replace("0.5","0.9"),
      borderWidth: 2, pointRadius: 4,
    }));
    radarChart = new Chart(ctx, {
      type: "radar",
      data: { labels: ["Sustainability","Protection","Cost Efficiency"], datasets },
      options: {
        responsive: true, maintainAspectRatio: false,
        plugins: { legend: { labels: { color: "#8899aa" } } },
        scales: {
          r: {
            min: 0, max: 100,
            ticks: { color: "#8899aa", backdropColor: "transparent", stepSize: 25 },
            grid: { color: "rgba(255,255,255,0.08)" },
            pointLabels: { color: "#8899aa", font: { size: 12 } },
          },
        },
      },
    });
  }
});
