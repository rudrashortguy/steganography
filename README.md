# steganography

Hide messages inside PNG images using LSB (Least Significant Bit) steganography.

## API

`POST /api/embed` — upload a PNG + message. Returns a base64 data URL of the encoded image.
`POST /api/extract` — upload a PNG with hidden data. Returns the extracted message.

Optional `xor=true` applies XOR encryption before embedding (key: "steg0!").

## LSB Steganography

Each pixel stores 3 bytes (R, G, B). The least significant bit of each byte is replaced with one bit of the hidden message. The change is imperceptible to the human eye.

## Run

```bash
pip install fastapi uvicorn pillow httpx pytest pytest-asyncio
uvicorn backend.main:app --reload
```
