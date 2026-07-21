/* ============================================================
   SentiAI — Frontend JavaScript
   Handles: API calls, Plotly charts, UI interactions
   ============================================================ */

// ─── Globals ────────────────────────────────────────────────
const API = {
  analyze: '/api/analyze',
  batch: '/api/batch',
  history: '/api/history',
  trends: '/api/trends',
  stats: '/api/stats',
  compare: '/api/compare',
  batchHistory: '/api/batch/history',
};

const EMOTION_COLORS = {
  joy: '#FFD700', anger: '#FF4C6A', sadness: '#4488FF',
  fear: '#9B59B6', surprise: '#FF9F43', disgust: '#2ECC71',
  trust: '#00CEC9', anticipation: '#FD79A8'
};
const EMOTION_EMOJIS = {
  joy: '😊', anger: '😠', sadness: '😢', fear: '😨',
  surprise: '😲', disgust: '🤢', trust: '🤝', anticipation: '🎯',
  neutral: '😐'
};

const PLOTLY_LAYOUT_BASE = {
  paper_bgcolor: 'rgba(0,0,0,0)',
  plot_bgcolor: 'rgba(0,0,0,0)',
  font: { family: 'Inter, sans-serif', color: '#9090B0', size: 11 },
  margin: { t: 20, r: 20, b: 40, l: 40 },
  showlegend: true,
  legend: { bgcolor: 'rgba(0,0,0,0)', font: { color: '#9090B0' } },
};
const PLOTLY_CONFIG = { displayModeBar: false, responsive: true };

// ─── Utility: Toast ──────────────────────────────────────────
function showToast(message, type = 'info') {
  const icons = { success: '✅', error: '❌', info: 'ℹ️', warning: '⚠️' };
  const id = 'toast_' + Date.now();
  const html = `
    <div id="${id}" class="toast align-items-center border-0 show" role="alert">
      <div class="d-flex">
        <div class="toast-body">${icons[type]} ${message}</div>
        <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
      </div>
    </div>`;
  document.getElementById('toastContainer').insertAdjacentHTML('beforeend', html);
  setTimeout(() => document.getElementById(id)?.remove(), 4000);
}

// ─── Utility: Animated Number Counter ────────────────────────
function animateNumber(el, target, suffix = '', decimals = 0) {
  const start = 0;
  const duration = 800;
  const startTime = performance.now();
  const update = (now) => {
    const elapsed = now - startTime;
    const progress = Math.min(elapsed / duration, 1);
    const eased = 1 - Math.pow(1 - progress, 3);
    const current = start + (target - start) * eased;
    el.textContent = current.toFixed(decimals) + suffix;
    if (progress < 1) requestAnimationFrame(update);
  };
  requestAnimationFrame(update);
}

// ─── Utility: Sentiment color ────────────────────────────────
function sentimentColor(s) {
  return s === 'Positive' ? '#00E5A0' : s === 'Negative' ? '#FF4C6A' : '#9090B0';
}

// ─── Plotly: Emotion Radar ────────────────────────────────────
function renderEmotionRadar(emotions, containerId) {
  const keys = Object.keys(emotions);
  const vals = keys.map(k => emotions[k] * 100);
  const data = [{
    type: 'scatterpolar',
    r: [...vals, vals[0]],
    theta: [...keys.map(k => k.charAt(0).toUpperCase() + k.slice(1)), keys[0].charAt(0).toUpperCase() + keys[0].slice(1)],
    fill: 'toself',
    fillcolor: 'rgba(108,99,255,0.15)',
    line: { color: '#6C63FF', width: 2 },
    mode: 'lines+markers',
    marker: { color: '#8B83FF', size: 6 }
  }];
  const layout = {
    ...PLOTLY_LAYOUT_BASE,
    polar: {
      bgcolor: 'rgba(0,0,0,0)',
      radialaxis: { visible: true, range: [0, 100], color: '#3a3a5a', gridcolor: '#2a2a4a' },
      angularaxis: { color: '#5a5a7a', gridcolor: '#2a2a4a' }
    },
    margin: { t: 10, r: 30, b: 10, l: 30 },
  };
  Plotly.newPlot(containerId, data, layout, PLOTLY_CONFIG);
}

// ─── Plotly: Emotion Bar ──────────────────────────────────────
function renderEmotionBar(emotions, containerId) {
  const keys = Object.keys(emotions);
  const vals = keys.map(k => +(emotions[k] * 100).toFixed(1));
  const colors = keys.map(k => EMOTION_COLORS[k] || '#6C63FF');
  const data = [{
    type: 'bar',
    x: keys.map(k => k.charAt(0).toUpperCase() + k.slice(1)),
    y: vals,
    marker: {
      color: colors,
      opacity: 0.85,
      line: { color: 'rgba(255,255,255,0.1)', width: 1 }
    },
    text: vals.map(v => v + '%'),
    textposition: 'outside',
    textfont: { color: '#9090B0', size: 10 },
  }];
  const layout = {
    ...PLOTLY_LAYOUT_BASE,
    xaxis: { gridcolor: '#1a1b35', color: '#5a5a7a', tickfont: { size: 10 } },
    yaxis: { gridcolor: '#1a1b35', color: '#5a5a7a', ticksuffix: '%', range: [0, 110] },
    showlegend: false,
  };
  Plotly.newPlot(containerId, data, layout, PLOTLY_CONFIG);
}

// ─── Plotly: Pie / Donut ─────────────────────────────────────
function renderSentimentPie(dist, containerId) {
  const labels = Object.keys(dist);
  const values = Object.values(dist);
  const colors = labels.map(l => sentimentColor(l));
  const data = [{
    type: 'pie',
    labels,
    values,
    hole: 0.5,
    marker: { colors, line: { color: 'rgba(10,11,30,0.8)', width: 2 } },
    textfont: { color: '#eaeaf5' },
    textinfo: 'percent+label',
    hovertemplate: '<b>%{label}</b><br>%{value} records<br>%{percent}<extra></extra>',
  }];
  const layout = {
    ...PLOTLY_LAYOUT_BASE,
    margin: { t: 10, r: 10, b: 10, l: 10 },
    legend: { orientation: 'h', y: -0.1, font: { color: '#9090B0' } }
  };
  Plotly.newPlot(containerId, data, layout, PLOTLY_CONFIG);
}

// ─── Plotly: Trend Line ───────────────────────────────────────
function renderTrendLine(labels, scores, containerId) {
  const colors = scores.map(s => s >= 0.05 ? '#00E5A0' : s <= -0.05 ? '#FF4C6A' : '#9090B0');
  const data = [
    {
      type: 'scatter',
      mode: 'lines+markers',
      x: labels,
      y: scores,
      line: { color: '#6C63FF', width: 2, shape: 'spline' },
      marker: { color: colors, size: 7, line: { color: '#0a0b1e', width: 1.5 } },
      fill: 'tonexty',
      fillcolor: 'rgba(108,99,255,0.07)',
      name: 'Score',
      hovertemplate: '<b>%{x}</b><br>Score: %{y}<extra></extra>',
    },
    {
      type: 'scatter', mode: 'lines',
      x: labels, y: Array(labels.length).fill(0),
      line: { color: 'rgba(144,144,176,0.2)', dash: 'dash', width: 1 },
      showlegend: false, hoverinfo: 'skip',
    }
  ];
  const layout = {
    ...PLOTLY_LAYOUT_BASE,
    xaxis: { gridcolor: '#1a1b35', color: '#5a5a7a', tickangle: -30 },
    yaxis: { gridcolor: '#1a1b35', color: '#5a5a7a', range: [-1.1, 1.1], zeroline: false },
  };
  Plotly.newPlot(containerId, data, layout, PLOTLY_CONFIG);
}

// ─── Plotly: Grouped Bar Comparison ──────────────────────────
function renderComparisonBar(comparison, containerId) {
  const sources = Object.keys(comparison);
  if (!sources.length) {
    document.getElementById(containerId).innerHTML =
      '<p class="text-muted text-center pt-5">No cross-source data yet. Analyze texts with different source labels.</p>';
    return;
  }
  const sentiments = ['Positive', 'Negative', 'Neutral'];
  const sentColors = ['#00E5A0', '#FF4C6A', '#9090B0'];
  const traces = sentiments.map((s, i) => ({
    type: 'bar',
    name: s,
    x: sources,
    y: sources.map(src => comparison[src][s.toLowerCase() + '_count'] || comparison[src][s.toLowerCase()] || 0),
    marker: { color: sentColors[i], opacity: 0.85 },
  }));
  const layout = {
    ...PLOTLY_LAYOUT_BASE,
    barmode: 'group',
    xaxis: { gridcolor: '#1a1b35', color: '#5a5a7a' },
    yaxis: { gridcolor: '#1a1b35', color: '#5a5a7a' },
  };
  Plotly.newPlot(containerId, traces, layout, PLOTLY_CONFIG);
}

// ─── Update UI after single analysis ─────────────────────────
function displayAnalysisResult(data) {
  const { sentiment: sent, emotions: emo } = data;
  const s = sent.sentiment;
  const score = sent.score;

  // Show results section
  document.getElementById('resultsSection').classList.remove('d-none');
  document.getElementById('emptyState').classList.add('d-none');

  // Emoji
  const emojis = { Positive: '😊', Negative: '😠', Neutral: '😐' };
  document.getElementById('resultEmoji').textContent = emojis[s] || '😐';

  // Badge
  const badge = document.getElementById('sentimentBadge');
  badge.textContent = s;
  badge.className = `sentiment-badge-large ${s}`;

  // Score
  const scoreEl = document.getElementById('scoreValue');
  animateNumber(scoreEl, score, '', 3);

  // Gauge
  const pct = ((score + 1) / 2 * 100).toFixed(1);
  const gaugeFill = document.getElementById('gaugeFill');
  gaugeFill.style.width = pct + '%';
  gaugeFill.style.background = score >= 0.05
    ? 'linear-gradient(90deg, #00b87a, #00E5A0)'
    : score <= -0.05
      ? 'linear-gradient(90deg, #e0284a, #FF4C6A)'
      : 'linear-gradient(90deg, #5a5a7a, #9090B0)';

  // Metrics
  const conf = sent.confidence;
  const pol = sent.polarity;
  const sub = sent.subjectivity;
  const vComp = sent.vader.compound;

  document.getElementById('metricConfidence').textContent = conf + '%';
  document.getElementById('metricPolarity').textContent = pol;
  document.getElementById('metricSubjectivity').textContent = sub;
  document.getElementById('metricVader').textContent = vComp;

  document.getElementById('barConfidence').style.width = conf + '%';
  document.getElementById('barPolarity').style.width = ((pol + 1) / 2 * 100) + '%';
  document.getElementById('barSubjectivity').style.width = (sub * 100) + '%';
  document.getElementById('barVader').style.width = ((vComp + 1) / 2 * 100) + '%';

  // VADER pills
  document.getElementById('vaderPos').textContent = sent.vader.positive.toFixed(3);
  document.getElementById('vaderNeu').textContent = sent.vader.neutral.toFixed(3);
  document.getElementById('vaderNeg').textContent = sent.vader.negative.toFixed(3);

  // Dominant emotion
  const dom = emo.dominant_emotion;
  document.getElementById('dominantIcon').textContent = EMOTION_EMOJIS[dom] || '🔍';
  document.getElementById('dominantName').textContent = dom.charAt(0).toUpperCase() + dom.slice(1);
  document.getElementById('dominantScore').textContent = `${emo.dominant_score}% intensity`;

  // Emotion chips
  const chipsEl = document.getElementById('emotionChips');
  chipsEl.innerHTML = Object.entries(emo.emotions)
    .sort((a, b) => b[1] - a[1])
    .filter(([, v]) => v > 0)
    .map(([k, v]) => {
      const col = EMOTION_COLORS[k] || '#888';
      const pct = (v * 100).toFixed(1);
      return `<span class="emotion-chip"
        style="background:${col}22;color:${col};border-color:${col}44;">
        ${EMOTION_EMOJIS[k] || ''} ${k} <small>${pct}%</small></span>`;
    }).join('') || '<span class="text-muted small">No strong emotions detected</span>';

  // Charts
  renderEmotionRadar(emo.emotions, 'emotionRadarChart');
  renderEmotionBar(emo.emotions, 'emotionBarChart');

  // Scroll to results
  document.getElementById('resultsSection').scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ─── Fetch Dashboard Stats ────────────────────────────────────
async function loadDashboardStats() {
  try {
    const r = await fetch(API.stats);
    if (!r.ok) return;
    const d = await r.json();
    const el = (id) => document.getElementById(id);
    if (el('statTotal')) animateNumber(el('statTotal'), d.total_analyses);
    if (el('statPositive')) animateNumber(el('statPositive'), d.positive);
    if (el('statNegative')) animateNumber(el('statNegative'), d.negative);
    if (el('statBatch')) animateNumber(el('statBatch'), d.batch_total_records);
  } catch (e) { /* silently fail */ }
}

// ════════════════════════════════════════════════════════════
//  PAGE: INDEX
// ════════════════════════════════════════════════════════════
function initIndexPage() {
  const textInput = document.getElementById('textInput');
  const charCount = document.getElementById('charCount');
  const analyzeBtn = document.getElementById('analyzeBtn');
  const clearBtn = document.getElementById('clearBtn');
  const loadingOverlay = document.getElementById('loadingOverlay');
  let activeSource = 'Text Input';

  // Char counter
  textInput.addEventListener('input', () => {
    const len = textInput.value.length;
    charCount.textContent = len;
    charCount.style.color = len > 4500 ? '#FF4C6A' : '#5a5a7a';
  });

  // Source tabs
  document.querySelectorAll('.source-tab').forEach(tab => {
    tab.addEventListener('click', () => {
      document.querySelectorAll('.source-tab').forEach(t => t.classList.remove('active'));
      tab.classList.add('active');
      activeSource = tab.dataset.source;
    });
  });

  // Sample chips
  document.querySelectorAll('.sample-chip').forEach(chip => {
    chip.addEventListener('click', () => {
      textInput.value = chip.dataset.text;
      charCount.textContent = textInput.value.length;
    });
  });

  // Clear
  clearBtn.addEventListener('click', () => {
    textInput.value = '';
    charCount.textContent = '0';
    document.getElementById('resultsSection').classList.add('d-none');
    document.getElementById('emptyState').classList.remove('d-none');
  });

  // Analyze
  analyzeBtn.addEventListener('click', async () => {
    const text = textInput.value.trim();
    if (!text) { showToast('Please enter some text to analyze.', 'warning'); return; }
    if (text.length < 3) { showToast('Text is too short. Please enter at least 3 characters.', 'warning'); return; }

    loadingOverlay.classList.remove('d-none');
    analyzeBtn.disabled = true;

    try {
      const res = await fetch(API.analyze, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text, source: activeSource })
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'Analysis failed');
      displayAnalysisResult(data);
      loadDashboardStats();
      showToast('Analysis complete!', 'success');
    } catch (err) {
      showToast(`Error: ${err.message}`, 'error');
    } finally {
      loadingOverlay.classList.add('d-none');
      analyzeBtn.disabled = false;
    }
  });

  // Enter key shortcut (Ctrl+Enter)
  textInput.addEventListener('keydown', (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') analyzeBtn.click();
  });

  loadDashboardStats();
}

// ════════════════════════════════════════════════════════════
//  PAGE: DATASET
// ════════════════════════════════════════════════════════════
function initDatasetPage() {
  const dropzone = document.getElementById('dropzone');
  const fileInput = document.getElementById('csvFileInput');
  const uploadBtn = document.getElementById('uploadBtn');
  const fileInfo = document.getElementById('fileInfo');
  const fileName = document.getElementById('fileName');
  const removeFileBtn = document.getElementById('removeFileBtn');
  const progressSection = document.getElementById('progressSection');
  const batchSummary = document.getElementById('batchSummary');
  const batchEmpty = document.getElementById('batchEmptyState');
  let selectedFile = null;
  let lastJobId = null;

  // Dropzone click
  dropzone.addEventListener('click', () => fileInput.click());

  // Drag events
  dropzone.addEventListener('dragover', (e) => { e.preventDefault(); dropzone.classList.add('drag-over'); });
  dropzone.addEventListener('dragleave', () => dropzone.classList.remove('drag-over'));
  dropzone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropzone.classList.remove('drag-over');
    const file = e.dataTransfer.files[0];
    if (file && file.name.endsWith('.csv')) setFile(file);
    else showToast('Please drop a CSV file.', 'warning');
  });

  fileInput.addEventListener('change', () => {
    if (fileInput.files[0]) setFile(fileInput.files[0]);
  });

  function setFile(file) {
    selectedFile = file;
    fileName.textContent = `${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
    fileInfo.classList.remove('d-none');
    uploadBtn.disabled = false;
  }

  removeFileBtn.addEventListener('click', () => {
    selectedFile = null;
    fileInput.value = '';
    fileInfo.classList.add('d-none');
    uploadBtn.disabled = true;
  });

  uploadBtn.addEventListener('click', async () => {
    if (!selectedFile) return;
    const source = document.getElementById('sourceLabel').value;
    await runBatchAnalysis(selectedFile, source);
  });

  async function runBatchAnalysis(file, source) {
    progressSection.classList.remove('d-none');
    batchSummary.classList.add('d-none');
    batchEmpty.classList.add('d-none');
    uploadBtn.disabled = true;

    const formData = new FormData();
    formData.append('file', file);
    formData.append('source_label', source);

    try {
      const res = await fetch(API.batch, { method: 'POST', body: formData });
      const data = await res.json();
      if (!res.ok) throw new Error(data.error || 'Batch analysis failed');

      lastJobId = data.job_id;
      displayBatchResults(data);
      showToast(`Analyzed ${data.total_records} records successfully!`, 'success');
    } catch (err) {
      showToast(`Error: ${err.message}`, 'error');
      batchEmpty.classList.remove('d-none');
    } finally {
      progressSection.classList.add('d-none');
      uploadBtn.disabled = false;
    }
  }

  function displayBatchResults(data) {
    batchSummary.classList.remove('d-none');
    const dist = data.sentiment_distribution;

    animateNumber(document.getElementById('bTotal'), data.total_records);
    animateNumber(document.getElementById('bPositive'), dist.Positive || 0);
    animateNumber(document.getElementById('bNegative'), dist.Negative || 0);
    animateNumber(document.getElementById('bNeutral'), dist.Neutral || 0);

    renderSentimentPie(dist, 'batchPieChart');

    // Emotion averages as bar
    const emoData = data.emotion_averages;
    const emoKeys = Object.keys(emoData);
    const emoVals = emoKeys.map(k => emoData[k]);
    const emoColors = emoKeys.map(k => EMOTION_COLORS[k] || '#888');
    Plotly.newPlot('batchEmotionChart', [{
      type: 'bar',
      x: emoKeys.map(k => k.charAt(0).toUpperCase() + k.slice(1)),
      y: emoVals,
      marker: { color: emoColors, opacity: 0.85 },
      text: emoVals.map(v => v.toFixed(1) + '%'),
      textposition: 'outside',
      textfont: { color: '#9090B0', size: 9 },
    }], {
      ...PLOTLY_LAYOUT_BASE,
      xaxis: { gridcolor: '#1a1b35', color: '#5a5a7a', tickfont: { size: 9 } },
      yaxis: { gridcolor: '#1a1b35', color: '#5a5a7a', ticksuffix: '%' },
      showlegend: false,
    }, PLOTLY_CONFIG);

    // Populate table
    const tbody = document.getElementById('batchTableBody');
    tbody.innerHTML = data.results.slice(0, 100).map(r => `
      <tr>
        <td>${r.row}</td>
        <td style="max-width:260px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" title="${r.text}">${r.text}</td>
        <td><span class="badge-sentiment badge-${r.sentiment}">${r.sentiment}</span></td>
        <td style="color:${r.score >= 0.05 ? '#00E5A0' : r.score <= -0.05 ? '#FF4C6A' : '#9090B0'}">${r.score}</td>
        <td>${r.confidence}%</td>
        <td>${EMOTION_EMOJIS[r.dominant_emotion] || ''} ${r.dominant_emotion}</td>
      </tr>`).join('');

    // Search
    document.getElementById('tableSearch').addEventListener('input', function () {
      const q = this.value.toLowerCase();
      tbody.querySelectorAll('tr').forEach(row => {
        row.style.display = row.textContent.toLowerCase().includes(q) ? '' : 'none';
      });
    });
  }

  // Export batch CSV
  document.getElementById('exportBatchCsvBtn')?.addEventListener('click', () => {
    if (lastJobId) window.location = `/api/export/batch_csv/${lastJobId}`;
  });

  // Sample data buttons
  window.loadSample = async (type) => {
    const map = {
      amazon: '/sample_data/amazon_reviews.csv',
      social: '/sample_data/social_media.csv',
      news: '/sample_data/news_headlines.csv'
    };
    const source = { amazon: 'Amazon Reviews', social: 'Social Media', news: 'News Headlines' };
    showToast(`Loading ${source[type]} sample...`, 'info');
    try {
      const res = await fetch(map[type]);
      if (!res.ok) throw new Error('Sample file not found');
      const blob = await res.blob();
      const file = new File([blob], `${type}_sample.csv`, { type: 'text/csv' });
      setFile(file);
      document.getElementById('sourceLabel').value = source[type];
      await runBatchAnalysis(file, source[type]);
    } catch (e) {
      showToast(`Could not load sample: ${e.message}`, 'error');
    }
  };
}

// ════════════════════════════════════════════════════════════
//  PAGE: HISTORY
// ════════════════════════════════════════════════════════════
function initHistoryPage() {
  let currentPage = 1;
  let currentFilters = {};

  async function loadHistory(page = 1, filters = {}) {
    currentPage = page;
    currentFilters = filters;
    const params = new URLSearchParams({ page, per_page: 20, ...filters });
    const res = await fetch(`${API.history}?${params}`);
    const data = await res.json();

    const tbody = document.getElementById('historyTableBody');
    if (!data.records.length) {
      tbody.innerHTML = '<tr><td colspan="8" class="text-center text-muted py-5">No records found</td></tr>';
    } else {
      tbody.innerHTML = data.records.map(r => `
        <tr>
          <td>${r.id}</td>
          <td style="max-width:220px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" title="${r.text}">${r.text}</td>
          <td><span class="badge-sentiment badge-${r.sentiment}">${r.sentiment}</span></td>
          <td style="color:${r.score >= 0.05 ? '#00E5A0' : r.score <= -0.05 ? '#FF4C6A' : '#9090B0'}">${r.score}</td>
          <td>${r.confidence}%</td>
          <td>${EMOTION_EMOJIS[r.dominant_emotion] || ''} ${r.dominant_emotion || '—'}</td>
          <td><span class="text-muted small">${r.source}</span></td>
          <td><span class="text-muted small">${r.created_at}</span></td>
        </tr>`).join('');
    }

    // Badge
    const badge = document.getElementById('totalBadge');
    badge.textContent = `${data.total} records`;
    badge.className = 'badge bg-secondary ms-2';

    // Pagination
    renderPagination(data.pages, page);
  }

  function renderPagination(totalPages, currentPage) {
    const ul = document.getElementById('pagination');
    if (totalPages <= 1) { ul.innerHTML = ''; return; }
    let html = '';
    for (let i = 1; i <= totalPages; i++) {
      html += `<li class="page-item ${i === currentPage ? 'active' : ''}">
        <a class="page-link" href="#" data-page="${i}">${i}</a></li>`;
    }
    ul.innerHTML = html;
    ul.querySelectorAll('.page-link').forEach(link => {
      link.addEventListener('click', (e) => {
        e.preventDefault();
        loadHistory(+link.dataset.page, currentFilters);
      });
    });
  }

  // Trend chart
  async function loadTrendChart() {
    try {
      const res = await fetch(API.trends);
      const data = await res.json();
      if (data.labels.length > 0) {
        renderTrendLine(data.labels, data.scores, 'trendChart');
      } else {
        document.getElementById('trendChart').innerHTML =
          '<p class="text-muted text-center pt-5">No trend data yet. Start analyzing text!</p>';
      }
    } catch (e) { /* silently */ }
  }

  // Filters
  document.getElementById('applyFilters').addEventListener('click', () => {
    const sentiment = document.getElementById('filterSentiment').value;
    const source = document.getElementById('filterSource').value;
    const filters = {};
    if (sentiment) filters.sentiment = sentiment;
    if (source) filters.source = source;
    loadHistory(1, filters);
  });

  document.getElementById('resetFilters').addEventListener('click', () => {
    document.getElementById('filterSentiment').value = '';
    document.getElementById('filterSource').value = '';
    loadHistory(1, {});
  });

  loadHistory();
  loadTrendChart();
}

// ════════════════════════════════════════════════════════════
//  PAGE: REPORTS
// ════════════════════════════════════════════════════════════
function initReportsPage() {
  async function loadReports() {
    try {
      const [statsRes, trendsRes, compareRes] = await Promise.all([
        fetch(API.stats), fetch(API.trends), fetch(API.compare)
      ]);
      const stats = await statsRes.json();
      const trends = await trendsRes.json();
      const compare = await compareRes.json();

      // KPIs
      animateNumber(document.getElementById('kpiTotal'), stats.total_analyses);
      animateNumber(document.getElementById('kpiPositive'), stats.positive);
      animateNumber(document.getElementById('kpiNegative'), stats.negative);
      animateNumber(document.getElementById('kpiAvgScore'), stats.average_score, '', 3);
      animateNumber(document.getElementById('kpiBatch'), stats.batch_total_records);

      const t = Math.max(stats.total_analyses, 1);
      document.getElementById('kpiPositivePct').textContent =
        `${(stats.positive / t * 100).toFixed(1)}% of total`;
      document.getElementById('kpiNegativePct').textContent =
        `${(stats.negative / t * 100).toFixed(1)}% of total`;

      // Pie
      renderSentimentPie({
        Positive: stats.positive,
        Negative: stats.negative,
        Neutral: stats.neutral
      }, 'reportsPieChart');

      // Emotion bar
      renderEmotionBar(
        Object.fromEntries(Object.entries(stats.emotion_averages).map(([k, v]) => [k, v / 100])),
        'reportsEmotionChart'
      );

      // Trend
      if (trends.labels.length > 0) {
        renderTrendLine(trends.labels, trends.scores, 'reportsTrendChart');
      } else {
        document.getElementById('reportsTrendChart').innerHTML =
          '<p class="text-muted text-center pt-5">No trend data yet.</p>';
      }

      // Comparison
      renderComparisonBar(compare.comparison, 'reportsComparisonChart');

      // Comparison table
      const tbl = document.getElementById('comparisonTable');
      if (compare.sources.length) {
        tbl.innerHTML = `
          <div class="table-responsive mt-3">
            <table class="table glass-table">
              <thead><tr>
                <th>Source</th><th>Total</th><th>Positive</th>
                <th>Negative</th><th>Neutral</th><th>Avg Score</th>
              </tr></thead>
              <tbody>
                ${compare.sources.map(s => {
                  const c = compare.comparison[s];
                  return `<tr>
                    <td>${s}</td><td>${c.total}</td>
                    <td style="color:#00E5A0">${c.positive}</td>
                    <td style="color:#FF4C6A">${c.negative}</td>
                    <td style="color:#9090B0">${c.neutral}</td>
                    <td>${c.avg_score}</td>
                  </tr>`;
                }).join('')}
              </tbody>
            </table>
          </div>`;
      }
    } catch (e) {
      showToast('Error loading reports: ' + e.message, 'error');
    }
  }

  loadReports();
}

// ─── Init Router ──────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  const page = window.PAGE;
  if (page === 'index') initIndexPage();
  else if (page === 'dataset') initDatasetPage();
  else if (page === 'history') initHistoryPage();
  else if (page === 'reports') initReportsPage();
});
