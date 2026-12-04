/* ─────────────────────────────────────────────────────────────
   Self-Healing MLOps Platform – Unified Interactive Controller
   Handles Navigation, Live Theme Switching, Inference, DevOps,
   Nagios Monitoring, and Automated Self-Healing Simulation
   ───────────────────────────────────────────────────────────── */

const API_BASE = "";

// State
let currentTheme = localStorage.getItem("mlops_theme") || "theme-charcoal";
let currentView = "overview";
let currentModel = "SimpleCNN";
let selectedSampleId = null;
let currentImageData = null;
let pollTimer = null;

// Initialize when DOM is ready
document.addEventListener("DOMContentLoaded", () => {
  initTheme();
  initNavigation();
  initCrowdAnalysis();
  initSelfHealing();
  initDevOps();
  initMonitoring();
  initMLflow();
  initLogs();
  initSettings();

  // Initial data fetch & start polling
  refreshDashboardData();
  pollTimer = setInterval(refreshDashboardData, 4000);
});

/* ── Theme Management ── */
function initTheme() {
  setTheme(currentTheme);
  
  document.querySelectorAll(".theme-btn").forEach(btn => {
    btn.addEventListener("click", (e) => {
      const theme = e.currentTarget.getAttribute("data-theme");
      setTheme(theme);
    });
  });
}

function setTheme(themeName) {
  document.body.classList.remove("theme-charcoal", "theme-cyber", "theme-light");
  document.body.classList.add(themeName);
  currentTheme = themeName;
  localStorage.setItem("mlops_theme", themeName);

  // Update theme buttons
  document.querySelectorAll(".theme-btn").forEach(btn => {
    if (btn.getAttribute("data-theme") === themeName) {
      btn.classList.add("active");
    } else {
      btn.classList.remove("active");
    }
  });

  // Update settings select if present
  const themeSelect = document.getElementById("settings-theme-select");
  if (themeSelect) themeSelect.value = themeName;
}

/* ── Navigation ── */
function initNavigation() {
  document.querySelectorAll(".nav-item").forEach(item => {
    item.addEventListener("click", (e) => {
      const view = e.currentTarget.getAttribute("data-view");
      if (view) switchView(view);
    });
  });

  // Quick links from overview cards
  document.querySelectorAll("[data-navigate]").forEach(el => {
    el.addEventListener("click", (e) => {
      const target = e.currentTarget.getAttribute("data-navigate");
      if (target) switchView(target);
    });
  });
}

function switchView(viewName) {
  currentView = viewName;
  
  // Update sidebar active state
  document.querySelectorAll(".sidebar-nav .nav-item").forEach(item => {
    if (item.getAttribute("data-view") === viewName) {
      item.classList.add("active");
    } else {
      item.classList.remove("active");
    }
  });

  // Update top bar title
  const titles = {
    "overview": { title: "Self-Healing MLOps Platform", sub: "AI-Powered Crowd Density Monitoring with Automated Deployment, Monitoring and Recovery" },
    "crowd-analysis": { title: "Crowd Density Analysis", sub: "Upload an image or video to detect and estimate crowd density" },
    "devops": { title: "DevOps & MLOps Dashboard", sub: "Real-time status of CI/CD, Infrastructure, Configuration and Model Deployment" },
    "monitoring": { title: "Monitoring (Nagios)", sub: "Host availability, API endpoints, TCP ports and service health checks" },
    "self-healing": { title: "Self-Healing Workflow", sub: "Detects failures, automatically triggers recovery and restores the service" },
    "mlflow": { title: "Model Tracking (MLflow)", sub: "Registered models, evaluation metrics, experiments and training artifacts" },
    "logs": { title: "Logs & Alerts", sub: "Aggregated real-time logs across Docker, Ansible, Nagios, Jenkins and API" },
    "settings": { title: "Platform Settings", sub: "Configure themes, connection URLs, thresholds, and recovery safety settings" }
  };

  const t = titles[viewName] || { title: "Self-Healing MLOps Platform", sub: "" };
  const titleEl = document.getElementById("top-bar-title");
  const subEl = document.getElementById("top-bar-subtitle");
  if (titleEl) titleEl.innerText = t.title;
  if (subEl) subEl.innerText = t.sub;

  // Show target panel
  document.querySelectorAll(".view-panel").forEach(panel => {
    panel.classList.remove("active");
  });
  const targetPanel = document.getElementById(`view-${viewName}`);
  if (targetPanel) targetPanel.classList.add("active");

  // Specific view refresh
  if (viewName === "logs") loadLogs();
  if (viewName === "mlflow") loadMLflow();
  if (viewName === "devops") loadDevOps();
  if (viewName === "monitoring") loadMonitoring();
}

/* ── Polling & Dashboard Data Refresh ── */
async function refreshDashboardData() {
  try {
    const res = await fetch(`${API_BASE}/api/status`);
    if (res.ok) {
      const data = await res.json();
      updateSystemStatus(data);
    }
  } catch (err) {
    // If API is down (simulated or real)
    updateStatusFallbackDown();
  }

  // Refresh self-healing status if on that view
  if (currentView === "self-healing") {
    loadSelfHealingStatus();
  }
}

function updateSystemStatus(data) {
  const topBadge = document.getElementById("top-bar-status-badge");
  const isHealthy = data.ml_api === "Running" && !data.is_simulated_down;
  
  if (topBadge) {
    topBadge.className = `badge-status ${isHealthy ? "" : "critical"}`;
    topBadge.innerHTML = `<span class="status-dot ${isHealthy ? "pulsing" : ""}" style="background-color:${isHealthy ? "#22c55e" : "#ef4444"}"></span> ${isHealthy ? "System Healthy" : "Alert Active"}`;
  }

  // Update Overview status chips
  setChipStatus("chip-ml-api", data.ml_api || "Running", data.ml_api === "Running");
  setChipStatus("chip-docker", data.docker || "Running", data.docker === "Running");
  setChipStatus("chip-nagios", data.nagios || "Active", data.nagios === "Active");
  setChipStatus("chip-self-healing", data.self_healing || "Ready", data.self_healing === "Ready" || data.self_healing === "Restored");
}

function updateStatusFallbackDown() {
  const topBadge = document.getElementById("top-bar-status-badge");
  if (topBadge) {
    topBadge.className = "badge-status critical";
    topBadge.innerHTML = `<span class="status-dot" style="background-color:#ef4444"></span> Service Unavailable`;
  }
}

function setChipStatus(chipId, text, isOk) {
  const el = document.getElementById(chipId);
  if (!el) return;
  const valEl = el.querySelector("strong");
  const iconEl = el.querySelector(".status-chip-icon");
  if (valEl) valEl.innerText = text;
  if (iconEl) {
    iconEl.style.backgroundColor = isOk ? "rgba(34, 197, 94, 0.15)" : "rgba(239, 68, 68, 0.15)";
    iconEl.style.color = isOk ? "#22c55e" : "#ef4444";
  }
}

/* ── Crowd Density Analysis ── */
function initCrowdAnalysis() {
  // Tabs: Image Analysis vs Video Analysis
  document.querySelectorAll(".tab-btn").forEach(btn => {
    btn.addEventListener("click", (e) => {
      document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
      e.currentTarget.classList.add("active");
      const tabTarget = e.currentTarget.getAttribute("data-tab");
      
      const imgTab = document.getElementById("crowd-tab-image");
      const vidTab = document.getElementById("crowd-tab-video");
      if (tabTarget === "image") {
        if (imgTab) imgTab.style.display = "block";
        if (vidTab) vidTab.style.display = "none";
      } else {
        if (imgTab) imgTab.style.display = "none";
        if (vidTab) vidTab.style.display = "block";
      }
    });
  });

  // Model selection
  const modelSelect = document.getElementById("model-select-dropdown");
  if (modelSelect) {
    modelSelect.addEventListener("change", (e) => {
      currentModel = e.target.value;
    });
  }

  // Upload image trigger
  const fileInput = document.getElementById("crowd-file-input");
  const uploadBtn = document.getElementById("btn-upload-image");
  if (uploadBtn && fileInput) {
    uploadBtn.addEventListener("click", () => fileInput.click());
    fileInput.addEventListener("change", handleImageUpload);
  }

  // Run Detection button
  const runBtn = document.getElementById("btn-run-detection");
  if (runBtn) {
    runBtn.addEventListener("click", runCrowdDetection);
  }

  // Clear button
  const clearBtn = document.getElementById("btn-clear-detection");
  if (clearBtn) {
    clearBtn.addEventListener("click", clearDetection);
  }

  // Load sample images
  loadSampleImages();
}

async function loadSampleImages() {
  try {
    const res = await fetch(`${API_BASE}/api/sample-images`);
    if (res.ok) {
      const data = await res.json();
      const container = document.getElementById("sample-images-list");
      if (!container || !data.samples) return;
      container.innerHTML = "";

      data.samples.forEach((sample, idx) => {
        const thumb = document.createElement("img");
        thumb.className = `sample-thumb ${idx === 0 ? "active" : ""}`;
        thumb.src = `${API_BASE}/api/sample-image/${sample.id}`;
        thumb.alt = sample.name;
        thumb.title = `Click to load ${sample.name}`;
        thumb.addEventListener("click", () => selectSample(sample.id, thumb));
        container.appendChild(thumb);

        if (idx === 0) selectSample(sample.id, thumb);
      });
    }
  } catch (err) {
    console.warn("Could not load sample images:", err);
  }
}

function selectSample(sampleId, thumbEl) {
  selectedSampleId = sampleId;
  currentImageData = null;

  document.querySelectorAll(".sample-thumb").forEach(t => t.classList.remove("active"));
  if (thumbEl) thumbEl.classList.add("active");

  const inputPreview = document.getElementById("input-image-preview");
  if (inputPreview) {
    inputPreview.innerHTML = `<img src="${API_BASE}/api/sample-image/${sampleId}" alt="Input Image">`;
  }
}

function handleImageUpload(e) {
  const file = e.target.files[0];
  if (!file) return;

  selectedSampleId = null;
  document.querySelectorAll(".sample-thumb").forEach(t => t.classList.remove("active"));

  const reader = new FileReader();
  reader.onload = (event) => {
    currentImageData = file;
    const inputPreview = document.getElementById("input-image-preview");
    if (inputPreview) {
      inputPreview.innerHTML = `<img src="${event.target.result}" alt="Uploaded Image">`;
    }
  };
  reader.readAsDataURL(file);
}

async function runCrowdDetection() {
  const runBtn = document.getElementById("btn-run-detection");
  if (runBtn) {
    runBtn.disabled = true;
    runBtn.innerHTML = `<svg class="spin" viewBox="0 0 24 24" fill="none" stroke="currentColor"><circle cx="12" cy="12" r="10" stroke-width="4" stroke-dasharray="32" stroke-linecap="round"></circle></svg> Processing...`;
  }

  const formData = new FormData();
  formData.append("model_name", currentModel);

  if (currentImageData) {
    formData.append("file", currentImageData);
  } else if (selectedSampleId) {
    formData.append("sample_id", selectedSampleId);
  }

  try {
    const res = await fetch(`${API_BASE}/api/analyze/image`, {
      method: "POST",
      body: formData
    });

    if (res.ok) {
      const data = await res.json();
      renderDetectionResult(data);
    } else {
      const err = await res.json();
      alert(`Detection failed: ${err.detail || "Server error"}`);
    }
  } catch (err) {
    alert(`Connection error: ${err.message}`);
  } finally {
    if (runBtn) {
      runBtn.disabled = false;
      runBtn.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor"><polygon points="5 3 19 12 5 21 5 3"></polygon></svg> Run Detection`;
    }
  }
}

function renderDetectionResult(data) {
  // Detection image preview (heatmap + green bounding boxes)
  const resultPreview = document.getElementById("detection-image-preview");
  if (resultPreview && data.detection_image_base64) {
    resultPreview.innerHTML = `<img src="data:image/jpeg;base64,${hexToBase64(data.detection_image_base64)}" alt="Detection Result">`;
  }

  // Metrics panel
  const countEl = document.getElementById("metric-people-count");
  const densityBadge = document.getElementById("metric-crowd-density");
  const confEl = document.getElementById("metric-confidence");
  const timeEl = document.getElementById("metric-processing-time");
  const alertBox = document.getElementById("density-alert-box");

  if (countEl) countEl.innerText = data.people_count;
  if (densityBadge) {
    densityBadge.innerText = data.crowd_density;
    densityBadge.style.backgroundColor = data.badge_color || "#ea580c";
  }
  if (confEl) confEl.innerText = data.confidence;
  if (timeEl) timeEl.innerText = data.processing_time;

  if (alertBox) {
    alertBox.style.display = "block";
    alertBox.innerText = data.density_alert || "Density calculated.";
  }
}

function clearDetection() {
  const inputPreview = document.getElementById("input-image-preview");
  const resultPreview = document.getElementById("detection-image-preview");
  if (inputPreview) inputPreview.innerHTML = `<div class="empty-preview-placeholder"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect><circle cx="8.5" cy="8.5" r="1.5"></circle><polyline points="21 15 16 10 5 21"></polyline></svg><span>Select or upload an image to preview</span></div>`;
  if (resultPreview) resultPreview.innerHTML = `<div class="empty-preview-placeholder"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor"><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"></path><polyline points="3.27 6.96 12 12.01 20.73 6.96"></polyline><line x1="12" y1="22.08" x2="12" y2="12"></line></svg><span>Run detection to generate density heatmap and counts</span></div>`;

  document.getElementById("metric-people-count").innerText = "--";
  document.getElementById("metric-crowd-density").innerText = "--";
  document.getElementById("metric-confidence").innerText = "--";
  document.getElementById("metric-processing-time").innerText = "--";
  const alertBox = document.getElementById("density-alert-box");
  if (alertBox) alertBox.style.display = "none";
}

/* ── Self-Healing Workflow (Core Demonstration) ── */
function initSelfHealing() {
  const simulateBtn = document.getElementById("btn-simulate-failure");
  if (simulateBtn) {
    simulateBtn.addEventListener("click", simulateFailure);
  }

  const recoverBtn = document.getElementById("btn-trigger-recovery");
  if (recoverBtn) {
    recoverBtn.addEventListener("click", triggerRecovery);
  }
}

async function loadSelfHealingStatus() {
  try {
    const res = await fetch(`${API_BASE}/api/self-healing/status`);
    if (res.ok) {
      const data = await res.json();
      renderSelfHealingUI(data);
    }
  } catch (err) {
    console.warn("Could not load self-healing status:", err);
  }
}

function renderSelfHealingUI(data) {
  // Workflow cards states
  const steps = data.workflow_steps || [];
  steps.forEach(s => {
    const card = document.getElementById(`wf-step-${s.id}`);
    if (card) {
      if (s.state === "active") {
        card.classList.add("active");
        card.style.setProperty("--step-glow", `${s.color}66`);
        card.style.setProperty("--step-border", s.color);
      } else {
        card.classList.remove("active");
        card.style.removeProperty("--step-glow");
        card.style.removeProperty("--step-border");
      }
    }
  });

  // Service Health card
  const healthBadge = document.getElementById("sh-health-badge");
  const endpointEl = document.getElementById("sh-api-endpoint");
  const responseEl = document.getElementById("sh-api-response");
  const uptimeEl = document.getElementById("sh-uptime");
  const lastRecEl = document.getElementById("sh-last-recovery");

  if (healthBadge) {
    healthBadge.innerText = data.service_health;
    healthBadge.className = `badge-pill-success ${data.service_health === "Healthy" ? "" : "critical"}`;
    healthBadge.style.backgroundColor = data.service_health === "Healthy" ? "rgba(34, 197, 94, 0.15)" : "rgba(239, 68, 68, 0.15)";
    healthBadge.style.color = data.service_health === "Healthy" ? "#22c55e" : "#ef4444";
  }
  if (endpointEl) endpointEl.innerText = data.api_endpoint;
  if (responseEl) {
    responseEl.innerText = data.response;
    responseEl.style.color = data.is_simulated_down ? "#ef4444" : "#22c55e";
  }
  if (uptimeEl) uptimeEl.innerText = data.uptime;
  if (lastRecEl) lastRecEl.innerText = data.last_recovery;

  // Recent Incidents timeline
  const timelineEl = document.getElementById("sh-recent-incidents");
  if (timelineEl && data.recent_incidents) {
    timelineEl.innerHTML = data.recent_incidents.map(inc => `
      <div class="timeline-item">
        <span class="timeline-time">${inc.time}</span>
        <span class="timeline-dot" style="background-color: ${inc.color}"></span>
        <span class="timeline-text">${inc.message}</span>
      </div>
    `).join("");
  }

  // Alerts & Logs box
  const alertsEl = document.getElementById("sh-alerts-logs");
  if (alertsEl && data.alerts_logs) {
    alertsEl.innerHTML = data.alerts_logs.map(al => `
      <div class="alert-row ${al.type === 'danger' ? 'alert-row-danger' : 'alert-row-success'}">
        <div class="alert-row-left">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            ${al.type === 'danger' 
              ? '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"></path><line x1="12" y1="9" x2="12" y2="13"></line><line x1="12" y1="17" x2="12.01" y2="17"></line>'
              : '<path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"></path><polyline points="22 4 12 14.01 9 11.01"></polyline>'
            }
          </svg>
          <span>${al.title}</span>
        </div>
        <span style="color:var(--text-muted); font-size:11px;">${al.time}</span>
      </div>
    `).join("");
  }
}

async function simulateFailure() {
  const btn = document.getElementById("btn-simulate-failure");
  if (btn) btn.disabled = true;

  try {
    const res = await fetch(`${API_BASE}/api/self-healing/simulate-failure`, { method: "POST" });
    if (res.ok) {
      const data = await res.json();
      renderSelfHealingUI(data.state);
      refreshDashboardData();
    }
  } catch (err) {
    alert("Error simulating failure: " + err.message);
  } finally {
    if (btn) btn.disabled = false;
  }
}

async function triggerRecovery() {
  const btn = document.getElementById("btn-trigger-recovery");
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = `<svg class="spin" viewBox="0 0 24 24" fill="none" stroke="currentColor"><circle cx="12" cy="12" r="10" stroke-width="4" stroke-dasharray="32" stroke-linecap="round"></circle></svg> Healing Service...`;
  }

  try {
    const res = await fetch(`${API_BASE}/api/self-healing/recover`, { method: "POST" });
    if (res.ok) {
      const data = await res.json();
      renderSelfHealingUI(data.state);
      refreshDashboardData();
    } else {
      const err = await res.json();
      alert(`Recovery failed: ${err.error || "Cooldown in progress"}`);
    }
  } catch (err) {
    alert("Error executing recovery: " + err.message);
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor"><path d="M21.5 2v6h-6M21.34 15.57a10 10 0 1 1-.57-8.38l5.67-5.67"/></svg> Trigger Self-Healing Recovery`;
    }
  }
}

/* ── DevOps Dashboard ── */
function initDevOps() {
  const triggerBtn = document.getElementById("btn-trigger-cicd");
  if (triggerBtn) {
    triggerBtn.addEventListener("click", async () => {
      triggerBtn.disabled = true;
      triggerBtn.innerText = "Triggering...";
      try {
        const res = await fetch(`${API_BASE}/api/devops/ci-cd/trigger`, { method: "POST" });
        const data = await res.json();
        if (data.success) {
          alert(data.message);
          loadDevOps();
        } else {
          alert(`Jenkins Trigger: ${data.error || "Unable to trigger build."}`);
        }
      } catch (err) {
        alert(`Error contacting backend: ${err.message}`);
      } finally {
        triggerBtn.disabled = false;
        triggerBtn.innerText = "Trigger Pipeline";
      }
    });
  }
}

async function loadDevOps() {
  try {
    const res = await fetch(`${API_BASE}/api/devops/status`);
    if (res.ok) {
      const data = await res.json();

      // Update top 6 status cards
      const topCards = document.querySelectorAll("#view-devops .top-status-chips-6 .devops-status-card");
      const keys = ["jenkins", "docker", "terraform", "ansible", "nagios", "mlflow"];
      keys.forEach((key, idx) => {
        const card = topCards[idx];
        const info = data[key];
        if (card && info) {
          const badge = card.querySelector(".badge-pill-success");
          if (badge) {
            const st = info.status || "Unknown";
            const ok = ["Success", "Running", "Provisioned", "Ready", "Completed", "Active", "Tracking", "Connected"].includes(st);
            badge.innerText = ok ? `✔ ${st}` : `✖ ${st}`;
            badge.style.backgroundColor = ok ? "rgba(34, 197, 94, 0.15)" : "rgba(239, 68, 68, 0.15)";
            badge.style.color = ok ? "#22c55e" : "#ef4444";
            badge.style.borderColor = ok ? "rgba(34, 197, 94, 0.3)" : "rgba(239, 68, 68, 0.3)";
          }
        }
      });

      // Update CI/CD Pipeline card
      const cicd = data.cicd_pipeline;
      if (cicd) {
        const cicdBadge = document.querySelector("#view-devops .devops-grid-2x2 .panel-card:nth-child(1) .badge-pill-success");
        if (cicdBadge) {
          const ok = cicd.status === "Success";
          cicdBadge.innerText = cicd.build_number ? `${cicd.status} (#${cicd.build_number})` : cicd.status;
          cicdBadge.style.backgroundColor = ok ? "rgba(34, 197, 94, 0.15)" : "rgba(239, 68, 68, 0.15)";
          cicdBadge.style.color = ok ? "#22c55e" : "#ef4444";
        }
        const stepNodes = document.querySelectorAll("#view-devops .pipeline-steps-flow .step-node");
        const connector = document.querySelector("#view-devops .pipeline-line-connector");
        if (cicd.stages && stepNodes.length === cicd.stages.length) {
          cicd.stages.forEach((st, i) => {
            const color = st.status === "success" ? "#22c55e" : (st.status === "failed" ? "#ef4444" : "#64748b");
            stepNodes[i].style.backgroundColor = color;
            stepNodes[i].style.boxShadow = `0 0 10px ${color}66`;
          });
          if (connector) {
            const allOk = cicd.stages.every(s => s.status === "success");
            connector.style.backgroundColor = allOk ? "#22c55e" : "#475569";
          }
        }
      }

      // Update Infrastructure (Terraform) card
      const tf = data.infrastructure;
      if (tf) {
        const tfCard = document.querySelector("#view-devops .devops-grid-2x2 .panel-card:nth-child(2)");
        if (tfCard) {
          const tfBadge = tfCard.querySelector(".badge-pill-success");
          if (tfBadge) {
            const ok = tf.status === "Provisioned";
            tfBadge.innerText = tf.status;
            tfBadge.style.backgroundColor = ok ? "rgba(34, 197, 94, 0.15)" : "rgba(239, 68, 68, 0.15)";
            tfBadge.style.color = ok ? "#22c55e" : "#ef4444";
          }
          const infoBox = tfCard.querySelector("div[style*='line-height:1.7']");
          if (infoBox) {
            const statusColor = tf.status === "Provisioned" ? "var(--accent-green)" : "var(--accent-red)";
            infoBox.innerHTML = `
              <div>Resources: <strong>${tf.resources_count ?? 0}</strong></div>
              <div>Status: <span style="color:${statusColor}; font-weight:bold;">${tf.status}</span></div>
              <div>Last Run: <span id="tf-last-run">${tf.last_run}</span></div>
            `;
          }
        }
      }

      // Render Docker table
      const tbody = document.getElementById("docker-containers-tbody");
      if (tbody && data.docker_containers) {
        tbody.innerHTML = data.docker_containers.map(c => {
          const ok = c.status === "Running";
          return `
          <tr>
            <td><strong>${c.name}</strong></td>
            <td><span class="badge-pill-success" style="background:${ok ? 'rgba(34,197,94,0.15)' : 'rgba(239,68,68,0.15)'}; color:${ok ? '#22c55e' : '#ef4444'}">${c.status}</span></td>
            <td>${c.uptime}</td>
            <td>${c.cpu}</td>
            <td>${c.memory}</td>
          </tr>
        `;
        }).join("");
      }

      // Render Ansible info
      const ans = data.ansible_last_run;
      if (ans) {
        const pb = document.getElementById("ansible-playbook-name");
        const st = document.getElementById("ansible-status");
        const dur = document.getElementById("ansible-duration");
        if (pb) pb.innerText = ans.playbook;
        if (st) st.innerText = ans.status;
        if (dur) dur.innerText = ans.duration;
      }
    }
  } catch (err) {
    console.warn("Could not load DevOps data:", err);
  }
}

/* ── Monitoring (Nagios) ── */
function initMonitoring() {}

async function loadMonitoring() {
  try {
    const res = await fetch(`${API_BASE}/api/monitoring/status`);
    if (res.ok) {
      const data = await res.json();
      
      const container = document.getElementById("nagios-services-list");
      if (container && data.services) {
        container.innerHTML = data.services.map(s => `
          <div class="panel-card" style="margin-bottom:12px;">
            <div class="panel-header">
              <div class="panel-header-left">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>
                <span>${s.service}</span>
              </div>
              <span class="badge-pill-success ${s.status === 'OK' || s.status === 'UP' ? '' : 'critical'}">${s.status}</span>
            </div>
            <div style="font-size:12px; color:var(--text-secondary); line-height:1.5;">
              <div>Target: <code>${s.target}</code></div>
              <div>Output: <em>${s.output}</em></div>
              <div style="color:var(--text-muted); font-size:11px; margin-top:4px;">Check Interval: ${s.check_interval} | Last Check: ${s.last_check}</div>
            </div>
          </div>
        `).join("");
      }
    }
  } catch (err) {
    console.warn("Could not load monitoring data:", err);
  }
}

/* ── MLflow Models ── */
function initMLflow() {}

async function loadMLflow() {
  try {
    const res = await fetch(`${API_BASE}/api/models`);
    if (res.ok) {
      const data = await res.json();
      const tbody = document.getElementById("mlflow-models-tbody");
      if (tbody && data.details) {
        tbody.innerHTML = data.details.map(m => `
          <tr>
            <td><strong>${m.model_name}</strong></td>
            <td>${m.architecture}</td>
            <td><code>${m.framework}</code></td>
            <td>${m.metrics.best_epoch || m.metrics.total_epochs || "--"}</td>
            <td>${m.metrics.mae || m.metrics.test_mae || "--"}</td>
            <td>${m.metrics.rmse || m.metrics.test_rmse || "--"}</td>
            <td><span class="badge-pill-success">${m.status}</span></td>
          </tr>
        `).join("");
      }
    }
  } catch (err) {
    console.warn("Could not load MLflow data:", err);
  }
}

/* ── Logs & Audits ── */
function initLogs() {
  const filterBtns = document.querySelectorAll(".log-filter-btn");
  filterBtns.forEach(btn => {
    btn.addEventListener("click", (e) => {
      filterBtns.forEach(b => b.classList.remove("active"));
      e.currentTarget.classList.add("active");
      const service = e.currentTarget.getAttribute("data-service");
      loadLogs(service);
    });
  });

  const searchInput = document.getElementById("logs-search-input");
  if (searchInput) {
    searchInput.addEventListener("input", (e) => {
      loadLogs(null, e.target.value);
    });
  }
}

async function loadLogs(serviceFilter = "all", searchStr = "") {
  try {
    const s = serviceFilter || "all";
    const res = await fetch(`${API_BASE}/api/logs?service=${encodeURIComponent(s)}&search=${encodeURIComponent(searchStr)}`);
    if (res.ok) {
      const data = await res.json();
      const terminal = document.getElementById("terminal-logs-body");
      if (terminal && data.logs) {
        terminal.innerHTML = data.logs.map(log => `
          <div class="log-entry">
            <span class="log-time">${log.timestamp}</span>
            <span class="log-service">[${log.service.toUpperCase()}]</span>
            <span class="log-level-${log.level}">${log.level}</span>
            <span class="log-msg">${escapeHtml(log.message)}</span>
          </div>
        `).join("");
      }
    }
  } catch (err) {
    console.warn("Could not load logs:", err);
  }
}

/* ── Settings ── */
function initSettings() {
  const themeSelect = document.getElementById("settings-theme-select");
  if (themeSelect) {
    themeSelect.value = currentTheme;
    themeSelect.addEventListener("change", (e) => {
      setTheme(e.target.value);
    });
  }
}

/* ── Helpers ── */
function hexToBase64(hexStr) {
  if (!hexStr) return "";
  const bytes = new Uint8Array(hexStr.match(/.{1,2}/g).map(byte => parseInt(byte, 16)));
  let binary = '';
  const len = bytes.byteLength;
  for (let i = 0; i < len; i++) {
    binary += String.fromCharCode(bytes[i]);
  }
  return window.btoa(binary);
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.innerText = text;
  return div.innerHTML;
}
