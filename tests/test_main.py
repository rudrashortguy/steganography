import pytest
from httpx import AsyncClient, ASGITransport
from backend.main import app

@pytest.mark.asyncio
async def test_embed_extract():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        png = b""
        import io
        from PIL import Image
        buf = io.BytesIO()
        Image.new("RGB", (100, 100), color="red").save(buf, format="PNG")
        png = buf.getvalue()
        r = await ac.post("/api/embed", files={"file": ("test.png", png, "image/png")}, data={"message": "secret"})
    assert r.status_code == 200
    data_url = r.json()["image"]
    import base64, io
    b64 = data_url.split(",")[1]
    encoded = base64.b64decode(b64)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        r2 = await ac.post("/api/extract", files={"file": ("test.png", encoded, "image/png")})
    assert r2.status_code == 200
    assert r2.json()["message"] == "secret"
