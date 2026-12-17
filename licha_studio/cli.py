"""Antarmuka baris perintah Licha Content Studio.

Contoh:
  python3 -m licha_studio faceless --script naskah.txt --out video.mp4
  python3 -m licha_studio clip --video panjang.mp4 --start 30 --end 75 \
      --srt transkrip.srt --trim-silence --out klip.mp4
  python3 -m licha_studio chroma --video hijau.mp4 --out bersih.mp4
"""
from __future__ import annotations

import argparse
from pathlib import Path

from .background import remove_background
from .clip import clip_video
from .render import render_faceless


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="licha-studio", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    faceless = sub.add_parser("faceless", help="video faceless vertikal dari naskah")
    faceless.add_argument("--script", type=Path, required=True, help="file teks naskah")
    faceless.add_argument("--out", type=Path, required=True)
    faceless.add_argument("--title", default="Licha Studio")
    faceless.add_argument("--seconds-per-scene", type=float, default=3.0)
    faceless.add_argument("--audio", type=Path, default=None,
                          help="file suara yang disediakan pengguna (opsional)")

    clip = sub.add_parser("clip", help="klip vertikal bercaption dari video panjang")
    clip.add_argument("--video", type=Path, required=True)
    clip.add_argument("--out", type=Path, required=True)
    clip.add_argument("--start", type=float, default=0.0)
    clip.add_argument("--end", type=float, default=None)
    clip.add_argument("--srt", type=Path, default=None)
    clip.add_argument("--trim-silence", action="store_true")

    chroma = sub.add_parser("chroma", help="hapus background layar hijau/biru")
    chroma.add_argument("--video", type=Path, required=True)
    chroma.add_argument("--out", type=Path, required=True)
    chroma.add_argument("--key-color", default="0x00FF00")
    chroma.add_argument("--background-color", default="0x12183A")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "faceless":
        script = args.script.read_text(encoding="utf-8")
        result = render_faceless(script, args.out, title=args.title,
                                 seconds_per_scene=args.seconds_per_scene,
                                 audio=args.audio)
    elif args.command == "clip":
        result = clip_video(args.video, args.out, start=args.start, end=args.end,
                            srt_file=args.srt, trim_silence=args.trim_silence)
    else:
        result = remove_background(args.video, args.out, key_color=args.key_color,
                                   background_color=args.background_color)
    print(f"Jadi: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
