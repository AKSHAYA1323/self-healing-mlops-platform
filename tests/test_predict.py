"""Tests for the POST /predict endpoints."""

import io
import numpy as np
from PIL import Image
from unittest.mock import patch


def _make_test_image() -> bytes:
    """Create a small synthetic JPEG image for testing."""
    img = Image.fromarray(
        np.random.randint(0, 255, (64, 64, 3), dtype=np.uint8)
    )
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)
    return buf.read()


def test_predict_unknown_model_404(client):
    """Requesting a non-existent model should return 404."""
    image_bytes = _make_test_image()
    response = client.post(
        "/predict/NonExistentModel",
        files={"file": ("test.jpg", image_bytes, "image/jpeg")},
    )
    assert response.status_code == 404


def test_predict_simplecnn_returns_count(client):
    """SimpleCNN prediction should return predicted_count."""
    image_bytes = _make_test_image()
    with patch("backend.routes.ml_routes.generate_heatmap_overlay", return_value=b"\xff\xd8\xff"):
        response = client.post(
            "/predict/SimpleCNN",
            files={"file": ("test.jpg", image_bytes, "image/jpeg")},
        )
    assert response.status_code == 200
    data = response.json()
    assert "predicted_count" in data
    assert isinstance(data["predicted_count"], (int, float))


def test_predict_default_alias(client):
    """POST /predict (no model name) should use SimpleCNN as default."""
    image_bytes = _make_test_image()
    with patch("backend.routes.ml_routes.generate_heatmap_overlay", return_value=b"\xff\xd8\xff"):
        response = client.post(
            "/predict",
            files={"file": ("test.jpg", image_bytes, "image/jpeg")},
        )
    assert response.status_code == 200
    data = response.json()
    assert data["model"] == "SimpleCNN"
