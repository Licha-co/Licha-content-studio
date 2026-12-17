"""Render adegan faceless: latar gradien, teks besar, subtitle terbakar."""
from __future__ import annotations

import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 1080, 1920
FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
# Palet adegan bergiliran: (atas, bawah, aksen)
PALETTES = [
    ((18, 24, 54), (64, 24, 84), (255, 196, 64)),
    ((10, 42, 52), (16, 84, 72), (120, 255, 196)),
    ((52, 18, 28), (96, 36, 24), (255, 170, 90)),
    ((24, 24, 32), (52, 58, 92), (150, 190, 255)),
]


def _font(size: int) -> ImageFont.FreeTypeFont:
    for candidate in FONT_CANDIDATES:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def split_scenes(script: str, max_chars: int = 110) -> list[str]:
    """Pecah naskah jadi adegan per kalimat, gabung yang pendek."""
    import re

    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", script.strip()) if s.strip()]
    scenes: list[str] = []
    for sentence in sentences:
        if scenes and len(scenes[-1]) + 1 + len(sentence) <= max_chars:
            scenes[-1] = f"{scenes[-1]} {sentence}"
        else:
            scenes.append(sentence)
    return scenes or [script.strip()]


def scene_image(text: str, index: int, total: int, title: str) -> Image.Image:
    top, bottom, accent = PALETTES[index % len(PALETTES)]
    image = Image.new("RGB", (WIDTH, HEIGHT), top)
    draw = ImageDraw.Draw(image)
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        color = tuple(int(top[c] + (bottom[c] - top[c]) * ratio) for c in range(3))
        draw.line([(0, y), (WIDTH, y)], fill=color)
    # Garis aksen dan nomor adegan.
    draw.rectangle([80, 150, 240, 166], fill=accent)
    draw.text((80, 190), title.upper(), font=_font(44), fill=accent)
    draw.text((80, HEIGHT - 170), f"{index + 1} / {total}", font=_font(40), fill=(220, 220, 230))
    # Teks utama terbungkus rapi di tengah.
    wrapped = textwrap.wrap(text, width=22)
    font = _font(72)
    line_height = 96
    start_y = (HEIGHT - line_height * len(wrapped)) // 2
    for offset, line in enumerate(wrapped):
        box = draw.textbbox((0, 0), line, font=font)
        x = (WIDTH - (box[2] - box[0])) // 2
        draw.text((x, start_y + offset * line_height), line, font=font, fill=(255, 255, 255))
    return image


def probe_duration(path: Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(result.stdout.strip())


def render_faceless(
    script: str,
    output: Path,
    title: str = "Licha Studio",
    seconds_per_scene: float = 3.0,
    audio: Path | None = None,
    workdir: Path | None = None,
) -> Path:
    """Render MP4 vertikal 1080x1920 dari naskah.

    Audio opsional dari file suara yang disediakan pengguna. Tanpa audio,
    trek sunyi ditambahkan supaya file tetap valid untuk platform.
    """
    scenes = split_scenes(script)
    work = workdir or output.parent / ".licha-work"
    work.mkdir(parents=True, exist_ok=True)

    if audio is not None:
        total_seconds = probe_duration(audio)
        per_scene = max(1.2, total_seconds / len(scenes))
    else:
        per_scene = seconds_per_scene
        total_seconds = per_scene * len(scenes)

    concat_lines = []
    for index, text in enumerate(scenes):
        frame = work / f"scene-{index:03d}.png"
        scene_image(text, index, len(scenes), title).save(frame)
        concat_lines.append(f"file '{frame.resolve()}'")
        concat_lines.append(f"duration {per_scene:.3f}")
    concat_lines.append(f"file '{(work / f'scene-{len(scenes) - 1:03d}.png').resolve()}'")
    concat_file = work / "concat.txt"
    concat_file.write_text("\n".join(concat_lines) + "\n", encoding="utf-8")

    command = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file)]
    if audio is not None:
        command += ["-i", str(audio)]
    else:
        command += ["-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100"]
    command += [
        "-vf", "fps=30,format=yuv420p",
        "-c:v", "libx264", "-preset", "medium", "-crf", "20",
        "-c:a", "aac", "-b:a", "128k",
        "-t", f"{total_seconds:.3f}",
        "-movflags", "+faststart",
        str(output),
    ]
    subprocess.run(command, check=True, capture_output=True, text=True)
    return output
