import * as face from "./face.js";
import audio_processor from "./audio_processor.js?url";

const host = "ws://10.143.151.250:8080/ws";

async function main() {
    let stream: MediaStream;
    let socket: WebSocket;

    // Initialize audio stream
    try {
        stream = await navigator.mediaDevices.getUserMedia({
            audio: {
                channelCount: 1,
                echoCancellation: true,
                noiseSuppression: true,
                autoGainControl: false,
            },
        });
    } catch (err) {
        face.show("dead_in"); // Failed to request required permissions
        return;
    }

    // Initialize websocket
    try {
        socket = new WebSocket(host);
        socket.binaryType = "arraybuffer";

        await new Promise((res, rej) => {
            socket.addEventListener("open", res, { once: true });
            socket.addEventListener("close", rej, { once: true });
        });
    } catch (err) {
        face.show("dead_sok"); // Failed to connect to python server
        return;
    }

    // Setup audio pipeline
    const audioContext = new AudioContext({
        sampleRate: 44100, // 44.1 kHz
    });
    await audioContext.audioWorklet.addModule(audio_processor);

    const microphone = audioContext.createMediaStreamSource(stream);

    const processor = new AudioWorkletNode(audioContext, "audio-processor", {
        numberOfInputs: 1,
        numberOfOutputs: 1,
        outputChannelCount: [1],
    });

    // Receive audio packets from worker
    processor.port.onmessage = (event) => {
        if (socket.readyState == WebSocket.OPEN) {
            socket.send(event.data.buffer);
        }
    };

    // Prevent microphone audio from playing through speakers
    const muteNode = audioContext.createGain();
    muteNode.gain.value = 0;

    // Connect audio graph
    microphone.connect(processor);
    processor.connect(muteNode);
    muteNode.connect(audioContext.destination);
}

main();
