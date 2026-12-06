// Extract raw audio data from input sample

class AudioProcessor extends AudioWorkletProcessor {
    constructor() {
        super();

        this.bufferSize = 2048;
        this.buffer = new Float32Array(this.bufferSize);
        this.offset = 0;
    }

    process(inputs, outputs) {
        const input = inputs[0];
        const output = outputs[0];

        if (!input || input.length === 0) {
            return true;
        }

        const samples = input[0];

        // Pass audio through (we'll mute it downstream)
        if (output && output[0]) {
            output[0].set(samples);
        }

        // Accumulate samples into larger packets
        for (let i = 0; i < samples.length; i++) {
            this.buffer[this.offset++] = samples[i];

            if (this.offset >= this.bufferSize) {
                const packet = this.buffer;

                // Transfer ownership of the buffer
                this.port.postMessage(packet, [packet.buffer]);

                // Allocate a new buffer
                this.buffer = new Float32Array(this.bufferSize);
                this.offset = 0;
            }
        }

        return true;
    }
}

registerProcessor("audio-processor", AudioProcessor);
