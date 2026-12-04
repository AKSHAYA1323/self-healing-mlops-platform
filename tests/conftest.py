"""Shared fixtures for the MLOps test suite.

Models are mocked so tests run quickly without GPU or large file reads.
"""

import sys
import os
from unittest.mock import MagicMock, patch
import numpy as np
import pytest

# Ensure project root is on sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


def _make_mock_manager():
    """Return a lightweight mock ModelManager."""
    mock_manager = MagicMock()
    mock_manager.model_paths = {
        "SimpleCNN": "/mock/simplecnn.pth",
        "CSRNet": "/mock/csrnet.pth",
        "MobileNetCSRNet": "/mock/mobilenet.pth",
        "RandomForest": "/mock/rf.pkl",
    }
    mock_manager.models = {}

    fake_density = np.ones((8, 8), dtype=np.float32) * 0.656
    mock_manager.predict.return_value = (fake_density, 42.0)
    return mock_manager


_mock_mgr = _make_mock_manager()

with patch("backend.model_loader.manager", _mock_mgr):
    with patch("backend.main.manager", _mock_mgr):
        from fastapi.testclient import TestClient
        from backend.main import app


@pytest.fixture(scope="module")
def client():
    """Return a FastAPI TestClient wired to the application."""
    with patch("backend.main.manager", _mock_mgr):
        with patch("backend.routes.ml_routes.manager", _mock_mgr):
            c = TestClient(app)
            yield c
