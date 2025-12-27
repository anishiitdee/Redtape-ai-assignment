"""
Voicemail Dropper package.

Implements a streaming, compliance-first voicemail detection
and playback scheduling system.
"""

from .audio_utils import load_audio_mono, frame_generator
from .vad_detector import VADDetector
from .beep_detector import BeepDetector
from .phrase_matcher import PhraseMatcher
from .decision_engine import DecisionEngine
from .streaming_ingest import StreamingIngest
from .playback_scheduler import PlaybackScheduler
