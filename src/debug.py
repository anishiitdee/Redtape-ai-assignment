import sys
import numpy as np
from .streaming_ingest import StreamingIngest

SILENCE_EPS = 5e-4   # same epsilon you use in decision_engine


def debug_rms(audio_path):
    ingest = StreamingIngest(audio_path)

    print("\nTime(s)   RMS        Label")
    print("-" * 30)

    for frame, ts in ingest.stream():
        rms = float(np.sqrt(np.mean(frame ** 2)))

        label = "SILENCE" if rms < SILENCE_EPS else "AUDIO"

        print(f"{ts:7.2f}  {rms:8.6f}  {label}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python -m src.debug <audio.wav>")
        sys.exit(1)

    debug_rms(sys.argv[1])
