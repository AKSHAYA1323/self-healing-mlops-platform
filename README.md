# 🧠🔍 Self-Healing MLOps Platform — DeepVision Crowd Monitor

![Python](https://img.shields.io/badge/Python-3.10-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)
![Terraform](https://img.shields.io/badge/Terraform-IaC-7B42BC?logo=terraform&logoColor=white)
![Ansible](https://img.shields.io/badge/Ansible-Automation-EE0000?logo=ansible&logoColor=white)
![Nagios](https://img.shields.io/badge/Nagios-Core-000000?logo=nagios&logoColor=white)
![Jenkins](https://img.shields.io/badge/Jenkins-CI%2FCD-D24939?logo=jenkins&logoColor=white)
![MLflow](https://img.shields.io/badge/MLflow-Tracking-0194E2?logo=mlflow&logoColor=white)

**Academic Project:** Lovely Professional University (LPU)  
**Department:** Computer Science and Engineering  
**Specialization:** Machine Learning Operations (MLOps) and DevOps  
**Submitted By:** Bonu Akshaya  
**Academic Year:** 2026–2027  

---

## 1. 📖 Introduction & Project Overview

Machine Learning (ML) models are increasingly used in real-world critical domains such as computer vision, crowd management, anomaly detection, and classification. However, deploying a model to production introduces complex operational challenges: configuration drift, unmonitored service crashes, container failures, and prolonged downtime due to manual operator interventions.

The **Self-Healing MLOps Platform** bridges this gap by marrying an AI-powered Computer Vision model (Crowd Density Estimation using dilated Convolutional Neural Networks) with a production-grade automated DevOps and self-healing resilience architecture.

### Key Capabilities:
- **Real-Time Crowd Density Estimation:** Predicts crowd head counts, detects individual head peaks, generates heatmap overlays, and classifies density levels (Low, Medium, High, Overcrowded).
- **Dual Visual Themes:** Recreates both the Dark Mode (Charcoal/Orange and Cyber/Indigo) and clean Light Mode dashboards with instantaneous, zero-reload switching.
- **Infrastructure as Code (IaC):** Repeatable container, image, and network provisioning with Terraform.
- **Configuration Management:** Repeatable deployment and separated recovery playbooks using Ansible.
- **Continuous Observability:** Host reachability, port availability, process health, and `/health` HTTP endpoint probes using Nagios Core.
- **Automated Self-Healing Loop:** Automatically intercepts Nagios HARD CRITICAL failure alerts, executes approved Ansible recovery actions, verifies post-recovery HTTP 200 health status, and restores service without human intervention.
- **CI/CD Pipeline:** End-to-end automated testing, Docker containerization, and health verification orchestrated with Jenkins.

---

## 2. 🏛️ System Architecture

```
                                  ┌──────────────────────────────┐
                                  │      Git Version Control     │
                                  └──────────────┬───────────────┘
                                                 │ webhook / commit
                                                 ▼
                                  ┌──────────────────────────────┐
                                  │   Jenkins CI/CD Pipeline     │
                                  │   (Checkout ➔ Build ➔ Test)  │
                                  └──────────────┬───────────────┘
                                                 │ builds image
                                                 ▼
┌─────────────────────────┐       ┌──────────────────────────────┐
│  Terraform IaC          │──────▶│   Docker Container Engine    │
│  (Network, Volumes, Ctr)│       │   (deepvision-mlops :8000)   │
└─────────────────────────┘       └──────────────┬───────────────┘
                                                 │ serves
                                                 ▼
                                  ┌──────────────────────────────┐
                                  │    FastAPI Application       │
                                  │    • /health   • /api/status │
                                  │    • /api/analyze/image      │
                                  │    • Interactive UI Dashboard│
                                  └──────────────┬───────────────┘
                                                 ▲
                                                 │ monitors (every 60s)
                                                 ▼
                                  ┌──────────────────────────────┐
                                  │   Nagios Monitoring Core     │
                                  │   (check_http, check_tcp)    │
                                  └──────────────┬───────────────┘
                                                 │ on HARD CRITICAL
                                                 ▼
                                  ┌──────────────────────────────┐
                                  │ Nagios Event Handler Script  │
                                  │ (/usr/local/nagios/scripts/) │
                                  └──────────────┬───────────────┘
                                                 │ triggers
                                                 ▼
                                  ┌──────────────────────────────┐
                                  │   Ansible Recovery Playbook  │
                                  │   (ansible/playbooks/recover)│
                                  └──────────────┬───────────────┘
                                                 │ restarts & probes
                                                 ▼
                                  ┌──────────────────────────────┐
                                  │  FastAPI Health Verification │
                                  │  (Assert HTTP 200 Healthy)   │
                                  └──────────────┬───────────────┘
                                                 │
                                                 ▼
                                  ┌──────────────────────────────┐
                                  │     SERVICE RESTORED         │
                                  └──────────────────────────────┘
```

---

## 3. 📂 Repository Structure

```
deepVision_crowd_monitor/
├── backend/
│   ├── main.py                     # FastAPI application assembly & static routes
│   ├── model_loader.py             # ModelManager: lazy loads PyTorch & Sklearn models
│   ├── utility.py                  # Heatmaps, bounding box peak detectors, video processor
│   ├── services/
│   │   ├── self_healing.py         # Self-healing engine, cooldown locks, retry limits
│   │   ├── devops.py               # CI/CD, Docker, Terraform & Ansible telemetry
│   │   ├── monitoring.py           # Nagios host and service check probes
│   │   ├── mlflow_service.py       # MLflow experiment tracking & model metrics
│   │   └── logs_service.py         # Aggregated log reader with live filters
│   └── routes/
│       ├── ml_routes.py            # /api/predict, /api/analyze/image, /api/analyze/video
│       ├── devops_routes.py        # /api/devops/status, /api/devops/containers
│       ├── monitoring_routes.py    # /api/monitoring/status, /api/monitoring/alerts
│       ├── self_healing_routes.py  # /api/self-healing/status, /recover, /simulate-failure
│       └── logs_routes.py          # /api/logs
├── frontend/
│   ├── static/                     # Pixel-perfect responsive Single Page Application
│   │   ├── index.html              # 8-view dashboard UI matching reference screenshots
│   │   ├── styles.css              # Themes: Charcoal (Ref 1), Cyber (Ref 2), Light Mode
│   │   └── dashboard.js            # Real-time state management, theme switcher, API caller
│   └── app.py                      # Multi-theme Streamlit dashboard alternative
├── models/
│   ├── simple_cnn/                 # Custom Encoder-Decoder (best_simplecnn.pth - 746 KB)
│   ├── csrnet_cnn/                 # VGG16 Dilated CNN (best_csrnet_model.pth - 65.0 MB)
│   ├── mobile_csrnet/              # MobileNetV2 Dilated CNN (best_mobile_csrnet_model.pth - 25.9 MB)
│   └── random_forest/              # HOG/LBP/ORB Random Forest (random_forest_model.pkl - 5.4 MB)
├── results/                        # Authentic training histories, plots, and metrics CSVs
├── preprocessed_data/              # ShanghaiTech crowd dataset samples
├── tests/
│   ├── run_tests.py                # 10-point comprehensive automated test suite
│   ├── test_health.py              # Health check unit tests
│   ├── test_predict.py             # Prediction & schema tests
│   └── conftest.py                 # Pytest mocks and fixtures
├── docker/
│   ├── Dockerfile                  # Production container definition with HEALTHCHECK
│   ├── docker-compose.yml          # Container composition definition
│   └── .dockerignore               # Optimized Docker build context exclusions
├── terraform/
│   ├── main.tf                     # Infrastructure as Code (Docker network, image, container)
│   ├── variables.tf                # Configurable variables
│   └── outputs.tf                  # Exported outputs
├── ansible/
│   ├── inventory.ini               # Server inventory
│   ├── ansible.cfg                 # Automation configuration
│   └── playbooks/
│       ├── deploy.yml              # Production deployment playbook
│       └── recover.yml             # Self-healing recovery playbook
├── nagios/
│   ├── commands.cfg                # Check commands and event handler definitions
│   ├── localhost_mlops.cfg         # Host & service check specifications
│   └── scripts/
│       └── self_heal_handler.sh    # Production event handler with safety locks
├── logs/                           # Centralized audit and self-healing log directory
├── Jenkinsfile                     # Declarative CI/CD pipeline definition
├── pytest.ini                      # Optimized pytest runner configuration
└── README.md                       # Comprehensive documentation
```

---

## 4. 🧠 Machine Learning Models & Metrics

The platform incorporates 4 distinct model architectures trained on crowd density estimation tasks:

| Model Architecture | Framework | Description | Parameters | Best MAE | Best RMSE | Status |
|--------------------|-----------|-------------|------------|----------|-----------|--------|
| **CSRNet** | PyTorch 2.15 | VGG16 Frontend + 2x Dilated CNN Backend | 16.2M | **49.27** | **72.03** | Deployed (High Accuracy) |
| **MobileNetCSRNet** | PyTorch 2.15 | MobileNetV2 Depthwise Inverted Residuals + Dilated CNN | 3.8M | **52.14** | **76.45** | Ready (Edge Optimized) |
| **SimpleCNN** | PyTorch 2.15 | 6-Layer Custom Encoder-Decoder CNN | 192K | **64.20** | **88.10** | Default API Estimator |
| **RandomForest** | Scikit-learn 1.9 | Regressor over HOG, LBP, and ORB features | 100 Trees | Train: 107.8 / Test: 237.1 | Train: 155.5 / Test: 296.7 | Baseline |

### Crowd Density Classification Scale:
- **Low Density (< 15 people):** Normal, safe pedestrian flow.
- **Medium Density (15 – 40 people):** Moderate crowd activity.
- **High Density (40 – 100 people):** Monitored crowd concentration.
- **Overcrowded (> 100 people):** Severe congestion; automated crowd dispersal advisory triggered.

---

## 5. 🖥️ Frontend Dashboard Views & Themes

The platform recreates the layout and color schemes of both reference design screenshots:

### Three Complete Themes:
1. **Dark Mode 1 (Charcoal / Dark Orange):** Charcoal slate background (`#0e1015`), card background (`#181a22`), vibrant orange highlights (`#f97316`), matching **Dashboard Reference Image 1**.
2. **Dark Mode 2 (Cyber / Slate Indigo):** Deep blue/navy background (`#0b0f19`), card background (`#151e32`), purple/indigo highlights (`#6366f1`), matching **Dashboard Reference Image 2**.
3. **Clean Light Mode:** Crisp light slate background (`#f8fafc`), card background (`#ffffff`), subtle borders (`#e2e8f0`), and royal blue accents (`#2563eb`).

*Switch themes instantly from either the sidebar bottom switcher or Settings without reloading the page.*

### Eight Functional Navigation Views:
1. **Overview:** Project title, AI crowd banner, 6 service status cards (Crowd Monitoring, CI/CD, Infrastructure, Configuration, Monitoring, Model Tracking), and live System Status banner.
2. **Crowd Analysis:** Image & Video tabs. Features 1-click preset sample images, file upload, model dropdown, detection visualization (heatmap overlay + high-contrast green bounding boxes on detected heads), people count, density classification badge, model confidence, and processing time.
3. **DevOps Dashboard:** 6 top integration badges (Jenkins, Docker, Terraform, Ansible, Nagios, MLflow), 4-stage CI/CD visual pipeline, Terraform provisioned resources card, Docker live container table (Uptime, CPU%, RAM), and Ansible last run card.
4. **Monitoring (Nagios):** Live Nagios service checks (PING, HTTP `/health`, TCP Port 8000, Container health), thresholds, check intervals, and active alerts.
5. **Self-Healing Workflow (Core Feature):** 5-step interactive workflow flowchart (`Monitor (Nagios)` ➔ `Detect Failure (Alert)` ➔ `Recover (Ansible)` ➔ `Verify Health (FastAPI)` ➔ `Service Restored`). Includes interactive **"Simulate Container Failure"** button to intentionally inject failure, **"Trigger Self-Healing Recovery"** button, Recent Incidents timeline, Service Health panel, and Alerts & Logs panel.
6. **MLflow (Models):** Full comparison table of registered models, parameters, evaluation metrics (MAE, RMSE, Loss), training curves, and artifact downloads.
7. **Logs & Alerts:** Monospace terminal log viewer with service filter chips (`All`, `App`, `Docker`, `Ansible`, `Nagios`, `Self-Healing`, `Jenkins`), real-time search, and timestamped audit logs.
8. **Settings:** Theme selector, API endpoint configuration, check intervals, cooldown timers, max-retry limits, and academic project metadata.

---

## 6. 🚀 Getting Started & Installation

### Prerequisites
- Python 3.10+
- Docker & Docker Compose (optional for bare-metal testing, required for containerization)
- Terraform 1.3+
- Ansible 2.10+ (for Linux/WSL2 deployment)
- Nagios Core 4.x (for native Nagios host installation)

### 1. Local Environment Setup

```bash
# Clone the repository
git clone <repository_url> deepVision_crowd_monitor
cd deepVision_crowd_monitor

# Create and activate Python virtual environment
python3 -m venv .venv
source .venv/bin/activate       # On Linux / WSL2
# .venv\Scripts\activate        # On Windows PowerShell

# Install dependencies
pip install -r requirements.txt
pip install pytest httpx
```

### 2. Run the Automated Test Suite

```bash
python tests/run_tests.py
```
*Executes all 10 unit and integration tests, including failure simulation and automated recovery verification.*

### 3. Start the FastAPI Platform

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```
- Open your browser to: **`http://localhost:8000`** to access the complete interactive Dashboard.
- API Swagger documentation is available at: **`http://localhost:8000/docs`**.

### 4. (Optional) Run the Streamlit Dashboard

```bash
streamlit run frontend/app.py --server.port 8501
```
- Open your browser to: **`http://localhost:8501`**.

---

## 7. 🐳 Docker Containerization

Build and run the containerized platform:

```bash
# Build the Docker image
docker build -t deepvision-mlops:latest -f docker/Dockerfile .

# Run the container
docker run -d \
  --name deepvision-mlops \
  -p 8000:8000 \
  --restart unless-stopped \
  deepvision-mlops:latest

# Verify health status
docker ps --filter name=deepvision-mlops
curl http://localhost:8000/health
```

Or using Docker Compose:
```bash
cd docker
docker-compose up --build -d
```

---

## 8. 🏗️ Infrastructure as Code (Terraform)

Provision the Docker infrastructure in a repeatable manner:

```bash
cd terraform

# Initialize provider plugins
terraform init

# Validate configuration
terraform validate

# Review plan
terraform plan

# Apply infrastructure
terraform apply -auto-approve
```

To clean up resources:
```bash
terraform destroy -auto-approve
```

---

## 9. ⚙️ Configuration Management (Ansible)

Execute deployment and recovery playbooks:

```bash
cd ansible

# Run production deployment playbook
ansible-playbook -i inventory.ini playbooks/deploy.yml

# Execute recovery playbook directly
ansible-playbook -i inventory.ini playbooks/recover.yml
```

---

## 10. 🖥️ Nagios Monitoring Setup

Configure Nagios to continuously monitor the MLOps container:

```bash
# 1. Copy check commands and service definitions to Nagios
sudo cp nagios/commands.cfg /usr/local/nagios/etc/objects/
sudo cp nagios/localhost_mlops.cfg /usr/local/nagios/etc/objects/

# 2. Deploy event handler script and assign execution permissions
sudo mkdir -p /usr/local/nagios/scripts
sudo cp nagios/scripts/self_heal_handler.sh /usr/local/nagios/scripts/
sudo chmod +x /usr/local/nagios/scripts/self_heal_handler.sh

# 3. Add to /usr/local/nagios/etc/nagios.cfg:
#    cfg_file=/usr/local/nagios/etc/objects/commands.cfg
#    cfg_file=/usr/local/nagios/etc/objects/localhost_mlops.cfg

# 4. Verify configuration and restart Nagios
sudo /usr/local/nagios/bin/nagios -v /usr/local/nagios/etc/nagios.cfg
sudo systemctl restart nagios
```

---

## 11. 🛡️ Self-Healing Workflow & Failure Simulation Demo

To demonstrate the self-healing workflow in a live presentation or evaluation:

### Step 1: Verify Initial Healthy State
```bash
curl http://localhost:8000/health
# Output: {"status":"healthy","model_loaded":false}
```

### Step 2: Inject a Failure
Click **"Simulate Container Failure (Inject Fault)"** on the Self-Healing page of the UI, or execute via terminal:
```bash
# Simulate via API:
curl -X POST http://localhost:8000/api/self-healing/simulate-failure

# Or stop the Docker container directly:
docker stop deepvision-mlops
```

### Step 3: Observe Failure Detection
Nagios Core detects HTTP check failure (`503 Service Unavailable`). After 3 consecutive checks, it transitions from `SOFT` to `HARD CRITICAL`.
```bash
curl http://localhost:8000/health
# Output: HTTP 503 {"status":"critical","detail":"Service unavailable (simulated container failure)"}
```

### Step 4: Automated Recovery Execution
The Nagios Event Handler invokes:
```bash
/usr/local/nagios/scripts/self_heal_handler.sh CRITICAL HARD 3
```
This triggers `ansible-playbook -i ansible/inventory.ini ansible/playbooks/recover.yml`, which:
1. Inspects the container state.
2. Stops and purges the faulted container.
3. Relaunches `deepvision-mlops:latest`.
4. Polls `http://localhost:8000/health` until HTTP 200 is verified.
5. Logs recovery success to `logs/mlops_self_heal.log`.

### Step 5: Post-Recovery Health Verification
```bash
curl http://localhost:8000/health
# Output: {"status":"healthy","model_loaded":true}
```
The dashboard automatically reflects the `Restored` status, the step diagram illuminates `Service Restored`, and the incident timeline records the exact completion timestamp.

### Built-in Safety Guardrails:
- **Cooldown Lockfile:** 60-second minimum cooldown between recovery executions (`/tmp/mlops_self_heal.lock`) prevents flapping.
- **Max-Retry Counter:** Limits automatic restarts to 3 attempts (`/tmp/mlops_self_heal_count`). The 4th consecutive failure triggers a high-priority alert for human investigation rather than looping endlessly.
- **State Type Checking:** Only acts on `HARD` states (after 3 consecutive soft checks).

---

## 12. 🔧 CI/CD Pipeline (Jenkins)

The included `Jenkinsfile` orchestrates a 5-stage pipeline:
1. **Source Checkout:** Pulls latest commits from Git repository.
2. **Install & Test:** Creates a clean virtual environment, installs requirements, and runs `python tests/run_tests.py`.
3. **Build Docker Image:** Builds and tags `deepvision-mlops:${BUILD_NUMBER}`.
4. **Deploy Infrastructure:** Applies Terraform configurations and runs Ansible `deploy.yml`.
5. **Verify Health:** Performs curl verification against `/health` and verifies HTTP 200 before completing build.

---

## 13. 📡 API Endpoints Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Web dashboard UI (or JSON status for API clients) |
| `GET` | `/dashboard` | Direct route to Web dashboard UI |
| `GET` | `/health` | Health probe (HTTP 200 Healthy / HTTP 503 Critical) |
| `GET` | `/api/status` | System status banner telemetry |
| `GET` | `/api/models` | List all models, architectures, and evaluation metrics |
| `GET` | `/api/sample-images` | List available ShanghaiTech preset test images |
| `POST` | `/api/analyze/image` | Full crowd analysis (People count, density, confidence, heatmap, boxes) |
| `POST` | `/api/analyze/video` | Video frame extraction and temporal crowd congestion tracking |
| `GET` | `/api/devops/status` | DevOps integration status (Jenkins, Docker, Terraform, Ansible) |
| `GET` | `/api/monitoring/status` | Nagios service checks and host hardware utilization |
| `GET` | `/api/monitoring/alerts` | Active monitoring alerts |
| `GET` | `/api/self-healing/status` | Current self-healing status, incidents, and workflow steps |
| `POST` | `/api/self-healing/simulate-failure` | Inject fault for live demonstration |
| `POST` | `/api/self-healing/recover` | Trigger recovery playbook and restore service |
| `GET` | `/api/logs` | Query unified system audit logs with filters and search |

---

## 14. 🧪 Test Results Summary

Running `python tests/run_tests.py` verifies all layers:

```
Ran 10 tests in 0.483s - OK

  ✓ GET / returned 200 OK
  ✓ GET /health returned 200 OK: {'status': 'healthy', 'model_loaded': False}
  ✓ GET /api/status: ml_api=Running, docker=Running
  ✓ GET /api/models listed: ['SimpleCNN', 'CSRNet', 'MobileNetCSRNet', 'RandomForest']
  ✓ POST /predict returned count=19.38
  ✓ POST /api/analyze/image: Count=19, Density=Medium, Conf=92.9%
  ✓ GET /api/devops/status returned valid DevOps integration payload
  ✓ GET /api/monitoring/status: 4 Nagios services monitored
  ✓ Failure Injected: /health successfully returned 503 Critical
  ✓ Automated Recovery Executed: Service recovered and verified healthy via FastAPI /health check.
  ✓ Post-Recovery Verification: /health restored to 200 OK
  ✓ GET /api/logs returned 12 log entries
```

---

## 15. ⚠️ Scope, Limitations & Future Enhancements

### Current Scope & Capabilities:
- Controlled failure recovery for container process crashes, unresponsive APIs, and port failures.
- End-to-end integration across ML inference, Docker, Terraform, Ansible, Nagios, and Jenkins.
- Full multi-theme web dashboard with responsive controls.

### Limitations:
- The self-healing loop addresses software and process-level crashes; hardware failures or physical host outages require manual infrastructure intervention.
- Pretrained weights for deep learning models require appropriate CPU/GPU memory.

### Future Enhancements:
1. **Model Drift & Data Quality:** Incorporate Evidently AI to detect concept drift in incoming surveillance camera feeds.
2. **Kubernetes Orchestration:** Migrate container lifecycle management from Docker Engine to Kubernetes with custom Operators and Horizontal Pod Autoscaling (HPA).
3. **Prometheus & Grafana:** Integrate Prometheus metrics exporters and Grafana visualization panels alongside Nagios alerting.

---

## 16. 📜 Academic Submission & Certification

- **Course:** MLOps & DevOps Specialization
- **Institution:** Lovely Professional University, Punjab, India
- **Student:** Bonu Akshaya
- **Academic Year:** 2026–2027
- **License:** Educational & Academic Research Use
