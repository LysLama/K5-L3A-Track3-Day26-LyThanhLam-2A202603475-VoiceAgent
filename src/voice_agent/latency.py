from __future__ import annotations

import json
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from pipecat.frames.frames import BotStartedSpeakingFrame, UserStoppedSpeakingFrame
from pipecat.observers.base_observer import BaseObserver, FramePushed

from .transcript import TranscriptLogger


@dataclass
class LatencyStats:
    count: int
    min_ms: float
    mean_ms: float
    p50_ms: float
    p95_ms: float
    max_ms: float


def _percentile(sorted_vals: list[float], pct: float) -> float:
    if not sorted_vals:
        return float("nan")
    n = len(sorted_vals)
    rank = pct / 100 * (n - 1)
    i = int(rank)
    if i == n - 1:
        return sorted_vals[-1]
    frac = rank - i
    return sorted_vals[i] + frac * (sorted_vals[i + 1] - sorted_vals[i])


def read_transcript(path: Path):
    with path.open(encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)


def extract_latencies(paths: list[Path]) -> list[float]:
    vals = []
    for path in paths:
        for entry in read_transcript(path):
            v = entry.get("latency_ms")
            if isinstance(v, (int, float)):
                vals.append(float(v))
    return vals


def summarize_latencies(paths: list[Path]) -> LatencyStats | None:
    vals = extract_latencies(paths)
    if not vals:
        return None
    vals.sort()
    n = len(vals)
    return LatencyStats(
        count=n,
        min_ms=round(min(vals), 1),
        mean_ms=round(sum(vals) / n, 1),
        p50_ms=round(_percentile(vals, 50), 1),
        p95_ms=round(_percentile(vals, 95), 1),
        max_ms=round(max(vals), 1),
    )


def format_latency_report(stats: LatencyStats, file_count: int) -> str:
    return (
        f"Turn latency: {stats.mean_ms:.1f} ms mean "
        f"({stats.p50_ms:.1f} p50 / {stats.p95_ms:.1f} p95, "
        f"{stats.min_ms:.1f} min / {stats.max_ms:.1f} max), "
        f"{stats.count} samples in {file_count} files"
    )


class TurnLatencyObserver(BaseObserver):
    def __init__(
        self,
        transcript: TranscriptLogger | None = None,
        clock: Callable[[], float] = time.perf_counter,
    ):
        super().__init__()
        self.transcript = transcript
        self.clock = clock
        self._user_stopped_ts = None
        self.samples_ms = []

    async def on_push_frame(self, data: FramePushed):
        if (
            isinstance(data.frame, UserStoppedSpeakingFrame) and data.first_push
        ):
            self._user_stopped_ts = self.clock()
        elif (
            isinstance(data.frame, BotStartedSpeakingFrame)
            and data.first_push
            and self._user_stopped_ts is not None
        ):
            latency_ms = round((self.clock() - self._user_stopped_ts) * 1000.0, 1)
            self.samples_ms.append(latency_ms)
            if self.transcript:
                self.transcript.write(
                    role="metric",
                    text=f"turn_latency_ms={latency_ms:.1f}",
                    latency_ms=latency_ms,
                )
            self._user_stopped_ts = None

# → skipped: histogram/plot, concurrency, error logging, transcript type-tighten, add when needed.
