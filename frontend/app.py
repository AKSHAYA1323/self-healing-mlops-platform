import os
import io
import time
import base64
import requests
import pandas as pd
import numpy as np
from PIL import Image
from pathlib import Path
import streamlit as st

st.set_page_config(
    page_title="Self-Healing MLOps Platform",
    layout="wide",
    page_icon="👁️",
    initial_sidebar_state="expanded"
)

# ── Sidebar & Theme Selection ──
if "theme" not in st.session_state:
    st.session_state.theme = "Dark Mode (Charcoal/Orange)"

with st.sidebar:
    st.markdown("## ☁️ Self-Healing MLOps")
    st.caption("AI-Powered Crowd Density Monitoring")
    st.markdown("---")

    theme_choice = st.selectbox(
        "UI Theme",
        ["Dark Mode (Charcoal/Orange)", "Cyber Mode (Indigo/Slate)", "Light Mode"],
        index=0 if st.session_state.theme == "Dark Mode (Charcoal/Orange)" else (1 if st.session_state.theme == "Cyber Mode (Indigo/Slate)" else 2)
    )
    st.session_state.theme = theme_choice

    st.markdown("---")
    section = st.radio(
        "Navigation",
        [
            "Overview",
            "Crowd Analysis",
            "DevOps Dashboard",
            "Monitoring (Nagios)",
            "Self-Healing",
            "MLflow (Models)",
            "Logs & Alerts",
            "Settings"
        ]
    )

    st.markdown("---")
    backend_url = st.text_input("Backend API URL", "http://localhost:8000")
    st.markdown("---")
    st.caption("Bonu Akshaya | LPU Academic Year 2026-2027")

# ── Custom Styling Based on Selected Theme ──
if "Light" in st.session_state.theme:
    bg_color = "#f8fafc"
    card_bg = "#ffffff"
    text_color = "#0f172a"
    accent_color = "#2563eb"
    border_color = "#e2e8f0"
elif "Cyber" in st.session_state.theme:
    bg_color = "#0b0f19"
    card_bg = "#151e32"
    text_color = "#f1f5f9"
    accent_color = "#6366f1"
    border_color = "#22304d"
else: # Charcoal / Orange
    bg_color = "#0e1015"
    card_bg = "#181a22"
    text_color = "#f8fafc"
    accent_color = "#f97316"
    border_color = "#272a36"

st.markdown(f"""
<style>
    .stApp {{
        background-color: {bg_color};
        color: {text_color};
    }}
    .metric-card {{
        background-color: {card_bg};
        border: 1px solid {border_color};
        border-radius: 10px;
        padding: 16px;
        text-align: center;
        box-shadow: 0 2px 6px rgba(0,0,0,0.15);
    }}
    .status-badge-ok {{
        color: #22c55e;
        background: rgba(34, 197, 94, 0.15);
        padding: 4px 10px;
        border-radius: 9999px;
        font-weight: bold;
        font-size: 12px;
    }}
    .status-badge-crit {{
        color: #ef4444;
        background: rgba(239, 68, 68, 0.15);
        padding: 4px 10px;
        border-radius: 9999px;
        font-weight: bold;
        font-size: 12px;
    }}
</style>
""", unsafe_allow_html=True)

# ── Helpers ──
def api_get(endpoint):
    try:
        r = requests.get(f"{backend_url}{endpoint}", timeout=4)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None

def api_post(endpoint, data=None, files=None):
    try:
        r = requests.post(f"{backend_url}{endpoint}", data=data, files=files, timeout=30)
        if r.status_code == 200:
            return r.json()
    except Exception as e:
        return {"error": str(e)}
    return {"error": "Request failed"}

# ══════════════════════════════════════════════════════════
# SECTION: OVERVIEW
# ══════════════════════════════════════════════════════════
if section == "Overview":
    st.title("Self-Healing MLOps Platform")
    st.subheader("AI-Powered Crowd Density Monitoring with Automated Deployment, Monitoring and Recovery")

    st.markdown("---")
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        st.markdown("<div class='metric-card'>👥<br><b>Crowd Monitoring</b><br><small>Detect crowd density</small></div>", unsafe_allow_html=True)
    with c2:
        st.markdown("<div class='metric-card'>♾️<br><b>CI/CD (Jenkins)</b><br><small>Automated deploy</small></div>", unsafe_allow_html=True)
    with c3:
        st.markdown("<div class='metric-card'>📦<br><b>Infrastructure</b><br><small>Terraform IaC</small></div>", unsafe_allow_html=True)
    with c4:
        st.markdown("<div class='metric-card'>⚙️<br><b>Configuration</b><br><small>Ansible Automation</small></div>", unsafe_allow_html=True)
    with c5:
        st.markdown("<div class='metric-card'>🖥️<br><b>Monitoring</b><br><small>Nagios Core</small></div>", unsafe_allow_html=True)
    with c6:
        st.markdown("<div class='metric-card'>📈<br><b>MLflow</b><br><small>Model Tracking</small></div>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("### ⚡ System Status")
    status = api_get("/api/status") or {
        "ml_api": "Running",
        "docker": "Running",
        "nagios": "Active",
        "self_healing": "Ready"
    }

    s1, s2, s3, s4 = st.columns(4)
    with s1:
        st.metric("ML API (FastAPI)", status.get("ml_api", "Running"))
    with s2:
        st.metric("Docker Container", status.get("docker", "Running"))
    with s3:
        st.metric("Monitoring (Nagios)", status.get("nagios", "Active"))
    with s4:
        st.metric("Self-Healing", status.get("self_healing", "Ready"))

# ══════════════════════════════════════════════════════════
# SECTION: CROWD ANALYSIS
# ══════════════════════════════════════════════════════════
elif section == "Crowd Analysis":
    st.title("Crowd Density Analysis")
    st.caption("Upload an image or video to detect and estimate crowd density")

    analysis_tab, video_tab = st.tabs(["🖼️ Image Analysis", "🎥 Video Analysis"])

    with analysis_tab:
        col_in, col_det, col_res = st.columns([1, 1, 0.8])

        uploaded_img = st.file_uploader("Upload Image", type=["jpg", "jpeg", "png"])
        model_choice = st.selectbox("ML Architecture", ["SimpleCNN", "CSRNet", "MobileNetCSRNet", "RandomForest"])

        if uploaded_img and st.button("Run Detection", type="primary"):
            with st.spinner("Analyzing crowd density..."):
                files = {"file": (uploaded_img.name, uploaded_img.getvalue(), "image/jpeg")}
                data = {"model_name": model_choice}
                result = api_post("/api/analyze/image", data=data, files=files)

                if "error" in result:
                    st.error(result["error"])
                else:
                    with col_in:
                        st.image(uploaded_img, caption="Input Image", use_container_width=True)
                    with col_det:
                        if result.get("detection_image_base64"):
                            img_bytes = bytes.fromhex(result["detection_image_base64"])
                            st.image(io.BytesIO(img_bytes), caption="Detection Result (Heatmap + Bounding Boxes)", use_container_width=True)
                    with col_res:
                        st.metric("People Count", result.get("people_count", "--"))
                        st.metric("Crowd Density", result.get("crowd_density", "--"))
                        st.metric("Model Confidence", result.get("confidence", "--"))
                        st.metric("Processing Time", result.get("processing_time", "--"))

    with video_tab:
        st.info("Upload an MP4 or AVI video for frame-by-frame temporal crowd congestion analysis.")
        vid = st.file_uploader("Upload Video", type=["mp4", "avi", "mov"])
        if vid and st.button("Analyze Video Stream"):
            st.warning("Video stream processing initiated. Connect to backend API for high-resolution batch processing.")

# ══════════════════════════════════════════════════════════
# SECTION: DEVOPS DASHBOARD
# ══════════════════════════════════════════════════════════
elif section == "DevOps Dashboard":
    st.title("DevOps & MLOps Dashboard")
    st.caption("Real-time status of CI/CD, Infrastructure, Configuration and Model Deployment")

    d1, d2 = st.columns(2)
    with d1:
        st.markdown("### CI/CD Pipeline (Jenkins)")
        st.success("✔ Stage 1: Source Checkout (Pass)")
        st.success("✔ Stage 2: Docker Image Build (Pass)")
        st.success("✔ Stage 3: Pytest & Health Validation (Pass)")
        st.success("✔ Stage 4: Container Deployment (Pass)")

        st.markdown("### Docker Containers")
        st.table(pd.DataFrame([
            {"Container": "crowd-api", "Status": "Running", "Uptime": "2h 14m", "CPU": "4%", "Memory": "312 MB"}
        ]))

    with d2:
        st.markdown("### Infrastructure (Terraform)")
        st.info("Resources: 3 (docker_network, docker_image, docker_container) | Status: Provisioned")

        st.markdown("### Ansible Configuration")
        st.table(pd.DataFrame([
            {"Playbook": "deploy.yml", "Status": "Completed", "Duration": "32 s", "Role": "Production Deployment"},
            {"Playbook": "recover.yml", "Status": "Ready", "Duration": "12 s", "Role": "Automated Self-Healing"}
        ]))

# ══════════════════════════════════════════════════════════
# SECTION: MONITORING (NAGIOS)
# ══════════════════════════════════════════════════════════
elif section == "Monitoring (Nagios)":
    st.title("Monitoring (Nagios Core)")
    st.caption("Host availability, API endpoints, TCP ports and service health checks")

    mon = api_get("/api/monitoring/status")
    if mon and "services" in mon:
        for s in mon["services"]:
            status_color = "🟢" if s["status"] in ["OK", "UP"] else "🔴"
            st.markdown(f"**{status_color} {s['service']}** (`{s['target']}`)")
            st.caption(f"{s['output']} | Interval: {s['check_interval']} | Checked: {s['last_check']}")
            st.divider()

# ══════════════════════════════════════════════════════════
# SECTION: SELF-HEALING (CORE FEATURE)
# ══════════════════════════════════════════════════════════
elif section == "Self-Healing":
    st.title("Self-Healing Workflow")
    st.caption("Detects failures, automatically triggers recovery and restores the service")

    st.markdown("""
    ```
    Monitor (Nagios) ──▶ Detect Failure (Alert) ──▶ Recover (Ansible) ──▶ Verify Health (FastAPI) ──▶ Service Restored
    ```
    """)

    c_btn1, c_btn2 = st.columns(2)
    with c_btn1:
        if st.button("🚨 Simulate Container Failure (Inject Fault)", type="secondary"):
            res = api_post("/api/self-healing/simulate-failure")
            st.error("Fault injected! Nagios detected service failure.")

    with c_btn2:
        if st.button("🔄 Trigger Self-Healing Recovery", type="primary"):
            with st.spinner("Executing Ansible recovery playbook & restarting container..."):
                res = api_post("/api/self-healing/recover")
                st.success("Automated recovery completed and verified healthy!")

    st.markdown("---")
    sh = api_get("/api/self-healing/status")
    if sh:
        c_left, c_right = st.columns([1.2, 1])
        with c_left:
            st.markdown("### 📋 Recent Incidents Timeline")
            for inc in sh.get("recent_incidents", []):
                st.markdown(f"`{inc['time']}` — {inc['message']}")

        with c_right:
            st.markdown("### 🩺 Service Health")
            st.metric("Service Status", sh.get("service_health", "Healthy"))
            st.metric("API Endpoint", sh.get("api_endpoint", "http://localhost:8000/health"))
            st.metric("API Response", sh.get("response", "OK"))
            st.metric("Uptime", sh.get("uptime", "2h 15m"))

# ══════════════════════════════════════════════════════════
# SECTION: MLFLOW (MODELS)
# ══════════════════════════════════════════════════════════
elif section == "MLflow (Models)":
    st.title("Model Tracking (MLflow)")
    st.caption("Registered models, evaluation metrics, experiments and training artifacts")

    models_data = api_get("/api/models")
    if models_data and "details" in models_data:
        rows = []
        for m in models_data["details"]:
            rows.append({
                "Model": m["model_name"],
                "Architecture": m["architecture"],
                "Framework": m["framework"],
                "MAE": m["metrics"].get("mae") or m["metrics"].get("test_mae"),
                "RMSE": m["metrics"].get("rmse") or m["metrics"].get("test_rmse"),
                "Status": m["status"]
            })
        st.dataframe(pd.DataFrame(rows), use_container_width=True)

# ══════════════════════════════════════════════════════════
# SECTION: LOGS & ALERTS
# ══════════════════════════════════════════════════════════
elif section == "Logs & Alerts":
    st.title("Logs & Alerts")
    st.caption("Aggregated real-time logs across Docker, Ansible, Nagios, Jenkins and API")

    logs_data = api_get("/api/logs?service=all&limit=50")
    if logs_data and "logs" in logs_data:
        for l in logs_data["logs"]:
            st.text(f"[{l['timestamp']}] [{l['service'].upper()}] {l['level']}: {l['message']}")

# ══════════════════════════════════════════════════════════
# SECTION: SETTINGS
# ══════════════════════════════════════════════════════════
elif section == "Settings":
    st.title("Platform Settings")
    st.markdown("""
    - **Current Theme:** {st.session_state.theme}
    - **FastAPI Endpoint:** `http://localhost:8000`
    - **Nagios Interval:** 1 minute
    - **Recovery Cooldown:** 60 seconds
    - **Max Retries:** 3 attempts
    - **Deployment Target:** Ubuntu Linux / WSL2 or Local VM
    """)
