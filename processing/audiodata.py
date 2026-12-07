import numpy as np
from dataclasses import dataclass

"""
Provide a basic container to carry all required data for audio-processing
Used to simplify future data pipeliens
"""

@dataclass
class AudioData:

    # The raw audio data
    y: np.ndarray[tuple[int], np.dtype[np.float32]]

    # The sampling frequency of the above audio data
    fs: int

    def copy(self):
        return AudioData(self.y.copy(), self.fs)
