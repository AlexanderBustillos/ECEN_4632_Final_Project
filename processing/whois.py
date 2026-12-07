import numpy as np
from dataclasses import dataclass
from audiodata import AudioData

import matplotlib.pyplot as plt

"""
Module used to determine who is
speaking based on vocal intonation
"""

@dataclass
class Whoami:
    id: int = -1
    score: float = 0

    def valid(self) -> bool:
        """Check if result is valid

        Returns:
            `true` iff positive identification found
        """
        

        return self.score != 0

def whois(audio: AudioData) -> Whoami:
    """ Determine who is speaking in a clip of audio

    Arguments:
        audio: The audio to extract the speaker's identity from

    Returns:
        An identity profile indicating the speaker
    """
    """
    The goal of this code is to seperate the audio into different sections of time
    then run an FFT on each section and average them out this should smooth at the signal and 
    give us an "ID" that we can match against a database of known speakers. The FFT will give us the 
    frequency domain of the audio signal, which can be used to identify voices
    Then we can match the voices and have a certain thershold before we determine
    it is good enough."""
    size = int (audio.fs * 0.1)  # 100ms window
    count = len(audio.y) // size
    chunks = np.array_split(audio.y, count)

    # Keep only the loud chunks
    loudness = np.abs(chunks).mean(axis=1)
    chunks = chunks[loudness > .5 * loudness.mean()]

    # Compute FFT of each chunk and average them
    spectrum = np.abs(np.fft.fft(chunks, axis=1)).mean(axis=0)
    freq = np.fft.fftfreq(size, 1/audio.fs)

    # smooth the spectrum using a moving average
    window_size = 5
    spectrum = np.convolve(spectrum, np.ones(window_size)/window_size, mode='same')

    # group into bands to cover the speaking range
    edges = np.linspace(100, 4000, 21)
    bands = np.digitize(freq, edges)

    # normalize so volume doesnt matter
    bands = np.logs(bands + 1e-10) # avoid log(0)
    bands -= bands.mean()
    
    print(f"bands: {bands}")

    return Whoami(id=1, score=bands.mean())  # Placeholder

    # Compute FFT of audio
    # fft = np.fft.fft(audio.y)
    # f = np.linspace(0, audio.fs, len(audio.y))

    # plt.plot(f, np.abs(fft), lw=0.1)
    # plt.specgram(audio.y, Fs=audio.fs)
    # plt.title("Audio FFT")
    # plt.xlabel("Frequency (Hz)")
    # plt.ylabel("Amplitude")
    # plt.savefig("./figure.png", dpi=400)

    # print(audio)
