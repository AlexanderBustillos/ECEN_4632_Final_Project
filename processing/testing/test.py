import librosa
from pathlib import Path
from collections import defaultdict
import numpy as np

# Hack to allow us to load modules from parent directory
import sys
sys.path.insert(0, '..')

# Load Module-Under-Test
from whois import whois
from audiodata import AudioData

def main() -> None:

    # Map from voice-identifying character to list of
    # mp3 voice files
    voices: defaultdict[str, list[Path]] = defaultdict(list)

    # Read all available audio files
    files = Path("./voices/").iterdir()
    for file in files:

        # First char of filename identifies voice
        ch = file.name[0]
        voices[ch].append(file)

    # Loop thruogh all voice categories
    for [ch, voice] in voices.items():

        print(f"Testing voice {ch}:")

        # Loop through all voice samples
        for file in voice:
            filename = file.name[1:-len(file.suffix)]
            
            audio, fs = librosa.load(file, sr=None, dtype=np.float32)
            length_s = len(audio) / fs
            print(f" - file {filename}: {round(length_s, 1)}s : ", end="") # Print file data

            whoami = whois(AudioData(audio, fs))

            # Print out detected speaker
            if (not whoami.valid()):
                print("\033[96mUnrecognized...\033[0m", end="")
            else:
                print(f"Speaker {whoami.id} ({whoami.score})", end="")

            print("")

if __name__ == "__main__":
    main()
