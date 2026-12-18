"""Base class for lesson animations.

A lesson's scene is written as a series of "beats", one per narration segment:

    with self.beat("hook") as b:
        self.play(Write(title), run_time=b.t(0.2))   # 20% of this segment's length

When the block ends, the scene waits until the narration for that segment is over, so
picture and voice stay in step no matter which voice (or how fast a voice) was used.
"""
import json
import os
from contextlib import contextmanager

from manim import Scene, config

# 3Blue1Brown look: near-black background, a few saturated accents, Computer Modern type
config.background_color = "#0d0d12"

WORDS_PER_SECOND = 2.6  # used only to guess lengths when no audio has been made yet


class Beat:
    def __init__(self, start: float, end: float):
        self.start, self.end = start, end
        self.dur = end - start

    def t(self, fraction: float) -> float:
        """A run time equal to this fraction of the beat (never shorter than a blink)."""
        return max(0.15, fraction * self.dur)


class PolyaScene(Scene):
    def setup(self):
        self._timings = {}
        path = os.environ.get("POLYA_TIMINGS")
        if path and os.path.exists(path):
            self._timings = {t["id"]: t for t in json.load(open(path))}
        self.overruns = []

    @contextmanager
    def beat(self, beat_id: str, words: int = 30):
        now = self.renderer.time
        timing = self._timings.get(beat_id)
        end = timing["end"] if timing else now + words / WORDS_PER_SECOND
        yield Beat(now, end)
        left = end - self.renderer.time
        if left > 1 / config.frame_rate:
            self.wait(left)
        elif left < -0.1:
            # animations ran longer than the narration: shrink the fractions in that beat
            self.overruns.append((beat_id, -left))
            print(f"[polya] beat '{beat_id}' overran its narration by {-left:.2f}s")
