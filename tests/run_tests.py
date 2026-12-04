"""
Comprehensive Test Suite for Self-Healing MLOps Platform
Tests backend endpoints, ML inference, failure injection, and self-healing recovery.
"""

import io
import sys
import os
import unittest
import numpy as np
from PIL import Image

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from fastapi.testclient import TestClient
from backend.main import app


def make_test_image() -> bytes:
    img = Image.fromarray(np.random.randint(0, 255, (64, 64, 3), dtype=np.uint8))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    buf.seek(0)
    return buf.read()


class TestMLOpsPlatform(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        cls.test_image = make_test_image()

    def test_01_root_endpoint(self):
        """GET / should return 200 and running message."""
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertIn("message", r.json())
        print("  ✓ GET / returned 200 OK")

    def test_02_health_endpoint(self):
        """GET /health should return 200 and healthy JSON."""
        r = self.client.get("/health")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertEqual(data.get("status"), "healthy")
        self.assertIn("model_loaded", data)
        print(f"  ✓ GET /health returned 200 OK: {data}")

    def test_03_system_status(self):
        """GET /api/status should return overall platform status."""
        r = self.client.get("/api/status")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertEqual(data.get("ml_api"), "Running")
        self.assertIn("docker", data)
        self.assertIn("jenkins", data)
        self.assertIn("self_healing", data)
        print(f"  ✓ GET /api/status: ml_api={data['ml_api']}, docker={data['docker']}, jenkins={data['jenkins']}")

    def test_04_models_endpoint(self):
        """GET /api/models should list models and metadata."""
        r = self.client.get("/api/models")
        self.assertEqual(r.status_code, 200)
        models = r.json().get("models", [])
        self.assertIn("SimpleCNN", models)
        self.assertIn("CSRNet", models)
        self.assertIn("MobileNetCSRNet", models)
        self.assertIn("RandomForest", models)
        print(f"  ✓ GET /api/models listed: {models}")

    def test_05_predict_default(self):
        """POST /predict should default to SimpleCNN and return predicted_count."""
        r = self.client.post(
            "/predict",
            files={"file": ("test.jpg", self.test_image, "image/jpeg")},
        )
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertEqual(data.get("model"), "SimpleCNN")
        self.assertIn("predicted_count", data)
        count = data["predicted_count"]
        self.assertIsInstance(count, (int, float))
        print(f"  ✓ POST /predict returned count={count:.2f}")

    def test_06_analyze_image_endpoint(self):
        """POST /api/analyze/image should return density classification & visualizations."""
        r = self.client.post(
            "/api/analyze/image",
            data={"model_name": "SimpleCNN"},
            files={"file": ("test.jpg", self.test_image, "image/jpeg")}
        )
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn("people_count", data)
        self.assertIn("crowd_density", data)
        self.assertIn("confidence", data)
        self.assertIn("processing_time", data)
        self.assertIn("detection_image_base64", data)
        print(f"  ✓ POST /api/analyze/image: Count={data['people_count']}, Density={data['crowd_density']}, Conf={data['confidence']}")

    def test_07_devops_status(self):
        """GET /api/devops/status should return CI/CD, Terraform, Docker, and Ansible data."""
        r = self.client.get("/api/devops/status")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn("cicd_pipeline", data)
        self.assertIn("infrastructure", data)
        self.assertIn("docker_containers", data)
        self.assertIn("ansible_last_run", data)
        print("  ✓ GET /api/devops/status returned valid DevOps integration payload")

    def test_08_monitoring_status(self):
        """GET /api/monitoring/status should return Nagios services and system metrics."""
        r = self.client.get("/api/monitoring/status")
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn("services", data)
        self.assertIn("metrics", data)
        self.assertGreaterEqual(len(data["services"]), 3)
        print(f"  ✓ GET /api/monitoring/status: {len(data['services'])} Nagios services monitored")

    def test_09_self_healing_workflow_simulation(self):
        """
        Full End-to-End Self-Healing Test:
        1. Verify Healthy
        2. Inject Failure -> Verify Nagios Detects Failure and /health returns 503
        3. Trigger Recovery -> Verify Ansible/Docker recovery executes
        4. Verify Health Restored -> /health returns 200 OK
        """
        # Step 1: Verify Initial Health
        r_init = self.client.get("/health")
        self.assertEqual(r_init.status_code, 200)

        # Step 2: Inject Failure
        r_fail = self.client.post("/api/self-healing/simulate-failure")
        self.assertEqual(r_fail.status_code, 200)
        fail_data = r_fail.json()
        self.assertTrue(fail_data.get("success"))

        # Verify /health now reports failure
        r_health_down = self.client.get("/health")
        self.assertEqual(r_health_down.status_code, 503)
        print("  ✓ Failure Injected: /health successfully returned 503 Critical")

        # Step 3: Trigger Recovery
        r_rec = self.client.post("/api/self-healing/recover")
        self.assertEqual(r_rec.status_code, 200)
        rec_data = r_rec.json()
        self.assertTrue(rec_data.get("success"))
        print(f"  ✓ Automated Recovery Executed: {rec_data.get('message')}")

        # Step 4: Verify Health Restored
        r_health_restored = self.client.get("/health")
        self.assertEqual(r_health_restored.status_code, 200)
        self.assertEqual(r_health_restored.json().get("status"), "healthy")
        print("  ✓ Post-Recovery Verification: /health restored to 200 OK")

    def test_10_logs_endpoint(self):
        """GET /api/logs should return searchable unified audit logs."""
        r = self.client.get("/api/logs?service=all&limit=20")
        self.assertEqual(r.status_code, 200)
        logs = r.json().get("logs", [])
        self.assertIsInstance(logs, list)
        self.assertGreater(len(logs), 0)
        print(f"  ✓ GET /api/logs returned {len(logs)} log entries")


if __name__ == "__main__":
    suite = unittest.TestLoader().loadTestsFromTestCase(TestMLOpsPlatform)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
