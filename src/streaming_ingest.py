from typing import Iterator, Tuple
import numpy as np
from .audio_utils import load_audio_mono, frame_generator


class StreamingIngest:
    """
    Handles streaming audio ingestion from a file.
    """

    def __init__(self, audio_path: str, frame_ms: int = 30):
        self.audio_path = audio_path
        self.frame_ms = frame_ms

        self.audio, self.sr = load_audio_mono(audio_path)

    def stream(self) -> Iterator[Tuple[np.ndarray, float]]:
        """
        Yields (frame, timestamp) tuples to simulate a live call.
        """
        yield from frame_generator(self.audio, self.sr, self.frame_ms)
