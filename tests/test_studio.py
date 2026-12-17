"""Tes unit ringan: pecah adegan, SRT, segmen sunyi."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from licha_studio.clip import keep_segments
from licha_studio.render import split_scenes
from licha_studio.srt import parse_srt, write_srt


def test_split_scenes():
    scenes = split_scenes("Satu kalimat pendek. Dua kalimat berikutnya di sini.")
    assert scenes
    assert all(len(scene) <= 130 for scene in scenes)


def test_srt_roundtrip():
    text = "1\n00:00:01,000 --> 00:00:03,500\nHalo dunia\n"
    cues = parse_srt(text)
    assert len(cues) == 1
    assert cues[0].start == 1.0 and cues[0].end == 3.5
    assert "Halo dunia" in write_srt(cues)


def test_keep_segments():
    segments = keep_segments(10.0, [(3.0, 5.0)])
    assert segments[0][0] == 0.0
    assert segments[-1][1] == 10.0
    assert len(segments) == 2


if __name__ == "__main__":
    test_split_scenes()
    test_srt_roundtrip()
    test_keep_segments()
    print("semua tes lolos")
