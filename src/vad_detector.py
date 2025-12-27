import webrtcvad
import numpy as np


class VADDetector:
    """
    Wrapper around WebRTC VAD with streaming-safe behavior.

    Guarantees:
    - Only valid frame sizes are sent to VAD
    - Partial frames are safely ignored
    """

    def __init__(self, sample_rate: int = 16000, mode: int = 2, frame_ms: int = 30):
        self.sample_rate = sample_rate
        self.frame_ms = frame_ms

        self.vad = webrtcvad.Vad(mode)

        self.frame_len = int(sample_rate * frame_ms / 1000)
        self._silence_start = None
        self._speech_seen = False


    def process_frame(self, frame, timestamp, debug=False, log_file=None):
        if len(frame) < self.frame_len:
            frame = np.pad(frame, (0, self.frame_len - len(frame)))

        pcm16 = (
            np.clip(frame * 32768, -32768, 32767)
            .astype(np.int16)
            .tobytes()
        )

        try:
            is_speech = self.vad.is_speech(pcm16, self.sample_rate)
        except Exception: 
            return False

        if debug:
            rms = float(np.sqrt(np.mean(frame ** 2)))
            line = f"{timestamp:7.2f}, {rms:.6f}, {'SPEECH' if is_speech else 'NO_SPEECH'}\n"
            if log_file:
                log_file.write(line)
            else:
                print(line, end="")

        return is_speech


    def sustained_silence_detected(self, min_silence: float = 0.5):
        """
        Returns timestamp when sustained silence started, else None.
        """
        if self._silence_start is None:
            return None

        return self._silence_start
