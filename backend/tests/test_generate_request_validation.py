import base64, io, asyncio
import pytest
from pydantic import ValidationError
from PIL import Image
from fastapi.testclient import TestClient
from unittest.mock import MagicMock
from backend.server import GenerateRequest
from backend import server as srv

def _b64():
    buf = io.BytesIO(); Image.new("RGB", (8, 8)).save(buf, "PNG")
    return base64.b64encode(buf.getvalue()).decode()

def test_accepts_up_to_three_reference_images():
    req = GenerateRequest(prompt="x", reference_images=[_b64(), _b64(), _b64()], image_strength=0.5)
    assert len(req.reference_images) == 3
    assert req.image_strength == 0.5

def test_rejects_more_than_three():
    with pytest.raises(ValidationError):
        GenerateRequest(prompt="x", reference_images=[_b64()] * 4)

def test_rejects_strength_out_of_range():
    with pytest.raises(ValidationError):
        GenerateRequest(prompt="x", image_strength=1.5)
    with pytest.raises(ValidationError):
        GenerateRequest(prompt="x", image_strength=-0.1)

def test_no_reference_is_valid():
    req = GenerateRequest(prompt="x")
    assert req.reference_images is None

def _client_with_backend(backend_id):
    app = srv.app
    pipe = MagicMock(); pipe.is_remote = False; pipe.backend = backend_id
    app.state.pipeline = pipe
    app.state.swap_lock = asyncio.Lock()
    return TestClient(app)

def test_gemlite_plus_reference_is_rejected():
    client = _client_with_backend("bonsai-ternary-gemlite")
    resp = client.post("/generate", json={"prompt": "x", "backend": "bonsai-ternary-gemlite", "reference_images": [_b64()]})
    assert resp.status_code == 422
    d = resp.json()["detail"].lower()
    assert "mlx" in d or "apple" in d
