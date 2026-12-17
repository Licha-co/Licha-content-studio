"""Hapus background chroma sederhana (modul opsional).

Untuk layar hijau/biru polos. Penghapusan background AI penuh butuh
model segmentasi dan GPU, di luar cakupan studio CPU ini; modul ini
memakai chromakey ffmpeg yang jujur dan ringan.
"""
from __future__ import annotations

import subprocess
from pathlib import Path


def remove_background(
    video: Path,
    output: Path,
    key_color: str = "0x00FF00",
    similarity: float = 0.18,
    blend: float = 0.08,
    background_color: str = "0x12183A",
) -> Path:
    graph = (
        f"[0:v]chromakey={key_color}:{similarity}:{blend},format=yuva420p[fg];"
        f"color=c={background_color}:s=1080x1920:r=30[bg];"
        "[bg][fg]overlay=shortest=1,format=yuv420p[vout]"
    )
    command = ["ffmpeg", "-y", "-i", str(video), "-filter_complex", graph,
               "-map", "[vout]", "-map", "0:a?",
               "-c:v", "libx264", "-preset", "medium", "-crf", "20",
               "-c:a", "aac", "-movflags", "+faststart", str(output)]
    subprocess.run(command, check=True, capture_output=True, text=True)
    return output
