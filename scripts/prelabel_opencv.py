"""Pre-label baseline bằng OpenCV cổ điển (không cần mạng, không cần trọng số model).

Sinh XML CVAT for video 1.1 cho clip 10 s · 5 fps · 50 frame, lớp Road v2.0:
- lane (polyline): Canny + mặt nạ màu trắng/vàng + HoughLinesP trong vùng ROI hình thang,
  gom thành vạch trái (L1) và phải (R1) gần xe nhất, làm mượt theo thời gian;
  style ước từ tỷ lệ phủ mặt nạ dọc vạch (thấp → dashed), color từ HSV dọc vạch.
- traffic_light (rectangle): đốm đỏ/vàng/xanh rất sáng, bão hòa cao, xung quanh tối, nửa trên ảnh.
- traffic_sign (rectangle): đốm đỏ/xanh dương/vàng có hình tròn, tam giác hoặc chữ nhật;
  group suy từ màu + hình (tròn đỏ → prohibitory, tròn xanh → mandatory,
  chữ nhật xanh → information, tam giác vàng → warning).
Box được nối thành track bằng IoU / khoảng cách tâm; track ngắn hơn MIN_TRACK frame bị bỏ.

Chạy (từ thư mục gốc repo):
    python3 scripts/prelabel_opencv.py data/clips/clip_nt01.mp4 \
        --team T001 --out submission/prelabel/T001_clip_nt01_model.xml
    thêm --overlay out/overlay để ghi ảnh từng frame có vẽ track (để review).

Cần: opencv-python, numpy (chỉ cho script này; svmlab/ vẫn dùng thư viện chuẩn).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from svmlab.cvat_video import Shape, Track, Video, to_xml  # noqa: E402

MODEL_NAME = "OpenCV baseline v1 (Canny+HoughLinesP lane, HSV blob traffic_light/traffic_sign, IoU tracker)"
MIN_TRACK = 3


# ---------------------------------------------------------------- lane
def lane_masks(hsv: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    white = cv2.inRange(hsv, (0, 0, 175), (180, 45, 255))
    yellow = cv2.inRange(hsv, (12, 70, 120), (38, 255, 255))
    return white, yellow


def detect_lanes(frame: np.ndarray) -> dict[str, tuple[float, float, float, float]]:
    """Trả về {'L1': (x_bottom, y_bottom, x_top, y_top), 'R1': ...} theo pixel."""
    h, w = frame.shape[:2]
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    white, yellow = lane_masks(hsv)
    paint = cv2.dilate(cv2.bitwise_or(white, yellow), np.ones((5, 5), np.uint8))
    gray = cv2.GaussianBlur(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (5, 5), 0)
    edges = cv2.bitwise_and(cv2.Canny(gray, 60, 160), paint)
    y_top, y_bot = int(0.60 * h), int(0.90 * h)
    roi = np.zeros_like(edges)
    poly = np.array([[(int(0.05 * w), y_bot), (int(0.42 * w), y_top), (int(0.58 * w), y_top),
                      (int(0.95 * w), y_bot)]], np.int32)
    cv2.fillPoly(roi, poly, 255)
    edges = cv2.bitwise_and(edges, roi)
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, 25, minLineLength=25, maxLineGap=40)
    out: dict[str, tuple[float, float, float, float]] = {}
    if lines is None:
        return out
    sides: dict[str, list[tuple[float, float, float]]] = {"L1": [], "R1": []}
    for x1, y1, x2, y2 in lines.reshape(-1, 4):
        if x2 == x1:
            continue
        m = (y2 - y1) / (x2 - x1)
        if abs(m) < 0.35 or abs(m) > 4:
            continue
        b = y1 - m * x1
        length = float(np.hypot(x2 - x1, y2 - y1))
        x_at_bot = (y_bot - b) / m
        if m < 0 and x_at_bot < 0.62 * w:
            sides["L1"].append((m, b, length))
        elif m > 0 and x_at_bot > 0.38 * w:
            sides["R1"].append((m, b, length))
    for side, items in sides.items():
        if not items:
            continue
        wts = np.array([it[2] for it in items])
        # Vạch gần xe nhất: lấy các đoạn có x ở đáy gần tâm ảnh nhất (trong nhóm 40% gần nhất).
        xb = np.array([(y_bot - b) / m for m, b, _ in items])
        dist = np.abs(xb - w / 2)
        keep = dist <= np.quantile(dist, 0.4) + 40
        m = float(np.average([it[0] for it, k in zip(items, keep) if k], weights=wts[keep]))
        b = float(np.average([it[1] for it, k in zip(items, keep) if k], weights=wts[keep]))
        out[side] = ((y_bot - b) / m, float(y_bot), (y_top - b) / m, float(y_top))
    return out


def lane_attributes(frame: np.ndarray, seg: tuple[float, float, float, float]) -> dict[str, str]:
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    white, yellow = lane_masks(hsv)
    xb, yb, xt, yt = seg
    hits_w = hits_y = n = 0
    for t in np.linspace(0, 1, 60):
        x, y = int(xb + t * (xt - xb)), int(yb + t * (yt - yb))
        x0, x1 = max(0, x - 4), min(frame.shape[1], x + 5)
        if not 0 <= y < frame.shape[0] or x0 >= x1:
            continue
        n += 1
        hits_w += bool(white[y, x0:x1].any())
        hits_y += bool(yellow[y, x0:x1].any())
    cover = (hits_w + hits_y) / n if n else 0
    color = "yellow" if hits_y > hits_w else "white"
    return {"position": "", "style": "solid" if cover >= 0.6 else "dashed", "color": color, "kind": "single"}


# ---------------------------------------------------------------- blobs
def iou(a, b) -> float:
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def detect_lights(frame: np.ndarray) -> list[tuple[tuple[float, float, float, float], str]]:
    h, w = frame.shape[:2]
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    masks = {
        "red": cv2.inRange(hsv, (0, 130, 200), (8, 255, 255)) | cv2.inRange(hsv, (170, 130, 200), (180, 255, 255)),
        "yellow": cv2.inRange(hsv, (15, 130, 200), (32, 255, 255)),
        "green": cv2.inRange(hsv, (45, 110, 180), (95, 255, 255)),
    }
    dets = []
    v = hsv[:, :, 2]
    for color, mask in masks.items():
        mask[int(0.55 * h):] = 0
        n, _, stats, _ = cv2.connectedComponentsWithStats(mask)
        for i in range(1, n):
            x, y, bw, bh, area = stats[i]
            if not 6 <= area <= 500 or not 0.6 <= bw / max(bh, 1) <= 1.6:
                continue
            pad = max(bw, bh)
            x0, y0 = max(0, x - pad), max(0, y - pad)
            x1, y1 = min(w, x + bw + pad), min(h, y + bh + pad)
            ring = v[y0:y1, x0:x1].astype(float)
            if ring.size == 0 or ring.mean() > 110:  # đèn thật nằm trong vỏ tối
                continue
            dets.append(((float(x - 0.5 * bw), float(y - 0.5 * bh), float(x + 1.5 * bw), float(y + 1.5 * bh)), color))
    return dets


def detect_signs(frame: np.ndarray) -> list[tuple[tuple[float, float, float, float], str]]:
    h, w = frame.shape[:2]
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    masks = {
        "red": cv2.inRange(hsv, (0, 110, 70), (9, 255, 255)) | cv2.inRange(hsv, (168, 110, 70), (180, 255, 255)),
        "blue": cv2.inRange(hsv, (100, 140, 60), (125, 255, 255)),
        "yellow": cv2.inRange(hsv, (18, 140, 120), (32, 255, 255)),
    }
    dets = []
    for color, mask in masks.items():
        mask[int(0.62 * h):] = 0
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for c in contours:
            area = cv2.contourArea(c)
            if not 180 <= area <= 9000:
                continue
            x, y, bw, bh = cv2.boundingRect(c)
            if not 0.6 <= bw / max(bh, 1) <= 1.7:
                continue
            per = cv2.arcLength(c, True)
            circ = 4 * np.pi * area / (per * per) if per else 0
            approx = cv2.approxPolyDP(c, 0.04 * per, True)
            fill = area / float(bw * bh)
            if circ > 0.72:
                shape = "circle"
            elif len(approx) == 3:
                shape = "triangle"
            elif len(approx) == 4 and fill > 0.8:
                shape = "rect"
            else:
                continue
            group = {("red", "circle"): "prohibitory", ("blue", "circle"): "mandatory",
                     ("blue", "rect"): "information", ("yellow", "triangle"): "warning",
                     ("red", "triangle"): "warning"}.get((color, shape))
            if group is None:
                continue
            dets.append(((float(x), float(y), float(x + bw), float(y + bh)), group))
    return dets


class BoxTracker:
    def __init__(self, label: str, attr: str, max_gap: int = 1):
        self.label, self.attr, self.max_gap = label, attr, max_gap
        self.tracks: list[dict] = []

    def update(self, f: int, dets):
        live = [t for t in self.tracks if f - t["last"] <= self.max_gap + 1]
        used = set()
        for box, val in sorted(dets, key=lambda d: -(d[0][2] - d[0][0]) * (d[0][3] - d[0][1])):
            best, best_s = None, 0.0
            for t in live:
                if id(t) in used:
                    continue
                pb = t["shapes"][t["last"]][0]
                s = iou(box, pb)
                if s < 0.2:  # vật nhỏ: thử khoảng cách tâm
                    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
                    px, py = (pb[0] + pb[2]) / 2, (pb[1] + pb[3]) / 2
                    size = max(pb[2] - pb[0], pb[3] - pb[1], 8)
                    d = np.hypot(cx - px, cy - py)
                    s = 0.21 if d < 1.5 * size else 0.0
                if s > best_s:
                    best, best_s = t, s
            if best is None:
                best = {"shapes": {}, "last": f}
                self.tracks.append(best)
            best["shapes"][f] = (box, val)
            best["last"] = f
            used.add(id(best))

    def finished(self) -> list[dict]:
        return [t for t in self.tracks if len(t["shapes"]) >= MIN_TRACK]


# ---------------------------------------------------------------- main
def run(video_path: Path, clip: str, overlay: Path | None) -> Video:
    cap = cv2.VideoCapture(str(video_path))
    frames = []
    while True:
        ok, img = cap.read()
        if not ok:
            break
        frames.append(img)
    cap.release()
    if not frames:
        raise SystemExit(f"[LỖI] không đọc được frame từ {video_path}")
    h, w = frames[0].shape[:2]

    lights = BoxTracker("traffic_light", "color")
    signs = BoxTracker("traffic_sign", "group")
    lane_raw: dict[str, dict[int, tuple]] = {"L1": {}, "R1": {}}
    for f, img in enumerate(frames):
        for side, seg in detect_lanes(img).items():
            lane_raw[side][f] = seg
        lights.update(f, detect_lights(img))
        signs.update(f, detect_signs(img))

    tracks: list[Track] = []
    tid = 0
    for side in ("L1", "R1"):
        raw = lane_raw[side]
        if len(raw) < MIN_TRACK:
            continue
        # Làm mượt EMA; lấp khoảng trống ≤ 2 frame bằng giá trị trước đó.
        smooth: dict[int, tuple] = {}
        prev, gap = None, 0
        for f in range(len(frames)):
            if f in raw:
                cur = np.array(raw[f])
                prev = cur if prev is None else 0.6 * cur + 0.4 * prev
                gap = 0
            elif prev is not None and gap < 2:
                gap += 1
            else:
                prev = None
                continue
            smooth[f] = tuple(float(v) for v in prev)
        attrs_votes = [lane_attributes(frames[f], s) for f, s in smooth.items()]
        style = max(("solid", "dashed"), key=lambda s: sum(a["style"] == s for a in attrs_votes))
        color = max(("white", "yellow"), key=lambda c: sum(a["color"] == c for a in attrs_votes))
        attrs = {"position": side, "style": style, "color": color, "kind": "single"}
        t = Track(tid, "lane")
        for f, (xb, yb, xt, yt) in smooth.items():
            t.shapes[f] = Shape("polyline", [(xb, yb), (xt, yt)], dict(attrs))
        tracks.append(t)
        tid += 1
    for tracker, kind_attr in ((lights, "color"), (signs, "group")):
        for tr in tracker.finished():
            t = Track(tid, tracker.label)
            if tracker.label == "traffic_light":
                # Màu theo đa số trong cửa sổ 3 frame để giảm nhấp nháy.
                fs = sorted(tr["shapes"])
                for k, f in enumerate(fs):
                    win = [tr["shapes"][fs[j]][1] for j in range(max(0, k - 1), min(len(fs), k + 2))]
                    col = max(set(win), key=win.count)
                    t.shapes[f] = Shape("rectangle", [tr["shapes"][f][0][:2], tr["shapes"][f][0][2:]],
                                        {"color": col, "type": "vehicle"})
            else:
                vals = [v for _, v in tr["shapes"].values()]
                grp = max(set(vals), key=vals.count)
                for f, (box, _) in tr["shapes"].items():
                    t.shapes[f] = Shape("rectangle", [box[:2], box[2:]], {"group": grp})
            tracks.append(t)
            tid += 1

    video = Video(clip, w, h, len(frames), tracks, source_name=f"{clip}.mp4")
    if overlay:
        draw_overlay(frames, video, overlay)
    return video


def draw_overlay(frames, video: Video, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    colors = {"lane": (0, 212, 255), "traffic_light": (40, 39, 214), "traffic_sign": (180, 119, 31)}
    for f, img in enumerate(frames):
        im = img.copy()
        for gx in range(0, im.shape[1], 100):
            cv2.line(im, (gx, 0), (gx, 12), (255, 255, 255), 1)
            cv2.putText(im, str(gx), (gx + 2, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        for gy in range(0, im.shape[0], 100):
            cv2.line(im, (0, gy), (12, gy), (255, 255, 255), 1)
            cv2.putText(im, str(gy), (14, gy + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        for t in video.tracks:
            s = t.shapes.get(f)
            if s is None:
                continue
            c = colors.get(t.label, (255, 255, 255))
            pts = [(int(x), int(y)) for x, y in s.points]
            if s.kind == "rectangle":
                cv2.rectangle(im, pts[0], pts[1], c, 2)
            else:
                cv2.polylines(im, [np.array(pts)], False, c, 3)
            val = next(iter(s.attributes.values()), "") if t.label != "lane" else s.attributes.get("style", "")
            cv2.putText(im, f"#{t.id} {t.label} {val}", (pts[0][0], max(12, pts[0][1] - 6)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, c, 2)
        cv2.putText(im, f"f{f}", (im.shape[1] - 70, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
        cv2.imwrite(str(out / f"f{f:02d}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 85])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Pre-label baseline OpenCV → CVAT for video 1.1")
    ap.add_argument("video")
    ap.add_argument("--out", required=True)
    ap.add_argument("--clip", help="mã clip (mặc định: tên file video bỏ đuôi)")
    ap.add_argument("--overlay", type=Path)
    args = ap.parse_args(argv)
    clip = args.clip or Path(args.video).stem
    video = run(Path(args.video), clip, args.overlay)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(to_xml(video), encoding="utf-8")
    counts = {}
    for t in video.tracks:
        counts[t.label] = counts.get(t.label, 0) + 1
    print(f"Đã ghi {args.out}: {video.n_frames} frame, {len(video.tracks)} track {counts}")
    print(f"Model: {MODEL_NAME}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
