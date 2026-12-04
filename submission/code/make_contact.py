"""Dựng contact sheet cho các clip đã cắt: mỗi clip 1 ảnh lưới 5x4 (20 frame), và 1 ảnh gộp.

Chạy: python make_contact.py
Cần: Pillow, imageio-ffmpeg.
"""
from __future__ import annotations

import glob
import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent
CLIPS = sorted(glob.glob(str(ROOT / "clips" / "*.mp4")))
OUT = ROOT / "contact"
COLS, ROWS = 5, 4
THUMB_W = 256


def frames_of(ffmpeg: str, mp4: str, tmp: Path) -> list[Path]:
    tmp.mkdir(parents=True, exist_ok=True)
    subprocess.run([ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", mp4,
                    "-vf", "fps=5", "-q:v", "2", str(tmp / "f_%03d.jpg")], check=True)
    return sorted(tmp.glob("f_*.jpg"))


def grid(paths: list[Path]) -> Image.Image:
    ims = [Image.open(p) for p in paths]
    w, h = ims[0].size
    th = int(h * THUMB_W / w)
    sheet = Image.new("RGB", (COLS * THUMB_W, ROWS * th), "black")
    for k, im in enumerate(ims[: COLS * ROWS]):
        sheet.paste(im.resize((THUMB_W, th)), ((k % COLS) * THUMB_W, (k // COLS) * th))
    return sheet


def main() -> int:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    OUT.mkdir(exist_ok=True)
    sheets = []
    for mp4 in CLIPS:
        cid = Path(mp4).stem
        with tempfile.TemporaryDirectory() as d:
            files = frames_of(ffmpeg, mp4, Path(d))
            if not files:
                print(f"[LỖI] {cid}: không lấy được frame")
                continue
            sheet = grid(files)
        sheet.save(OUT / f"{cid}.jpg", quality=88)
        sheets.append((cid, sheet))
        print(f"{cid}: {sheet.width}x{sheet.height} ({len(files)} frame)")

    if sheets:
        w = max(s.width for _, s in sheets)
        h = sum(s.height for _, s in sheets)
        big = Image.new("RGB", (w, h), "black")
        y = 0
        for cid, s in sheets:
            big.paste(s, (0, y))
            y += s.height
        big = big.resize((w // 2, h // 2))
        big.save(ROOT / "contact_sheet.jpg", quality=85)
        print(f"Đã tạo contact_sheet.jpg ({big.width}x{big.height})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
