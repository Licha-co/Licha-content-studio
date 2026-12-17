"""Baca dan tulis file subtitle SRT sederhana."""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass
class Cue:
    start: float
    end: float
    text: str


def _parse_time(stamp: str) -> float:
    hours, minutes, rest = stamp.strip().split(":")
    seconds, millis = rest.split(",")
    return int(hours) * 3600 + int(minutes) * 60 + int(seconds) + int(millis) / 1000


def _format_time(seconds: float) -> str:
    seconds = max(0.0, seconds)
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int(round((seconds - int(seconds)) * 1000))
    if millis == 1000:
        secs += 1
        millis = 0
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def parse_srt(text: str) -> list[Cue]:
    cues: list[Cue] = []
    blocks = re.split(r"\n\s*\n", text.strip())
    for block in blocks:
        lines = [line.strip() for line in block.strip().splitlines() if line.strip()]
        if not lines:
            continue
        timing = next((line for line in lines if "-->" in line), None)
        if timing is None:
            continue
        start_raw, end_raw = timing.split("-->")
        body = " ".join(line for line in lines if "-->" not in line and not line.isdigit())
        if body:
            cues.append(Cue(_parse_time(start_raw), _parse_time(end_raw), body))
    return cues


def write_srt(cues: list[Cue]) -> str:
    parts = []
    for index, cue in enumerate(cues, start=1):
        parts.append(
            f"{index}\n{_format_time(cue.start)} --> {_format_time(cue.end)}\n{cue.text}\n"
        )
    return "\n".join(parts)
