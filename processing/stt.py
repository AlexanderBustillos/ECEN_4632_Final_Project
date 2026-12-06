"""
Convert speech to text using public model
"""

import numpy as np
import sherpa_onnx
from pathlib import Path
from audiodata import AudioData

class STT:

    recognizer: sherpa_onnx.OnlineRecognizer
    stream: sherpa_onnx.OnlineStream

    is_talking: bool = False

    def __init__(self, model_dir: Path, fs: int) -> None:

        # Initialize recognizer
        self.recognizer = sherpa_onnx.OnlineRecognizer.from_transducer(
            encoder=str(Path.joinpath(model_dir, "encoder-epoch-99-avg-1-chunk-16-left-128.int8.onnx")),
            decoder=str(Path.joinpath(model_dir, "decoder-epoch-99-avg-1-chunk-16-left-128.onnx")),
            joiner=str(Path.joinpath(model_dir, "joiner-epoch-99-avg-1-chunk-16-left-128.int8.onnx")),
            tokens=str(Path.joinpath(model_dir, "tokens.txt")),
            num_threads=2,
            sample_rate=fs,
            feature_dim=80,

            enable_endpoint_detection=True,
            debug=False
        )
        self.stream = self.recognizer.create_stream()

    def feed(self, audio: AudioData) -> str | None:
        """Send new set of live samples in for speech detection

        Arguments:
            audio: The latest batch of live samples to process

        Returns:
            The stated phrase, or `None` if no text found
        """

        self.stream.accept_waveform(audio.fs, audio.y)

        while (self.recognizer.is_ready(self.stream)):
            self.recognizer.decode_stream(self.stream)

        result = self.recognizer.get_result(self.stream)
        if (result):
            self.is_talking = True

        # Return iff user stopped speaking
        if (self.recognizer.is_endpoint(self.stream)):
            if (result):
                self.reset()
                return result

        return None

    def reset(self) -> None:
        self.recognizer.reset(self.stream)
        self.is_talking = False
