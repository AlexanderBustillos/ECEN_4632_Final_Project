"""
Server for interfacing with the frontend via websockets
"""

from fastapi import FastAPI, WebSocket
import numpy as np
import whois
from pathlib import Path
from audiodata import AudioData
from stt import STT

app = FastAPI()
stt = STT(Path("./zipformer"), 22050)

# Define websocket endpoint
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()

    try:
        while True:
            data = await websocket.receive_bytes()

            samples = np.frombuffer(data, dtype=np.float32)
            ad = AudioData(samples, 44100) # Assume 44.1 kHz sample rate

            # text = stt.feed(ad)

            # print(stt.is_talking)
            # if (text is not None):
            #     print(text)
            whois.whois(ad)
            
    except Exception as e:
        print(f"Connection closed: {e}")
