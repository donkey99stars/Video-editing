"""Cut the kite out of an illustration so it can fly on its own layer.

For each (image, box): run BiRefNet-lite (ONNX) on the crop around the kite, keep the mask,
write   assets/img/cut/<img>_kite.png   (RGBA, 1920x1080 cover framing, kite only)
and     assets/img/cut/<img>_plate.jpg  (the same picture with the kite painted out).
Usage:  python3 tools/kite_cutout.py <path/to/birefnet_lite.onnx>
"""
import sys
from pathlib import Path
import numpy as np, cv2, onnxruntime as ort

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "wau-bulan/assets/img"
OUT = IMG / "cut"
OUT.mkdir(exist_ok=True)
BOXES = {  # x0, y0, x1, y1 around the kite (1920x1080 frame)
    "img04": (960, 30, 1760, 700),
    "img05": (230, 30, 950, 500),
    "img19": (880, 0, 1780, 780),
    "img20": (1230, 0, 1770, 400),
}
sess = ort.InferenceSession(sys.argv[1], providers=["CPUExecutionProvider"])
mean, std = np.array([0.485, 0.456, 0.406]), np.array([0.229, 0.224, 0.225])

for name, (x0, y0, x1, y1) in BOXES.items():
    src = cv2.imread(str(IMG / f"{name}.jpg"))
    # same framing as CSS object-fit:cover in a 1920x1080 box
    k = max(1920 / src.shape[1], 1080 / src.shape[0])
    big = cv2.resize(src, (round(src.shape[1] * k), round(src.shape[0] * k)), interpolation=cv2.INTER_CUBIC)
    ox, oy = (big.shape[1] - 1920) // 2, (big.shape[0] - 1080) // 2
    im = big[oy:oy + 1080, ox:ox + 1920].copy()
    crop = im[y0:y1, x0:x1]
    inp = cv2.resize(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB), (1024, 1024)).astype(np.float32) / 255
    inp = ((inp - mean) / std).transpose(2, 0, 1)[None].astype(np.float32)
    m = sess.run(None, {"input_image": inp})[0][0, 0]
    m = 1 / (1 + np.exp(-m)) if m.min() < 0 or m.max() > 1 else m
    m = cv2.resize(m, (x1 - x0, y1 - y0))
    full = np.zeros(im.shape[:2], np.float32)
    full[y0:y1, x0:x1] = m
    # keep the largest blob (the kite), soften the edge a touch
    hard = (full > 0.5).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(hard)
    if n > 1:
        big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
        keep = cv2.dilate((lab == big).astype(np.uint8), np.ones((9, 9), np.uint8))
        full *= keep
    alpha = np.clip(full, 0, 1)
    rgba = np.dstack([im, (alpha * 255).astype(np.uint8)])
    cv2.imwrite(str(OUT / f"{name}_kite.png"), rgba)
    # clean plate: paint out the kite (grown mask) from the surrounding sky
    hole = cv2.dilate((alpha > 0.15).astype(np.uint8) * 255, np.ones((25, 25), np.uint8))
    hole = cv2.morphologyEx(hole, cv2.MORPH_CLOSE, np.ones((61, 61), np.uint8))
    cnts, _ = cv2.findContours(hole, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(hole, cnts, -1, 255, thickness=cv2.FILLED)   # no islands of kite left inside
    small = cv2.resize(im, None, fx=0.5, fy=0.5)
    hs = cv2.resize(hole, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_NEAREST)
    fill = cv2.inpaint(small, hs, 12, cv2.INPAINT_TELEA)
    fill = cv2.GaussianBlur(cv2.resize(fill, (im.shape[1], im.shape[0])), (0, 0), 6)
    soft = cv2.GaussianBlur(hole.astype(np.float32) / 255, (0, 0), 6)[..., None]
    plate = (im * (1 - soft) + fill * soft).astype(np.uint8)
    cv2.imwrite(str(OUT / f"{name}_plate.jpg"), plate, [cv2.IMWRITE_JPEG_QUALITY, 92])
    ys, xs = np.where(alpha > 0.5)
    print(name, "kite bbox", xs.min(), ys.min(), xs.max(), ys.max(), "area", len(xs))

# ---- crop each kite to its box; record where it sits in the frame (for in-place animation)
import json
info = {}
for name in BOXES:
    k = cv2.imread(str(OUT / f"{name}_kite.png"), cv2.IMREAD_UNCHANGED)
    ys, xs = np.where(k[..., 3] > 8)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    cv2.imwrite(str(OUT / f"{name}_kite_crop.png"), k[y0:y1, x0:x1])
    info[name] = {"x": int(x0), "y": int(y0), "w": int(x1 - x0), "h": int(y1 - y0)}
    (OUT / f"{name}_kite.png").unlink()
json.dump(info, open(OUT / "kites.json", "w"), indent=1)
print(info)
