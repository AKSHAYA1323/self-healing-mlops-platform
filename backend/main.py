import os
import sys
import shutil
import tempfile
from fastapi import FastAPI, UploadFile, File, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles

current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.model_loader import manager
from backend.utility import save_upload_tmpfile, generate_heatmap_overlay
from backend.services.self_healing import self_healing_engine
from backend.services.devops import devops_service
from backend.services.monitoring import monitoring_service

# Routers
from backend.routes.ml_routes import router as ml_router
from backend.routes.devops_routes import router as devops_router
from backend.routes.monitoring_routes import router as monitoring_router
from backend.routes.self_healing_routes import router as self_healing_router
from backend.routes.logs_routes import router as logs_router

app = FastAPI(
    title="Self-Healing MLOps Platform API",
    description="AI-Powered Crowd Density Monitoring with Automated Deployment, Monitoring and Recovery",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API Routers
app.include_router(ml_router)
app.include_router(devops_router)
app.include_router(monitoring_router)
app.include_router(self_healing_router)
app.include_router(logs_router)

# Static files for the frontend dashboard
static_dir = os.path.join(project_root, "frontend", "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")


@app.get("/")
def home(request: Request):
    """
    Serve the modern interactive dashboard UI if opened in browser,
    or JSON response for API clients.
    """
    accept = request.headers.get("accept", "")
    index_file = os.path.join(static_dir, "index.html")
    if "text/html" in accept and os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "DeepVision Crowd Monitor API Running"}


@app.get("/dashboard")
def dashboard():
    """Direct route to the frontend dashboard."""
    index_file = os.path.join(static_dir, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "Dashboard frontend static files not found."}


@app.get("/health")
def health(response: Response):
    """
    Health check endpoint for Nagios, Docker healthcheck, and load balancer probes.
    Returns 503 if failure has been injected for self-healing demonstration.
    """
    if self_healing_engine.is_simulated_down:
        response.status_code = 503
        return {"status": "critical", "detail": "Service unavailable (simulated container failure)"}

    model_loaded = len(manager.models) > 0
    return {"status": "healthy", "model_loaded": model_loaded}


@app.get("/api/status")
def get_system_status():
    """Overall platform health status for overview status banner."""
    is_down = self_healing_engine.is_simulated_down
    docker_conn = devops_service.get_docker_connection()
    cicd = devops_service.get_cicd_status()

    if is_down:
        docker_status = "Stopped"
    elif docker_conn["connected"]:
        containers = devops_service.get_docker_containers()
        docker_status = containers[0]["status"] if containers else "Connected"
    else:
        docker_status = "Daemon Offline"

    return {
        "ml_api": "Stopped" if is_down else "Running",
        "docker": docker_status,
        "docker_connected": docker_conn["connected"],
        "docker_user": docker_conn["username"],
        "jenkins": cicd["status"],
        "jenkins_connected": cicd["connected"],
        "nagios": "Alert (Critical)" if is_down else "Active",
        "self_healing": self_healing_engine.status,
        "is_simulated_down": is_down,
        "uptime": self_healing_engine.get_uptime_str(),
        "last_recovery": self_healing_engine.last_recovery_time
    }


@app.get("/api/sample-image/{image_name}")
def get_sample_image_file(image_name: str):
    """Serve sample crowd images for live UI previews."""
    safe_name = os.path.basename(image_name)
    for sub in [("backend", "sample_images"), ("preprocessed_data", "part_A", "test_data", "images_resized")]:
        img_path = os.path.join(project_root, *sub, safe_name)
        if os.path.exists(img_path) and os.path.isfile(img_path):
            return FileResponse(img_path, media_type="image/jpeg")
    raise HTTPException(status_code=404, detail="Sample image not found")


# Backward compatibility routes
@app.get("/models")
def get_models_legacy():
    return {"models": list(manager.model_paths.keys())}


@app.post("/predict")
async def predict_default_legacy(file: UploadFile = File(...)):
    from backend.routes.ml_routes import predict_default
    return await predict_default(file)


@app.post("/predict/{model_name}")
async def predict_legacy(model_name: str, file: UploadFile = File(...)):
    from backend.routes.ml_routes import predict_model
    return await predict_model(model_name, file)
