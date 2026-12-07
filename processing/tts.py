"""
Convert text to PCM speech, using authentic 8-bit sound

"""

from samtts import SamTTS
import numpy as np
from audiodata import AudioData

class TTS():

    last: str = ""
    sam: SamTTS
    chunks: list[np.uint8] = []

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
            self.last = full[i+1:] # 
            full = full[:i]

        self.sam.play(full, play_audio_data=self.capture_audio)

        # Return and reset chunk accumulator
        chunks = self.chunks
        self.chunks = []
        return np.concatenate(chunks)

    def capture_audio(
        self,
        audio_data: bytes | bytearray,
        num_channels: int = 1,
        bytes_per_sample: int = 1,
        sample_rate: int = 22050,
    ):
        # SAM outputs 8-bit unsigned PCM (values 0 to 255)
        arr = np.frombuffer(audio_data, dtype=np.uint8)
        self.chunks.append(arr)

    def reset(self):
        self.last = ""

        




