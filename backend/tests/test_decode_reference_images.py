import base64, io
from pathlib import Path
from PIL import Image
from backend.pipeline import decode_reference_images

def _png_b64() -> str:
    buf = io.BytesIO()
    Image.new("RGB", (8, 8), (10, 20, 30)).save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()

def test_decode_writes_temp_files_and_cleans_up():
    b64 = _png_b64()
    with decode_reference_images([b64, b64]) as paths:
        assert len(paths) == 2
        for p in paths:
            assert Path(p).exists()
            assert Image.open(p).size == (8, 8)
    for p in paths:
        assert not Path(p).exists()

def test_decode_none_returns_none():
    with decode_reference_images(None) as paths:
        assert paths is None
