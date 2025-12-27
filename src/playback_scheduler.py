# src/playback_scheduler.py
import threading
import wave
import pyaudio
import time
import os
from typing import Optional

class PlaybackScheduler:
    """
    Manages audio playback threads with Restart-on-Beep capability.
    """
    def __init__(self, file_path: str = "audios/voicemail_output.wav"):
        self.file_path = file_path
        self.current_thread: Optional[threading.Thread] = None
        self.stop_event = threading.Event()
        self.is_playing = False
        self._playback_time = None

    def schedule(self, timestamp: float, reason: str):
        """
        Called when DecisionEngine decides to play.
        Handles both initial Play and Restart.
        """
        self._playback_time = timestamp
        
        if self.is_playing:
            print(f"\n[PLAYBACK] Interrupting current message! Reason: {reason} (Restarting...)")
            self.stop()
        
        print(f"\n[PLAYBACK] Starting message. Reason: {reason}")
        self.stop_event.clear()
        self.is_playing = True
        
        self.current_thread = threading.Thread(target=self._stream_audio, daemon=True)
        self.current_thread.start()

    def _stream_audio(self):
        try:
            if not os.path.exists(self.file_path):
                print(f"[ERROR] Audio file not found: {self.file_path}")
                return

            wf = wave.open(self.file_path, 'rb')
            p = pyaudio.PyAudio()
            stream = p.open(format=p.get_format_from_width(wf.getsampwidth()),
                            channels=wf.getnchannels(),
                            rate=wf.getframerate(),
                            output=True)
            
            chunk = 1024
            data = wf.readframes(chunk)
            
            while data and not self.stop_event.is_set():
                stream.write(data)
                data = wf.readframes(chunk)
            
            stream.stop_stream()
            stream.close()
            p.terminate()
        except Exception as e:
            print(f"Playback Error: {e}")
        finally:
            if not self.stop_event.is_set():
                self.is_playing = False

    def stop(self):
        """Stops the current playback immediately."""
        self.stop_event.set()
        if self.current_thread and self.current_thread.is_alive():
            self.current_thread.join(timeout=1.0)
        self.is_playing = False
        
    def playback_time(self) -> Optional[float]:
        return self._playback_time