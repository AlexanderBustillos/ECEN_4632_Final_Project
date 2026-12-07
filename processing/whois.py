import numpy as np
import scipy.signal as signal
from scipy.io import wavfile
from sklearn.metrics.pairwise import cosine_similarity
import matplotlib.pyplot as plt
import math
import sherpa_onnx
from dataclasses import dataclass
from audiodata import AudioData
from pathlib import Path

THRESHOLD_NOISE = 1e-3

# IIR filter corner frequencies
F_PASS = 2000
F_STOP = 4000

"""
Module used to determine who is
speaking based on vocal intonation
"""

# Initialize person-detection speech extractor
extractor = sherpa_onnx.SpeakerEmbeddingExtractor(
    sherpa_onnx.SpeakerEmbeddingExtractorConfig(
        model="./3dspeaker/3dspeaker_speech_campplus_sv_en_voxceleb_16k.onnx",
        num_threads=2,
        debug=False
    )
)
manager = sherpa_onnx.SpeakerEmbeddingManager(extractor.dim)
manager_embeddings: dict[str, np.ndarray] = {}

@dataclass
class Whoami:
    name: str = ""
    score: float = 0

    def valid(self) -> bool:
        """Check if result is valid

        Returns:
            `true` iff positive identification found
        """
        

        return self.score != 0

def FIR_filter(fpass, fstop, fs, num):
    """Create a FIR filter

    Arguments:
        fpass: The passband frequency
        fstop: The stopband frequency
        fs: The sampling frequency
        num: The order of the filter

    Returns:
        A FIR filter
    """
    nyquist = fs / 2

    bands = [0, fpass, fstop, nyquist]
    desired = [1, 0]
    order = signal.remez(num, bands, desired, fs=fs)
    return order

def apply_filter(audio, order):
    """Apply a FIR filter

    Arguments:
        audio: The audio to filter
        Order: The filter to apply

    Returns:
        The filtered audio
    """

    return AudioData(signal.lfilter(order, 1.0, audio.y), audio.fs)

def mse_psnr(original, filtered):
    """Compute the mean squared error and peak signal-to-noise ratio between two signals

    Arguments:
        original: The original signal
        filtered: The filtered signal

    Returns:
        A tuple containing the mean squared error and peak signal-to-noise ratio
    """
    min_len = min(len(original), len(filtered))
    original = original[:min_len]
    filtered = filtered[:min_len]
    mse = np.mean((original - filtered) ** 2)
    if mse == 0:
        psnr = float('inf')
    else:
        psnr = 20 * math.log10(np.max(np.abs(original)) / math.sqrt(mse))
    return mse, psnr

def get_embedding(audio: AudioData) -> np.ndarray | None:
    stream = extractor.create_stream()
    stream.accept_waveform(
        sample_rate = audio.fs,
        waveform = audio.y
    )
    stream.input_finished()

    # Not ready...
    if not extractor.is_ready(stream):
        return None

    return np.array(extractor.compute(stream))

def get_speaker(audio: AudioData, threshold = -1) -> Whoami:
    embedding = get_embedding(audio)

    if (embedding is None):
        return Whoami()

    best_name = None
    best_score = threshold

    for name in manager.all_speakers:

        # Ignore invalid names
        # How did you get here!?
        if (not (name in manager_embeddings)):
            continue

        reference = manager_embeddings[name]

        score = cosine_similarity(
            embedding.reshape(1, -1),
            reference.reshape(1, -1)
        )

        print(f"{name}: {score}")

        if (score > best_score):
            best_score = score
            best_name = name

    if (best_name is not None):
        return Whoami(best_name, best_score)
    else:
        return Whoami()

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
    originalAudio = audio.copy()

    order = FIR_filter(F_PASS, F_STOP, audio.fs, 11)
    audio = apply_filter(audio, order)

    filterAudio = audio.copy()

    # mse, psnr = mse_psnr(OriginalAudio.y, FilterAudio.y)

    return get_speaker(
        filterAudio,
        threshold = 0.2
    )

def enroll_speaker(name: str, dir: Path) -> bool:
    print(f"Processing embeddings for speaker \"{name}\"")
    embeddings = []

    # Read all given recordings
    for file in dir.iterdir():
        sample_rate, audio = wavfile.read(file)
        ad = AudioData(audio, sample_rate)

        # Run audio through filter
        order = FIR_filter(F_PASS, F_STOP, ad.fs, 11)
        ad = apply_filter(ad, order)

        embedding = get_embedding(ad)

        if (embedding is not None):
            embeddings.append(embedding)

    if (len(embeddings) == 0):
        print(" : No usable recordings")
        return False

    avg = np.mean(embeddings, axis=0)

    if (not manager.add(name, avg)):
        print(" : Unable to register...")
        return False

    # Cache embeddings
    manager_embeddings[name] = avg
    return True
