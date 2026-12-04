"""Tests for the GET /health endpoint."""


def test_health_returns_200(client):
    """Health endpoint must return HTTP 200."""
    response = client.get("/health")
    assert response.status_code == 200


def test_health_json_schema(client):
    """Health response must contain 'status' and 'model_loaded' keys."""
    data = client.get("/health").json()
    assert "status" in data
    assert "model_loaded" in data
    assert data["status"] == "healthy"
    assert isinstance(data["model_loaded"], bool)


def test_root_returns_200(client):
    """Root endpoint should return 200."""
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()


def test_models_endpoint(client):
    """GET /models should list available model names."""
    response = client.get("/models")
    assert response.status_code == 200
    models = response.json().get("models", [])
    assert isinstance(models, list)
    assert len(models) > 0

