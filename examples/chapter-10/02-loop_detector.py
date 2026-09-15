# loop_detector.py: detect agent loops by hashing recent calls
import hashlib
import json
from collections import deque

class LoopDetected(Exception):
    pass

class LoopDetector:
    def __init__(self, window: int = 8, repetition_threshold: int = 3):
        self._window = window
        self._threshold = repetition_threshold
        self._recent: deque[str] = deque(maxlen=window)

    def observe(self, *, tool_name: str, args: dict) -> None:
        # Normalise the args before hashing so equivalent calls collide.
        canonical = json.dumps({"tool": tool_name, "args": args}, sort_keys=True)
        digest = hashlib.sha256(canonical.encode()).hexdigest()
        self._recent.append(digest)
        if self._recent.count(digest) >= self._threshold:
            raise LoopDetected(
                f"tool {tool_name} called identically {self._threshold}+ times in window"
            )
