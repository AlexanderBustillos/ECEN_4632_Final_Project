export class PCMPlayer {
    private readonly ctx: AudioContext;
    private nextStartTime: number = 0;

    private readonly sources = new Set<AudioBufferSourceNode>();

    constructor(sampleRate: number) {
        this.ctx = new AudioContext({
            sampleRate: sampleRate,
        });
    }

    feed(buf: Uint8Array) {
        const audioBuffer = this.ctx.createBuffer(
            1,
            buf.length,
            this.ctx.sampleRate,
        );

        const channelData = audioBuffer.getChannelData(0);

        for (let i = 0; i < buf.length; i++) {
            channelData[i] = (buf[i] - 128) / 128;
        }

        const source = this.ctx.createBufferSource();
        source.buffer = audioBuffer;
        source.connect(this.ctx.destination);

        source.onended = () => {
            this.sources.delete(source);
            source.disconnect();
        };

        // Schedule slightly ahead of the current playback time.
        const startTime = Math.max(
            this.nextStartTime,
            this.ctx.currentTime + 0.02,
        );

        source.start(startTime);

        // Advance the playback timeline.
        this.nextStartTime = startTime + audioBuffer.duration;
        this.sources.add(source);
    }

    cancel() {
        for (const source of this.sources) {
            source.stop();
        }
        this.sources.clear();
        this.nextStartTime = this.ctx.currentTime;
    }
}
