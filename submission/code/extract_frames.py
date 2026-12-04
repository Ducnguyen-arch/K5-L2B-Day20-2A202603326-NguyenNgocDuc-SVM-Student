"""Task 0: cắt 20 frame cho mỗi clip theo sources.csv và tạo contact sheet.

Chạy:  python extract_frames.py --team T001
Cần: sources.csv (cột clip_id, video_file, start_time), Pillow, và ffmpeg
      (dùng ffmpeg trong PATH; nếu không có, tự lấy bản đi kèm imageio-ffmpeg).
Kết quả: frames/c01/T001_c01_001.jpg ... và contact/c01.jpg + contact_sheet.jpg (ghép cả 10 clip).

Ghi chú về start_time:
  - Nếu video_file nằm trong raw/ (video gốc dài), lấy đoạn từ start_time trong sources.csv.
  - Nếu video_file nằm trong clips/ (clip đã cắt sẵn 4 s), luôn lấy từ giây 0,
    vì start_time trong sources.csv là mốc trong video gốc.
"""
from __future__ import annotations

import argparse
import csv
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image


def find_ffmpeg() -> str | None:
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
    except ImportError:
        return None
    return imageio_ffmpeg.get_ffmpeg_exe()


def resolve_video(raw_dir: Path, video_file: str) -> tuple[Path, str]:
    """Trả về (đường dẫn video, start_time dùng cho lệnh ffmpeg)."""
    in_raw = raw_dir / video_file
    if in_raw.exists():
        return in_raw, ""            # caller điền start_time từ sources.csv
    in_clips = raw_dir.parent / "clips" / video_file
    if in_clips.exists():
        return in_clips, "00:00:00"  # clip đã cắt: bắt đầu từ 0
    in_data = raw_dir.parent / "data" / "clips" / video_file
    if in_data.exists():
        return in_data, "00:00:00"  # clip trong data/clips của Coach
    return in_raw, ""


def extract(ffmpeg, video, start, out_dir, team, clip):
    out_dir.mkdir(parents=True, exist_ok=True)
    for old in out_dir.glob("*.jpg"):
        old.unlink()
    cmd = [ffmpeg, "-y", "-hide_banner", "-loglevel", "error"]
    if start:
        cmd += ["-ss", start]
    cmd += ["-i", str(video),
            "-vf", "fps=5,scale=1280:-2", "-frames:v", "20", "-q:v", "2",
            str(out_dir / f"{team}_{clip}_%03d.jpg")]
    subprocess.run(cmd, check=True)
    n = len(list(out_dir.glob("*.jpg")))
    print(f"{clip}: {n} frame" + ("" if n == 20 else "  <-- KHÔNG ĐỦ 20!"))
    return n


def contact_sheet(frame_dir, out_path, cols=5, thumb_w=256):
    files = sorted(frame_dir.glob("*.jpg"))
    if not files:
        return None
    ims = [Image.open(f) for f in files]
    th = int(ims[0].height * thumb_w / ims[0].width)
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * thumb_w, rows * th), "black")
    for k, im in enumerate(ims):
        sheet.paste(im.resize((thumb_w, th)), ((k % cols) * thumb_w, (k // cols) * th))
    sheet.save(out_path, quality=85)
    return sheet


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--team", required=True)
    ap.add_argument("--sources", default="sources.csv")
    ap.add_argument("--raw", default="raw")
    ap.add_argument("--frames", default="frames")
    a = ap.parse_args()

    # Chạy được từ mọi thư mục: mặc định lấy đường dẫn theo thư mục gốc repo
    # (script nằm ở submission/code/ nên phải đi lên 2 cấp).
    root = Path(__file__).resolve().parent.parent.parent
    sources = Path(a.sources)
    raw = Path(a.raw)
    frames = Path(a.frames)
    contact = Path("contact")
    for p in (sources, raw, frames, contact):
        if not p.is_absolute():
            p = root / p
    if not sources.exists():
        sources = Path(a.sources)
    if not raw.exists():
        raw = Path(a.raw)
    if not frames.exists():
        frames = Path(a.frames)
    if not contact.exists():
        contact = Path("contact")

    ffmpeg = find_ffmpeg()
    if not ffmpeg:
        print("[THIẾU] không có ffmpeg. Cài bằng: pip install imageio-ffmpeg "
              "hoặc winget install Gyan.FFmpeg", file=sys.stderr)
        return 127

    contact.mkdir(parents=True, exist_ok=True)
    sheets = []
    with open(sources, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            clip = row["clip_id"].strip()
            video, forced_start = resolve_video(raw, row["video_file"].strip())
            start = forced_start or row["start_time"].strip()
            if not video.exists():
                print(f"[LỖI] {clip}: không thấy video {video}")
                continue
            out = frames / clip
            extract(ffmpeg, video, start, out, a.team, clip)
            s = contact_sheet(out, contact / f"{clip}.jpg")
            if s:
                sheets.append(s.resize((s.width // 2, s.height // 2)))

    if sheets:  # ghép các contact sheet của từng clip thành 1 ảnh dọc
        W = max(s.width for s in sheets)
        big = Image.new("RGB", (W, sum(s.height for s in sheets)), "black")
        y = 0
        for s in sheets:
            big.paste(s, (0, y)); y += s.height
        big.save(root / "contact_sheet.jpg", quality=80)
        print(f"Đã tạo {root / 'contact_sheet.jpg'}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
