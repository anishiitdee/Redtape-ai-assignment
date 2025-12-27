import re
from typing import Tuple


class PhraseMatcher:
    """
    Detects common voicemail end-of-greeting phrases from transcript text.
    """

    def __init__(self):
        # Lowercase phrases only
        self.phrases = [
            "after the beep",
            "after the tone",
            "leave a message",
            "leave your message",
            "leave your name",
            "leave your number",
            "leave your name and number",
            "please leave",
            "record your message",
            "can't take your call right now",
            "not available to take your call",
            "please leave a brief message"
        ]

        # Compile regex patterns for robustness
        self.patterns = [
            re.compile(r"\bleave (me|us)? (a )?message\b"),
            re.compile(r"\bafter the (beep|tone)\b"),
            re.compile(r"\bleave your (name|number)\b"),
            re.compile(r"\brecord your message\b"),
        ]

    def matches(self, transcript: str) -> Tuple[bool, float]:
        """
        Args:
            transcript: partial or full transcript string

        Returns:
            matched (bool)
            confidence (float between 0 and 1)
        """
        if not transcript:
            return False, 0.0

        text = transcript.lower()

        # Exact phrase match (high confidence)
        for phrase in self.phrases:
            if phrase in text:
                return True, 0.9

        # Regex-based match (medium confidence)
        for pattern in self.patterns:
            if pattern.search(text):
                return True, 0.7

        return False, 0.0
