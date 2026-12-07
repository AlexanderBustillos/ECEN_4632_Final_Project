import * as face from "./face.js";
import audio_processor from "./audio_processor.js?url";
import { PCMPlayer } from "./pcmPlayer.js";

const HOST = "ws://100.70.200.120:8080";
const AUDIO_PATH = "audio";
const DISPLAY_PATH = "disp";

const player = new PCMPlayer(22050);

async function main() {
    let stream: MediaStream | null = null;
    let audioSok: WebSocket;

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
        // return;
    }

    // Initialize audio websocket
    try {
        audioSok = new WebSocket(`${HOST}/${AUDIO_PATH}`);
        audioSok.binaryType = "arraybuffer";

        audioSok.addEventListener("message", playPCM);

        await new Promise((res, rej) => {
            audioSok.addEventListener("open", res, { once: true });
            audioSok.addEventListener("close", rej, { once: true });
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

    if (stream) {
        const microphone = audioContext.createMediaStreamSource(stream);

        const processor = new AudioWorkletNode(
            audioContext,
            "audio-processor",
            {
                numberOfInputs: 1,
                numberOfOutputs: 1,
                outputChannelCount: [1],
            },
        );

        // Receive audio packets from worker
        processor.port.onmessage = (event) => {
            if (audioSok.readyState == WebSocket.OPEN) {
                audioSok.send(event.data.buffer);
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

    face.show("sleep_a");

    initDisplay();
}

async function initDisplay() {
    let displaySok: WebSocket;

    // Initialize display websocket
    try {
        displaySok = new WebSocket(`${HOST}/${DISPLAY_PATH}`);

        await new Promise((res, rej) => {
            displaySok.addEventListener("open", res, { once: true });
            displaySok.addEventListener("close", rej, { once: true });
        });

        displaySok.addEventListener("message", updateDisplay);
    } catch (err) {
        face.show("dead_sok"); // Failed to connect to python server
        return;
    }
}

// Play raw received PCM audio from server
async function playPCM(msg: MessageEvent) {
    player.feed(new Uint8Array(msg.data as ArrayBuffer));
}

function updateDisplay(msg: MessageEvent) {
    let parsed;

    try {
        parsed = JSON.parse(msg.data);
    } catch (err) {
        console.warn(`Unable to interpret message: "${msg.data}"`);
        return;
    }

    // Filter out invalid data
    if (!parsed || typeof parsed !== "object" || typeof parsed.face != "string")
        return;

    face.show(parsed.face);

    if (parsed.face.startsWith("wake_")) {
        player.cancel();
    }
}

main();
