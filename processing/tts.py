"""
Convert text to PCM speech, using authentic 8-bit sound

"""

from samtts import SamTTS
import numpy as np
from audiodata import AudioData
import tempfile
from scipy.io import wavfile

class TTS():

    last: str = ""
    sam: SamTTS

    def __init__(self):
        self.sam = SamTTS()

    def feed(self, text: str, *, final: bool = False) -> AudioData:
        """Feed TTS with more text, pushes to accumulator
        Only generates speech on completed words (end with " ", or `final=True`),
        to avoid partial-word tokens generating bad input

        Arguments:
            text: The added text to feed

        Returns:
            The audio data representing the new text
        """

        full = self.last + text # Get full accumulated text
        self.last = ""

        # Chop off last (possibly incomplete) word
        if (not final):
            i = full.rfind(" ") # Get index of final space char

            if (i >= 0):
                self.last = full[i+1:] # 
                full = full[:i]
            else:
                self.last = full
                full = ""

        with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
            path = tmp.name

            # Save WAV file to temporary location
            self.sam.save(full, path)

            sample_rate, audio = wavfile.read(path)
            return AudioData(audio, sample_rate)

    def reset(self):
        self.last = ""
