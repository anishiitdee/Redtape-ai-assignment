import numpy as np
from typing import Optional, Dict


class BeepDetector:
    """
    Streaming voicemail beep detector using short-time FFT narrowband checks.

    Strategy:
      - Compute rFFT for each frame (Hann windowed).
      - Find peak bin and compute peak_energy_ratio = peak_mag / (sum(mag)+eps).
      - Consider frame a "tone frame" only if:
          * peak_energy_ratio >= peak_energy_ratio_thresh
          * dominant frequency is within [min_freq_hz, max_freq_hz]
      - Require `min_beep_frames` consecutive tone frames with small frequency drift
        (<= freq_stability_hz) to declare a beep start.
      - When tone frames stop, if we had >= min_beep_frames recorded, emit a
        "beep_end" event with start_time and end_time.
    """

    def __init__(
        self,
        sample_rate: int = 16000,
        frame_ms: int = 30,
        min_beep_ms: int = 200,
        peak_energy_ratio_thresh: float = 0.15,
        freq_stability_hz: float = 80.0,
        min_freq_hz: float = 300.0,
        max_freq_hz: float = 3000.0,
        debug: bool = False,
    ):
        self.sr = sample_rate
        self.frame_ms = frame_ms
        self.frame_size = int(sample_rate * frame_ms / 1000)

        self.min_beep_frames = max(1, int(np.ceil(min_beep_ms / frame_ms)))

        # spectral thresholds
        self.peak_energy_ratio_thresh = peak_energy_ratio_thresh
        self.freq_stability_hz = freq_stability_hz
        self.min_freq_hz = min_freq_hz
        self.max_freq_hz = max_freq_hz

        self._beep_active = False
        self._beep_start_ts: Optional[float] = None
        self._last_freq: Optional[float] = None
        self._beep_frame_count = 0

        self.debug = debug
        self._eps = 1e-12

    def _dominant_freq_and_ratio(self, frame: np.ndarray):
        """
        Compute dominant frequency (Hz) and peak_energy_ratio = peak_mag / sum(mags).
        Returns (freq, ratio) or (None, 0) if frame energy is too low.
        """
        if len(frame) == 0:
            return None, 0.0

        if len(frame) < self.frame_size:
            frame = np.pad(frame, (0, self.frame_size - len(frame)))

        # applying window to reduce leakage
        windowed = frame * np.hanning(len(frame))

        spectrum = np.fft.rfft(windowed)
        mags = np.abs(spectrum)

        total_energy = np.sum(mags) + self._eps
        if total_energy <= self._eps:
            return None, 0.0

        peak_idx = int(np.argmax(mags))
        peak_mag = mags[peak_idx]
        peak_ratio = float(peak_mag / total_energy)

        freqs = np.fft.rfftfreq(len(windowed), d=1.0 / self.sr)
        dom_freq = float(freqs[peak_idx])

        return dom_freq, peak_ratio

    def process_frame(self, frame: np.ndarray, timestamp: float) -> Optional[Dict]:
        """
        Process a single frame (mono numpy float32 samples) arriving at `timestamp`
        (seconds, typically the frame start time).

        Returns:
          - None
          - {'type':'beep_start', 'time':start_ts, 'freq':..., 'frames':n}
          - {'type':'beep_end', 'start_time':..., 'end_time':..., 'freq':..., 'frames':n}
        """
        if len(frame) < self.frame_size:
            frame = np.pad(frame, (0, self.frame_size - len(frame)))

        dom_freq, ratio = self._dominant_freq_and_ratio(frame)

        tone_frame = False
        if dom_freq is not None:
            if (self.min_freq_hz <= dom_freq <= self.max_freq_hz and
                    ratio >= self.peak_energy_ratio_thresh):
                tone_frame = True

        if self.debug:
            print(f"BeepDetector | t={timestamp:6.2f} | freq={dom_freq if dom_freq is not None else 0:7.1f} "
                  f"| ratio={ratio:0.3f} | tone_frame={tone_frame}")

        if tone_frame:
            if not self._beep_active:
                self._beep_active = True
                self._beep_start_ts = timestamp
                self._last_freq = dom_freq
                self._beep_frame_count = 1
            else:
                if self._last_freq is None or abs(dom_freq - self._last_freq) <= self.freq_stability_hz:
                    self._beep_frame_count += 1
                    self._last_freq = (self._last_freq * (self._beep_frame_count - 1) + dom_freq) / self._beep_frame_count
                else:
                    if self.debug:
                        print("BeepDetector | freq jump -> resetting potential beep")
                    self._beep_active = True
                    self._beep_start_ts = timestamp
                    self._last_freq = dom_freq
                    self._beep_frame_count = 1

            # If we have just reached required frames, emit beep_start
            if self._beep_frame_count == self.min_beep_frames:
                event = {
                    "type": "beep_start",
                    "time": self._beep_start_ts,
                    "freq": float(self._last_freq),
                    "frames": int(self._beep_frame_count),
                }
                return event

            return None
        else:
            if self._beep_active:
                # potential beep ended — only emit if lasted long enough
                if self._beep_frame_count >= self.min_beep_frames:
                    event = {
                        "type": "beep_end",
                        "start_time": float(self._beep_start_ts) if self._beep_start_ts is not None else None,
                        "end_time": float(timestamp),
                        "freq": float(self._last_freq) if self._last_freq is not None else None,
                        "frames": int(self._beep_frame_count),
                    }
                    self._reset()
                    return event
                else:
                    if self.debug:
                        print("BeepDetector | short tone ignored")
                    self._reset()
            return None

    def _reset(self):
        self._beep_active = False
        self._beep_start_ts = None
        self._last_freq = None
        self._beep_frame_count = 0
