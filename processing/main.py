"""
Server for interfacing with the frontend via websockets
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
import numpy as np
import whois
from pathlib import Path
from audiodata import AudioData
import traceback
import asyncio

from stt import STT
from tts import TTS

THRESHOLD_NOISE = 1e-3
Fs = 44100
PREBUF_LEN = 1 # Seconds of pre-buffer audio

app = FastAPI()
stt = STT(Path("./zipformer"), 22050)
tts = TTS()

# Define websocket endpoint
@app.websocket("/audio")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    # Captured samples
    prebuf = [] # Pre-text-captured audio
    speech_buf = [] # Post-text-captured audio

    try:
        while True:
            data = await websocket.receive_bytes()

            samples = np.frombuffer(data, dtype=np.float32)
            ad = AudioData(samples, Fs) # Assume 44.1 kHz sample rate

            above_thresh = samples.mean() > THRESHOLD_NOISE

            text = stt.feed(ad)

            # Accumulate samples while talking
            # Only accumulate if samples above threshold
            if (stt.is_talking and above_thresh):
                speech_buf.append(samples)

            # Capture for prebuf
            elif (above_thresh):
                prebuf_len = int(np.sum([len(x) for x in prebuf]))

                # Remove extra samples
                while (prebuf_len >= PREBUF_LEN * Fs):
                    prebuf_len -= len(prebuf[0])
                    prebuf_len = prebuf_len[1:] # Shift out earliest element

                # Push our samples in
                prebuf.append(samples)
                broadcast_disp_ff("wake_a")

            if (text is not None):
                # broadcast_disp_ff("think_a")

                # Create singular accumulated ndarray from buffer
                acc_length = int(np.sum([len(x) for x in speech_buf])) + int(np.sum([len(x) for x in prebuf]))
                samples = np.zeros(acc_length, dtype=np.float32)

                # Ignore no-sample runs
                if (acc_length <= 0):
                    continue

                i = 0
                for buf in speech_buf:
                    samples[i:i+len(buf)] = buf
                    i += len(buf)
                for buf in prebuf:
                    samples[i:i+len(buf)] = buf
                    i += len(buf)
                ad = AudioData(samples, Fs)

                # Clear speech buffers
                speech_buf = [] 
                prebuf = []

                # Figure out who was speaking
                whoami = whois.whois(ad)
                # print(f"({-1}) Gathered {ad.y.size} samples: {text}")

                broadcast_disp_ff("sleep_a")

    except WebSocketDisconnect:
        pass

    except Exception as e:
        traceback.print_exc()
        print(f"Connection closed: {e}")

active_disp_sok: list[WebSocket] = []
disp_face_curr: str | None = None

@app.websocket("/disp")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_disp_sok.append(websocket)

    try:
        # Update face on connected socket
        if (disp_face_curr is not None):
            await send_disp(websocket, disp_face_curr)

        # Keep connection alive
        await websocket.receive_bytes()

    # Client disconnected
    except WebSocketDisconnect:
        active_disp_sok.remove(websocket)

def broadcast_disp_ff(face: str):
    asyncio.create_task(broadcast_disp(face))

async def broadcast_disp(face: str):
    """Broadcast to all clients a face to display
    """

    global disp_face_curr

    # Ignore duplicates
    if (face == disp_face_curr):
        return
    disp_face_curr = face

    for sok in active_disp_sok:
        await send_disp(sok, face)

async def send_disp(websocket: WebSocket, face: str):
    await websocket.send_text(f'{{"face": "{face}"}}')
