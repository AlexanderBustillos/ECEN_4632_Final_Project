"""
Server for interfacing with the frontend via websockets
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from starlette.websockets import WebSocketState, WebSocketDisconnected
import numpy as np
import whois
from pathlib import Path
from audiodata import AudioData
import traceback
import asyncio
from random import randrange

from stt import STT
from tts import TTS
from chat import Chat

THRESHOLD_NOISE = 1e-4
Fs = 44100
PREBUF_LEN = 1 # Seconds of pre-buffer audio

app = FastAPI()
stt = STT(Path("./zipformer"), 22050)
tts = TTS()

active_audio_sok: list[WebSocket] = []

# Define websocket endpoint
@app.websocket("/audio")
async def audio_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_audio_sok.append(websocket)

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
                broadcast_disp_ff("wake_a")
                chat.cancel()

            # Capture for prebuf
            elif (above_thresh):
                prebuf_len = int(np.sum([len(x) for x in prebuf]))

                # Remove extra samples
                while (prebuf_len >= PREBUF_LEN * Fs):
                    prebuf_len -= len(prebuf[0])
                    prebuf = prebuf[1:] # Shift out earliest element

                # Push our samples in
                prebuf.append(samples)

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

                broadcast_disp_ff("think_b")
                print(f"> {text}")

                # Figure out who was speaking
                whoami = whois.whois(ad)
                print(f" >>> \"{whoami.name}\" | {whoami.score} <<<")
                await chat.chat(whoami, text)

                broadcast_disp_ff("sleep_a")

    except WebSocketDisconnect:
        pass

    except Exception as e:
        traceback.print_exc()
        print(f"Connection closed: {e}")
    finally:
        active_audio_sok.remove(websocket)

active_disp_sok: list[WebSocket] = []
disp_face_curr: str | None = None

@app.websocket("/disp")
async def disp_endpoint(websocket: WebSocket):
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
        pass

    finally:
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
    if (websocket.client_state != WebSocketState.CONNECTED):
        active_disp_sok.remove(websocket)

    try:
        await websocket.send_text(f'{{"face": "{face}"}}')
    except Exception:
        active_disp_sok.remove(websocket)

def stream_cb(text: str, final: bool):
    print(f"<< {text}")

    faces: list[str]

    if (not final):
        faces = ["talk_a", "talk_b"]
    else:
        faces = ["sleep_a", "sleep_b"]

    broadcast_disp_ff(faces[randrange(len(faces))])

    ad = tts.feed(text, final=final)
    bytes = ad.y.tobytes()

    asyncio.create_task(broadcast_bytes(bytes))

chat = Chat(stream_cb)

async def broadcast_bytes(bytes: bytes):
    if (len(bytes) == 0):
        return

    for sok in active_audio_sok:
        if (sok.client_state != WebSocketState.CONNECTED):
            continue

        try:
            await sok.send_bytes(bytes)
        except Exception:
            pass

def register_speakers():
    # Search for all folders under `voices` dir
    for dir in Path("./voices").iterdir():

        # Skip non-directories
        if (not dir.is_dir()):
            continue

        whois.enroll_speaker(dir.name, dir)

register_speakers()
