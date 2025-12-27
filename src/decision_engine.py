# src/decision_engine.py

class DecisionEngine:
    def __init__(self):
        self.play_time = None
        self.reason = None
        self.has_speech_started = False
        self.silence_start_time = None
        self.REQUIRED_SILENCE_DURATION = 0.65
        self.MAX_WAIT_TIME = 30.0 

    def process(self, timestamp: float, is_speech: bool, beep_event: dict):
        """
        Returns: 
          - "DROP": First time trigger (start playing)
          - "RESTART": Late beep detected (restart playing)
          - None: No action
        """
        if beep_event and beep_event["type"] == "beep_end":
            if self.play_time is not None and self.reason == "post_speech_silence":
                self.play_time = timestamp
                self.reason = "beep_end (restart)"
                return "RESTART"
            
            # CASE: First time trigger
            if self.play_time is None:
                self._trigger_drop(timestamp, "beep_end")
                return "DROP"

        if self.play_time is not None:
            return None

        if timestamp > self.MAX_WAIT_TIME:
            self._trigger_drop(timestamp, "max_timeout")
            return "DROP"

        if is_speech:
            if not self.has_speech_started:
                self.has_speech_started = True
            self.silence_start_time = None
        else:
            if self.has_speech_started:
                if self.silence_start_time is None:
                    self.silence_start_time = timestamp
                
                duration = timestamp - self.silence_start_time
                if duration >= self.REQUIRED_SILENCE_DURATION:
                    self._trigger_drop(timestamp, "post_speech_silence")
                    return "DROP"
        
        return None

    def _trigger_drop(self, timestamp, reason):
        self.play_time = timestamp
        self.reason = reason

    def playback_time(self):
        return self.play_time

    def playback_reason(self):
        return self.reason