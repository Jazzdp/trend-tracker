const form = document.querySelector("#analyze-form");
const button = document.querySelector("#analyze-button");
const errorMessage = document.querySelector("#error-message");
const results = document.querySelector("#results");
const sourceBadge = document.querySelector("#source-badge");
const commentCount = document.querySelector("#comment-count");
const summary = document.querySelector("#summary");
const fallbackNote = document.querySelector("#fallback-note");
const keywordCloud = document.querySelector("#keyword-cloud");
const conceptsList = document.querySelector("#concepts-list");
const requestsList = document.querySelector("#requests-list");
const newAnalysis = document.querySelector("#new-analysis");
const sampleButton = document.querySelector("#sample-button");
let sentimentChart;

const escapeHtml = (value) =>
  String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");

function setLoading(isLoading) {
  button.disabled = isLoading;
  button.classList.toggle("is-loading", isLoading);
  button.setAttribute("aria-busy", String(isLoading));
}

function renderSentiment(sentiment) {
  const labels = ["Positive", "Neutral", "Negative"];
  const keys = ["positive", "neutral", "negative"];
  const colors = ["#ff79c8", "#9d83ff", "#655384"];
  const values = keys.map((key) => Number(sentiment?.[key] || 0));
  document.querySelector("#sentiment-total").textContent = `${Math.round(values[0])}%`;
  document.querySelector("#sentiment-legend").innerHTML = labels
    .map((label, index) => `
      <div class="legend-row">
        <span><span class="legend-dot" style="display:inline-block;background:${colors[index]};margin-right:7px"></span>${label}</span>
        <strong>${Math.round(values[index])}%</strong>
      </div>`)
    .join("");
  if (sentimentChart) sentimentChart.destroy();
  if (typeof Chart === "undefined") {
    const fallback = document.createElement("p");
    fallback.className = "empty-copy";
    fallback.textContent = "The chart library could not be loaded. Refresh and try again.";
    document.querySelector("#sentiment-chart").replaceWith(fallback);
    return;
  }
  sentimentChart = new Chart(document.querySelector("#sentiment-chart"), {
    type: "doughnut",
    data: { labels, datasets: [{ data: values, backgroundColor: colors, borderWidth: 0, hoverOffset: 4 }] },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: "73%",
      plugins: {
        legend: { display: false },
        tooltip: { callbacks: { label: (item) => ` ${item.label}: ${item.raw}%` } },
      },
    },
  });
}

function renderKeywords(keywords) {
  const values = keywords || [];
  const counts = values.map((item) => Number(item.count || 1));
  const max = Math.max(...counts, 1);
  keywordCloud.innerHTML = values.length
    ? values.map((item, index) => {
      const size = 13 + (Number(item.count || 1) / max) * 16;
      return `<span class="keyword" style="font-size:${size}px;opacity:${.55 + (size - 13) / 40}">${escapeHtml(item.word)}</span>`;
    }).join("")
    : `<span class="keyword" style="font-size:18px">No recurring keywords detected</span>`;
}

function renderConcepts(concepts) {
    conceptsList.innerHTML = (concepts || []).map((concept) => `
    <div class="concept">
      <span class="concept-name">${escapeHtml(concept.concept || concept.name)}</span>
      <span class="concept-track"><span class="concept-fill" style="width:${Math.max(4, Math.min(100, Number(concept.percentage || 0)))}%"></span></span>
      <span class="concept-percent">${Math.round(Number(concept.percentage || 0))}%</span>
      ${concept.description ? `<span class="concept-description">${escapeHtml(concept.description)}</span>` : ""}
    </div>`).join("") || `<p class="empty-copy">No clear concepts detected in this sample.</p>`;
}

function renderRequests(requests) {
  requestsList.innerHTML = (requests || []).map((item) => `<li>${escapeHtml(item)}</li>`).join("") || "<li>No recurring requests detected.</li>";
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  errorMessage.hidden = true;
  setLoading(true);
  const data = new FormData(form);
  try {
    const response = await fetch("/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: data.get("url"), description: data.get("description") }),
    });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || "Could not analyze this video.");
    const insights = payload.insights;
    sourceBadge.textContent = payload.source === "sample" ? "SAMPLE INSIGHT MODE" : "LIVE YOUTUBE DATA";
    commentCount.textContent = `${Number(insights.comments_analyzed || 0).toLocaleString()} comments analyzed`;
    summary.textContent = insights.summary;
    fallbackNote.textContent = insights.fallback_message || "";
    fallbackNote.hidden = !insights.fallback_message;
    // Chart.js needs a visible parent to measure the canvas correctly.
    results.hidden = false;
    renderSentiment(insights.sentiment);
    renderKeywords(insights.keywords);
    renderConcepts(insights.trending_concepts);
    renderRequests(insights.recurring_requests || insights.fan_requests);
    requestAnimationFrame(() => results.scrollIntoView({ behavior: "smooth", block: "start" }));
  } catch (error) {
    errorMessage.textContent = error.message || "Something went wrong. Try again.";
    errorMessage.hidden = false;
  } finally {
    setLoading(false);
  }
});

sampleButton.addEventListener("click", async () => {
  errorMessage.hidden = true;
  setLoading(true);
  sampleButton.disabled = true;
  try {
    const response = await fetch("/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ use_sample: true }),
    });
    const payload = await response.json();
    if (!response.ok) throw new Error(payload.error || "Could not load sample data.");
    const insights = payload.insights;
    sourceBadge.textContent = "SAMPLE INSIGHT MODE";
    commentCount.textContent = `${Number(insights.comments_analyzed || 0).toLocaleString()} comments analyzed`;
    summary.textContent = insights.summary;
    fallbackNote.textContent = insights.fallback_message || "";
    fallbackNote.hidden = !insights.fallback_message;
    // Chart.js needs a visible parent to measure the canvas correctly.
    results.hidden = false;
    renderSentiment(insights.sentiment);
    renderKeywords(insights.keywords);
    renderConcepts(insights.trending_concepts);
    renderRequests(insights.recurring_requests);
    requestAnimationFrame(() => results.scrollIntoView({ behavior: "smooth", block: "start" }));
  } catch (error) {
    errorMessage.textContent = error.message || "Could not load sample data.";
    errorMessage.hidden = false;
  } finally {
    setLoading(false);
    sampleButton.disabled = false;
  }
});


newAnalysis.addEventListener("click", () => {
  results.hidden = true;
  document.querySelector("#video-url").focus();
  window.scrollTo({ top: 0, behavior: "smooth" });
});