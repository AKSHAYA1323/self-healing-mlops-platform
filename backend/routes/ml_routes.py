import os
import time
import glob
from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from fastapi.responses import JSONResponse
from typing import Optional

from backend.model_loader import manager
from backend.utility import (
    save_upload_tmpfile,
    generate_heatmap_overlay,
    generate_detection_result_image,
    detect_bounding_boxes,
    classify_density,
    calculate_confidence,
    process_video_file,
    load_cv2_image
)
from backend.services.mlflow_service import mlflow_service

router = APIRouter(prefix="/api", tags=["Machine Learning"])

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

@router.get("/models")
def get_models():
    """List available ML models and parameters."""
    return {
        "models": list(manager.model_paths.keys()),
        "details": mlflow_service.get_models_overview()
    }

def _get_sample_dir() -> str:
    """Return path to sample crowd images (bundled sample_images or preprocessed_data)."""
    bundled = os.path.join(PROJECT_ROOT, "backend", "sample_images")
    if os.path.exists(bundled) and glob.glob(os.path.join(bundled, "*.jpg")):
        return bundled
    return os.path.join(PROJECT_ROOT, "preprocessed_data", "part_A", "test_data", "images_resized")


@router.get("/sample-images")
def get_sample_images():
    """Return pre-packaged sample crowd images for quick 1-click evaluation."""
    sample_dir = _get_sample_dir()
    samples = []
    if os.path.exists(sample_dir):
        files = sorted(glob.glob(os.path.join(sample_dir, "*.jpg")))[:8]
        for f in files:
            fname = os.path.basename(f)
            samples.append({
                "id": fname,
                "name": fname,
                "path": f
            })
    return {"samples": samples}

@router.post("/predict/{model_name}")
async def predict_model(model_name: str, file: UploadFile = File(...)):
    """Predict crowd count and density map for specified model."""
    if model_name not in manager.model_paths:
        raise HTTPException(status_code=404, detail=f"Model '{model_name}' not found")

    suffix = os.path.splitext(file.filename)[1] if file.filename else ".jpg"
    tmp_path = None
    try:
        tmp_path = save_upload_tmpfile(file, suffix=suffix)
        t0 = time.time()
        density, count = manager.predict(model_name, tmp_path)
        elapsed = time.time() - t0
        
        heatmap_bytes = None
        if density is not None:
            heatmap_bytes = generate_heatmap_overlay(tmp_path, density)

        return JSONResponse({
            "model": model_name,
            "filename": file.filename,
            "predicted_count": count,
            "processing_time": round(elapsed, 3),
            "density_map": density.tolist() if density is not None else None,
            "heatmap_image": heatmap_bytes.hex() if heatmap_bytes is not None else None,
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass

@router.post("/predict")
async def predict_default(file: UploadFile = File(...)):
    """Default prediction route using SimpleCNN."""
    return await predict_model("SimpleCNN", file)

@router.post("/analyze/image")
async def analyze_image(
    file: Optional[UploadFile] = File(None),
    model_name: str = Form("SimpleCNN"),
    sample_id: Optional[str] = Form(None)
):
    """
    Complete Crowd Density Analysis endpoint matching reference dashboard:
    - People count
    - Density classification (Low, Medium, High, Overcrowded)
    - Model confidence
    - Processing time
    - Heatmap and Bounding Box detection visualization
    """
    if model_name not in manager.model_paths:
        model_name = "SimpleCNN"

    tmp_path = None
    cleanup = False

    try:
        # Handle uploaded file OR preset sample_id
        if file is not None and file.filename:
            suffix = os.path.splitext(file.filename)[1] if file.filename else ".jpg"
            tmp_path = save_upload_tmpfile(file, suffix=suffix)
            filename = file.filename
            cleanup = True
        elif sample_id:
            sample_dir = _get_sample_dir()
            sample_path = os.path.join(sample_dir, os.path.basename(sample_id))
            if not os.path.exists(sample_path):
                raise HTTPException(status_code=404, detail=f"Sample '{sample_id}' not found")
            tmp_path = sample_path
            filename = os.path.basename(sample_id)
            cleanup = False
        else:
            # Fallback to first available sample
            sample_dir = _get_sample_dir()
            candidates = glob.glob(os.path.join(sample_dir, "*.jpg"))
            if candidates:
                tmp_path = candidates[0]
                filename = os.path.basename(tmp_path)
                cleanup = False
            else:
                raise HTTPException(status_code=400, detail="No image file or sample provided.")

        t0 = time.time()
        density, count = manager.predict(model_name, tmp_path)
        elapsed = time.time() - t0

        # Classify density level and badge color
        density_info = classify_density(count)
        confidence = calculate_confidence(model_name, density, count)

        # Generate detection result image with green bounding boxes + heatmap overlay
        detection_image_bytes = generate_detection_result_image(tmp_path, density, draw_boxes=True)
        heatmap_image_bytes = generate_heatmap_overlay(tmp_path, density) if density is not None else None

        # Detect individual bounding box coordinates
        img = load_cv2_image(tmp_path)
        h, w = img.shape[:2] if img is not None else (400, 600)
        boxes = detect_bounding_boxes(density, w, h) if density is not None else []

        # Read original image bytes for preview display
        with open(tmp_path, "rb") as f:
            original_bytes = f.read()

        return JSONResponse({
            "status": "success",
            "model_used": model_name,
            "filename": filename,
            "predicted_count": round(count, 1),
            "people_count": int(round(count)),
            "crowd_density": density_info["level"],
            "badge_color": density_info["badge_color"],
            "density_alert": density_info["alert"],
            "confidence": f"{confidence}%",
            "processing_time": f"{elapsed:.2f} s",
            "processing_time_sec": round(elapsed, 3),
            "boxes_count": len(boxes),
            "bounding_boxes": boxes,
            "original_image_base64": original_bytes.hex(),
            "detection_image_base64": detection_image_bytes.hex(),
            "heatmap_image_base64": heatmap_image_bytes.hex() if heatmap_image_bytes else None
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if cleanup and tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass

@router.post("/analyze/video")
async def analyze_video(
    file: UploadFile = File(...),
    model_name: str = Form("SimpleCNN")
):
    """Analyze video frames for crowd density trends and peak congestion."""
    if model_name not in manager.model_paths:
        model_name = "SimpleCNN"

    suffix = os.path.splitext(file.filename)[1] if file.filename else ".mp4"
    tmp_path = None
    try:
        tmp_path = save_upload_tmpfile(file, suffix=suffix)
        result = process_video_file(tmp_path, manager.predict, model_name=model_name, frame_interval=15)
        result["filename"] = file.filename
        result["model_used"] = model_name
        return JSONResponse(result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass
