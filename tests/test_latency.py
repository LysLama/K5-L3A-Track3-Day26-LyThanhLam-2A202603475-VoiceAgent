"""Unit tests cho đo độ trễ tự động (TurnLatencyObserver, CLI latency) và provider mở rộng."""

from __future__ import annotations

import json
from types import SimpleNamespace

from pipecat.frames.frames import BotStartedSpeakingFrame, UserStoppedSpeakingFrame
from pipecat.observers.base_observer import FramePushed
from pipecat.processors.frame_processor import FrameDirection

from voice_agent.cli import main as cli_main
from voice_agent.config import load_config
from voice_agent.latency import (
    TurnLatencyObserver,
    format_latency_report,
    summarize_latencies,
)
from voice_agent.services import build_stt, build_tts
from voice_agent.transcript import TranscriptLogger, read_transcript


def _push(frame, *, first_push: bool = True) -> FramePushed:
    return FramePushed(
        source=SimpleNamespace(name="src"),
        destination=SimpleNamespace(name="dst"),
        frame=frame,
        direction=FrameDirection.DOWNSTREAM,
        timestamp=0,
        first_push=first_push,
    )


async def test_turn_latency_observer_records_turn(tmp_path):
    ticks = iter([10.0, 11.25])
    transcript = TranscriptLogger("lat-test", log_dir=tmp_path)
    obs = TurnLatencyObserver(transcript=transcript, clock=lambda: next(ticks))

    await obs.on_push_frame(_push(UserStoppedSpeakingFrame()))
    await obs.on_push_frame(_push(BotStartedSpeakingFrame()))

    assert obs.samples_ms == [1250.0]
    records = read_transcript(transcript.path)
    assert len(records) == 1
    assert records[0]["role"] == "metric"
    assert records[0]["latency_ms"] == 1250.0


async def test_turn_latency_observer_ignores_unmatched_and_duplicate():
    ticks = iter([5.0, 5.6])
    obs = TurnLatencyObserver(transcript=None, clock=lambda: next(ticks))

    await obs.on_push_frame(_push(BotStartedSpeakingFrame()))
    assert obs.samples_ms == []

    await obs.on_push_frame(_push(UserStoppedSpeakingFrame(), first_push=False))
    await obs.on_push_frame(_push(BotStartedSpeakingFrame(), first_push=True))
    assert obs.samples_ms == []

    await obs.on_push_frame(_push(UserStoppedSpeakingFrame(), first_push=True))
    await obs.on_push_frame(_push(BotStartedSpeakingFrame(), first_push=True))
    assert obs.samples_ms == [600.0]


def test_summarize_latencies_and_cli(tmp_path, capsys):
    log_file = tmp_path / "transcript-demo.jsonl"
    rows = [
        {"ts": 1.0, "session": "s1", "role": "user", "text": "hello"},
        {"ts": 2.0, "session": "s1", "role": "metric", "text": "lat", "latency_ms": 800.0},
        {"ts": 3.0, "session": "s1", "role": "metric", "text": "lat", "latency_ms": 1000.0},
        {"ts": 4.0, "session": "s1", "role": "metric", "text": "lat", "latency_ms": 1200.0},
        {"ts": 5.0, "session": "s1", "role": "metric", "text": "lat", "latency_ms": 1400.0},
        {"ts": 6.0, "session": "s1", "role": "metric", "text": "lat", "latency_ms": 2000.0},
    ]
    log_file.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")

    stats = summarize_latencies([log_file])
    assert stats is not None
    assert stats.count == 5
    assert stats.min_ms == 800.0
    assert stats.p50_ms == 1200.0
    assert stats.max_ms == 2000.0

    report = format_latency_report(stats, 1)
    assert "1200.0" in report

    rc = cli_main(["latency", str(log_file)])
    assert rc == 0
    out = capsys.readouterr().out
    assert "1200.0" in out


def test_summarize_latencies_empty_returns_none(tmp_path):
    empty_file = tmp_path / "transcript-empty.jsonl"
    empty_file.write_text('{"ts": 1.0, "role": "user", "text": "hi"}\n', encoding="utf-8")
    assert summarize_latencies([empty_file]) is None


def test_groq_stt_and_edge_tts_config_and_services(base_env):
    env = {
        **base_env,
        "STT_PROVIDER": "groq",
        "GROQ_API_KEY": "gsk_test_1234567890abcdef",
        "TTS_PROVIDER": "edge",
        "TTS_VOICE": "vi-VN-HoaiMyNeural",
    }
    cfg = load_config(env)
    cfg.validate()
    assert cfg.required_providers() == {"openai", "groq"}
    assert type(build_stt(cfg)).__name__ == "GroqSTTService"
    assert type(build_tts(cfg)).__name__ == "EdgeTTSService"

    gtts_cfg = load_config({**env, "TTS_PROVIDER": "gtts"})
    gtts_cfg.validate()
    assert type(build_tts(gtts_cfg)).__name__ == "GTTSTTSService"

    c_cfg = load_config({
        **env, "STT_PROMPT": "ký túc xá, giặt sấy",
        "TTS_PROVIDER": "cartesia", "CARTESIA_API_KEY": "sk_car_test_1234567890",
        "TTS_VOICE": "a0e99841-438c-4a64-b679-ae501e7d6091",
        "TTS_SPEED": "1.1", "TTS_EMOTION": "content",
    })
    c_cfg.validate()
    assert c_cfg.model_for("tts") == "sonic-3"
    assert c_cfg.stt_prompt == "ký túc xá, giặt sấy"
    assert type(build_tts(c_cfg)).__name__ == "CartesiaTTSService"
