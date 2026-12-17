"""Clipping: video panjang jadi klip vertikal bercaption.

Caption diambil dari file SRT yang disediakan pengguna. Bagian kosong
panjang bisa dibuang dengan deteksi sunyi sederhana ffmpeg.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from .render import probe_duration
from .srt import Cue, parse_srt, write_srt

VERTICAL = "crop='min(iw,ih*9/16)':ih,scale=1080:1920:flags=lanczos,setsar=1"


def detect_silences(video: Path, noise_db: float = -35.0, min_seconds: float = 0.8) -> list[tuple[float, float]]:
    result = subprocess.run(
        ["ffmpeg", "-i", str(video), "-af",
         f"silencedetect=noise={noise_db}dB:d={min_seconds}", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    starts = [float(v) for v in re.findall(r"silence_start: ([\d.]+)", result.stderr)]
    ends = [float(v) for v in re.findall(r"silence_end: ([\d.]+)", result.stderr)]
    return list(zip(starts, ends))


def keep_segments(duration: float, silences: list[tuple[float, float]], pad: float = 0.15) -> list[tuple[float, float]]:
    segments: list[tuple[float, float]] = []
    cursor = 0.0
    for start, end in silences:
        keep_end = min(duration, start + pad)
        if keep_end - cursor > 0.3:
            segments.append((cursor, keep_end))
        cursor = max(cursor, end - pad)
    if duration - cursor > 0.3:
        segments.append((cursor, duration))
    return segments or [(0.0, duration)]


def clip_video(
    video: Path,
    output: Path,
    start: float = 0.0,
    end: float | None = None,
    srt_file: Path | None = None,
    trim_silence: bool = False,
) -> Path:
    duration = probe_duration(video)
    end = duration if end is None else min(end, duration)
    work = output.parent / ".licha-work"
    work.mkdir(parents=True, exist_ok=True)

    filters = [VERTICAL]
    if srt_file is not None:
        cues = parse_srt(srt_file.read_text(encoding="utf-8"))
        shifted = [
            Cue(max(0.0, c.start - start), max(0.1, c.end - start), c.text)
            for c in cues if c.end > start and c.start < end
        ]
        shifted_file = work / "clip.srt"
        shifted_file.write_text(write_srt(shifted), encoding="utf-8")
        style = "FontSize=20,Bold=1,PrimaryColour=&HFFFFFF,OutlineColour=&H000000,Outline=2,Alignment=2,MarginV=90"
        filters.append(f"subtitles='{shifted_file.resolve()}':force_style='{style}'")

    if trim_silence:
        silences = [(max(start, s), min(end, e)) for s, e in detect_silences(video)
                    if e > start and s < end]
        segments = [(s - start, e - start) for s, e in keep_segments(end - start,
                    [(s - start, e - start) for s, e in silences])]
        parts, labels = [], []
        for index, (seg_start, seg_end) in enumerate(segments):
            parts.append(
                f"[0:v]trim=start={seg_start:.3f}:end={seg_end:.3f},setpts=PTS-STARTPTS[v{index}];"
                f"[0:a]atrim=start={seg_start:.3f}:end={seg_end:.3f},asetpts=PTS-STARTPTS[a{index}]"
            )
            labels.append(f"[v{index}][a{index}]")
        graph = ";".join(parts) + ";" + "".join(labels) + \
            f"concat=n={len(segments)}:v=1:a=1[vcat][acat];[vcat]{','.join(filters)}[vout]"
        command = ["ffmpeg", "-y", "-ss", str(start), "-to", str(end), "-i", str(video),
                   "-filter_complex", graph, "-map", "[vout]", "-map", "[acat]"]
    else:
        command = ["ffmpeg", "-y", "-ss", str(start), "-to", str(end), "-i", str(video),
                   "-vf", ",".join(filters)]

    command += ["-c:v", "libx264", "-preset", "medium", "-crf", "20",
                "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(output)]
    subprocess.run(command, check=True, capture_output=True, text=True)
    return output
