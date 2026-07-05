import io
import base64
from PIL import Image
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

XOR_KEY = b"steg0!"

def xor_bytes(data: bytes) -> bytes:
    return bytes(b ^ XOR_KEY[i % len(XOR_KEY)] for i, b in enumerate(data))

def encode_lsb(img: Image.Image, data: bytes) -> Image.Image:
    img = img.copy()
    pixels = list(img.getdata())
    if img.mode != "RGB":
        img = img.convert("RGB")
        pixels = list(img.getdata())
    data_len = len(data).to_bytes(4, "big")
    payload = data_len + data + b"\x00"
    bits = "".join(f"{b:08b}" for b in payload)
    flat = []
    for pixel in pixels:
        flat.extend(pixel[:3])
    if len(bits) > len(flat):
        raise ValueError("Message too large for image")
    for i, bit in enumerate(bits):
        flat[i] = (flat[i] & ~1) | int(bit)
    new_pixels = [(flat[i], flat[i+1], flat[i+2]) for i in range(0, len(flat) - 2, 3)]
    img.putdata(new_pixels)
    return img

def decode_lsb(img: Image.Image) -> bytes:
    pixels = list(img.getdata())
    flat = []
    for pixel in pixels:
        flat.extend(pixel[:3])
    bits = [str(p & 1) for p in flat]
    data_len = int("".join(bits[:32]), 2)
    if data_len <= 0 or data_len > (len(bits) // 8 - 4):
        raise ValueError("No hidden message found")
    byte_bits = ["".join(bits[i:i+8]) for i in range(32, 32 + data_len * 8)]
    return bytes(int(b, 2) for b in byte_bits)

@app.post("/api/embed")
async def embed(file: UploadFile = File(...), message: str = Form(...), xor: bool = Form(False)):
    img = Image.open(io.BytesIO(await file.read()))
    data = message.encode()
    if xor:
        data = xor_bytes(data)
    encoded = encode_lsb(img, data)
    buf = io.BytesIO()
    encoded.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    return {"image": f"data:image/png;base64,{b64}"}

@app.post("/api/extract")
async def extract(file: UploadFile = File(...), xor: bool = Form(False)):
    img = Image.open(io.BytesIO(await file.read()))
    data = decode_lsb(img)
    if xor:
        data = xor_bytes(data)
    return {"message": data.decode()}
