"""Cắt raw/v05.mp4 thành 10 clip 4 giây theo các mốc thời gian bạn chọn, và ghi sources.csv.

Cách chạy (Windows):
    python cut_clips.py

Cần: Pillow, imageio-ffmpeg (đã cài). Ưu tiên ffmpeg trong PATH; nếu không có thì tự lấy
bản đi kèm imageio-ffmpeg.

Lệnh cắt tương đương (mỗi clip):
    ffmpeg -y -ss START -t 4 -i raw/v05.mp4 -vf "fps=5,scale=1280:-2" -an -c:v libx264 -crf 20 clips/clip_01.mp4

Đầu ra:
    clips/clip_01.mp4 ... clips/clip_10.mp4   (mỗi clip 20 frame ở 5 fps)
    sources.csv                                 (clip_id, video_file, start_time, end_time, ...)
"""
from __future__ import annotations

import argparse
import csv
import os
import re
import shutil
import struct
import subprocess
import sys
from pathlib import Path

# Thư mục gốc repo (script nằm ở submission/code/ nên phải đi lên 2 cấp)
ROOT = Path(__file__).resolve().parent.parent.parent

# (clip_id, start_time, end_time, note) — theo lựa chọn của bạn.
CLIPS: list[tuple[str, str, str, str]] = [
    ("c01", "00:09:35", "00:09:39", "clip1"),
    ("c02", "00:11:06", "00:11:10", "clip2"),
    ("c03", "00:11:22", "00:11:26", "clip3"),
    ("c04", "00:12:00", "00:12:04", "clip4"),
    ("c05", "00:12:52", "00:12:56", "clip5"),
    ("c06", "00:14:33", "00:14:37", "clip6"),
    ("c07", "00:15:46", "00:15:50", "clip7"),
    ("c08", "00:16:04", "00:16:08", "clip8"),
    ("c09", "00:19:20", "00:19:24", "clip9"),
    ("c10", "00:24:06", "00:24:10", "clip10"),
]

FPS = 5
WIDTH = 1280
CRF = 20


# ---------------------------------------------------------------- ffmpeg/ffprobe

def find_ffmpeg() -> str | None:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
    except ImportError:
        return None
    return imageio_ffmpeg.get_ffmpeg_exe()


def parse_time(text: str) -> float:
    parts = text.strip().split(":")
    sec = 0.0
    for p in parts:
        sec = sec * 60 + float(p)
    return sec


def fmt_time(sec: float) -> str:
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"


# ------------------------------------------------------------------ đọc mp4

def mp4_duration(path: Path) -> float | None:
    """Đọc duration (giây) từ box mvhd, không cần ffprobe."""
    def walk(f, end):
        while f.tell() + 8 <= end:
            h = f.read(8)
            if len(h) < 8:
                return
            bsize, typ = struct.unpack(">I4s", h)
            if bsize == 1:
                bsize = struct.unpack(">Q", f.read(8))[0]
            elif bsize == 0:
                bsize = end - f.tell()
            b = f.tell()
            yield typ.decode("latin1", "replace"), b, bsize
            f.seek(b + bsize)

    def find(f, end):
        for typ, b, bsize in walk(f, end):
            if typ == "mvhd":
                f.seek(b)
                d = f.read(40)
                ver = d[0]
                if ver == 0:
                    ts, dur = struct.unpack(">II", d[12:20])
                else:
                    ts, dur = struct.unpack(">IQ", d[20:32])
                return dur / ts if ts else None
            if typ in ("moov", "trak", "mdia", "edts", "minf", "stbl"):
                r = find(f, b + bsize)
                if r:
                    return r
            f.seek(b + bsize)
        return None

    try:
        with path.open("rb") as f:
            return find(f, os.path.getsize(path))
    except OSError:
        return None


def count_frames(ffmpeg: str, path: Path) -> int | None:
    """Đếm frame video bằng cách decode, không cần ffprobe."""
    proc = subprocess.run(
        [ffmpeg, "-hide_banner", "-i", str(path), "-map", "0:v:0", "-f", "null", "-"],
        capture_output=True, text=True, check=False)
    nums = re.findall(r"frame=\s*(\d+)", proc.stderr)
    return int(nums[-1]) if nums else None


# --------------------------------------------------------------------- cắt clip

def cut(ffmpeg: str, src: Path, start: float, seconds: float, out: Path, dry: bool) -> bool:
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
           "-ss", fmt_time(start), "-t", f"{seconds:.3f}", "-i", str(src),
           "-vf", f"fps={FPS},scale={WIDTH}:-2", "-an", "-c:v", "libx264",
           "-preset", "medium", "-crf", str(CRF), "-movflags", "+faststart", str(out)]
    print("$ " + " ".join(cmd))
    if dry:
        return True
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if r.returncode:
        print(r.stderr.strip(), file=sys.stderr)
        return False
    return True


def write_sources_csv(path: Path, rows: list[dict[str, str]]) -> None:
    fields = ["clip_id", "video_file", "source_type", "url_or_owner", "licence_or_consent",
              "recorded_date", "location", "start_time", "end_time", "scene", "conditions",
              "overlap", "note"]
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def main() -> int:
    ap = argparse.ArgumentParser(description="Cắt video thô thành clip 4s theo mốc đã chọn.")
    ap.add_argument("--src", default="raw/v05.mp4")
    ap.add_argument("--out-dir", default="clips")
    ap.add_argument("--sources", default="sources.csv")
    ap.add_argument("--seconds", type=float, default=4.0)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        print("[THIẾU] không có ffmpeg. Cài bằng: pip install imageio-ffmpeg "
              "hoặc winget install Gyan.FFmpeg", file=sys.stderr)
        return 127
    print(f"ffmpeg: {ffmpeg}")

    src = Path(a.src)
    if not src.is_absolute():
        src = ROOT / src
    if not src.exists():
        print(f"[LỖI] không thấy video nguồn {src}", file=sys.stderr)
        return 2

    total = mp4_duration(src)
    if total:
        print(f"Video: {src.name} · dài {int(total//60)}:{int(total)%60:02d}")

    out_dir = Path(a.out_dir)
    if not out_dir.is_absolute():
        out_dir = ROOT / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    rows: list[dict[str, str]] = []
    failed = 0
    for clip_id, start_s, end_s, note in CLIPS:
        start, end = parse_time(start_s), parse_time(end_s)
        seconds = end - start
        if abs(seconds - a.seconds) > 0.01:
            print(f"[CẢNH BÁO] {clip_id}: khoảng {start_s}–{end_s} dài {seconds:.1f}s "
                  f"(khác {a.seconds:.0f}s)")
        if total and end > total:
            print(f"[LỖI] {clip_id}: mốc kết thúc {end_s} vượt quá thời lượng video "
                  f"({int(total//60)}:{int(total)%60:02d})", file=sys.stderr)
            failed += 1
            continue

        out = out_dir / f"{clip_id}.mp4"
        if not cut(ffmpeg, src, start, seconds, out, a.dry_run):
            print(f"[LỖI] {clip_id}: ffmpeg cắt lỗi", file=sys.stderr)
            failed += 1
            continue
        if a.dry_run:
            rows.append({"clip_id": clip_id, "video_file": out.name, "start_time": start_s,
                         "end_time": end_s, "note": note})
            continue

        n = count_frames(ffmpeg, out)
        expect = int(round(seconds * FPS))
        flag = "" if n in (None, expect) else f"  <-- KHÔNG ĐÚNG {expect} frame!"
        print(f"  {clip_id}: {n} frame{flag}")
        if n is not None and n != expect:
            failed += 1
        rows.append({"clip_id": clip_id, "video_file": out.name, "start_time": start_s,
                     "end_time": end_s, "note": note})

    if not a.dry_run:
        csv_path = Path(a.sources)
        if not csv_path.is_absolute():
            csv_path = ROOT / csv_path
        write_sources_csv(csv_path, rows)
        print(f"\nĐã ghi {csv_path}")

    print(f"\n{'Xong' if not failed else f'{failed} clip lỗi'}: {len(rows)} clip "
          f"mỗi clip {a.seconds:.0f}s @ {FPS} fps, rộng {WIDTH}px, không âm thanh.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
