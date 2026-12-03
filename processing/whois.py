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

    # Compute FFT of audio
    # fft = np.fft.fft(audio.y)
    # f = np.linspace(0, audio.fs, len(audio.y))

    # plt.plot(f, np.abs(fft), lw=0.1)
    plt.specgram(audio.y, Fs=audio.fs)
    plt.title("Audio FFT")
    plt.xlabel("Frequency (Hz)")
    plt.ylabel("Amplitude")
    plt.savefig("./figure.png", dpi=400)

    # print(audio)
    return Whoami()