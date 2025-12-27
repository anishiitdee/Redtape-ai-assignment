import numpy as np
import soundfile as sf
from typing import Iterator, Tuple


def load_audio_mono(
    path: str,
    target_sr: int = 16000
) -> Tuple[np.ndarray, int]:
    """
    Load audio file, convert to mono, and FORCE resample to target_sr.
    """
    audio, sr = sf.read(path)

    # Convert to mono if stereo
    if audio.ndim == 2:
        audio = np.mean(audio, axis=1)

    audio = audio.astype(np.float32)

    # Resample if necessary; WebRTC VAD will crash if we feed it 44100Hz or 22050Hz, so this is mandatory.
    if sr != target_sr:
        audio = _resample_linear(audio, sr, target_sr)
        sr = target_sr

    return audio, sr


def _resample_linear(audio: np.ndarray, orig_sr: int, target_sr: int) -> np.ndarray:
    """
    Simple linear interpolation resampler
    """
    duration_s = len(audio) / orig_sr
    new_num_samples = int(duration_s * target_sr)
    
    old_indices = np.linspace(0, len(audio) - 1, new_num_samples)
    
    new_audio = np.interp(old_indices, np.arange(len(audio)), audio)
    
    return new_audio.astype(np.float32)


def frame_generator(
    audio: np.ndarray,
    sr: int,
    frame_ms: int = 30
) -> Iterator[Tuple[np.ndarray, float]]:
    """
    Yield audio frames with timestamps.
    """
    frame_size = int(sr * frame_ms / 1000)
    total_samples = len(audio)

    idx = 0
    while idx < total_samples:
        frame = audio[idx : idx + frame_size]
        if len(frame) < frame_size:
             frame = np.pad(frame, (0, frame_size - len(frame)))
             
        timestamp = idx / sr
        yield frame, timestamp
        idx += frame_size