export class PCMPlayer {
    private readonly ctx: AudioContext;
    private nextStartTime: number = 0;

    constructor(sampleRate: number) {
        this.ctx = new AudioContext({
            sampleRate: sampleRate,
        });
    }

    /**
     * Assume 1 channel, 8-bit PCM audio
     * @param buf
     */
    feed(buf: Uint8Array) {
        // Create audio buffer
        const audioBuffer = this.ctx.createBuffer(
            1,
            buf.length,
            this.ctx.sampleRate,
        );
        const channelData = audioBuffer.getChannelData(0);

        // Convert 8-bit ints to float32 in range [-1, 1]
        // and push into audioBuffer (ch0)
        for (let i = 0; i < buf.length; i++) {
            channelData[i] = (buf[i] - 128) / 128;
        }

        // Create source from audio buffer
        const source = this.ctx.createBufferSource();
        source.buffer = audioBuffer;
        source.connect(this.ctx.destination);

        // Schedule source if another already running
        if (this.nextStartTime > this.ctx.currentTime) {
            source.start(this.nextStartTime);
        } else {
            source.start(); // Nothing else scheduled; Run immediately
            this.nextStartTime = this.ctx.currentTime;
        }

        // Increment next start time
        this.nextStartTime += buf.length / this.ctx.sampleRate;
    }
}
