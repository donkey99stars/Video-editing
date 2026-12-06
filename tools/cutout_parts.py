"""Cut moving parts (hands, tools, coin...) out of an illustration for 2.5D motion.

usage: python3 tools/cutout_parts.py <birefnet_lite.onnx> name=img:x0,y0,x1,y1[:all] ...
Boxes are in 1920x1080 frame coordinates (CSS object-fit:cover framing of the picture).
Writes assets/img/cut/<name>.png (cropped RGBA), <img>_<name>_plate.jpg (part painted out)
and merges the placement into assets/img/cut/parts.json.
"""
import sys, json
from pathlib import Path
import numpy as np, cv2, onnxruntime as ort

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "wau-bulan/assets/img"
OUT = IMG / "cut"
OUT.mkdir(exist_ok=True)
sess = ort.InferenceSession(sys.argv[1], providers=["CPUExecutionProvider"])
MEAN, STD = np.array([0.485, 0.456, 0.406]), np.array([0.229, 0.224, 0.225])


def frame(name):
    src = cv2.imread(str(IMG / f"{name}.jpg"))
    k = max(1920 / src.shape[1], 1080 / src.shape[0])
    big = cv2.resize(src, (round(src.shape[1] * k), round(src.shape[0] * k)), interpolation=cv2.INTER_CUBIC)
    ox, oy = (big.shape[1] - 1920) // 2, (big.shape[0] - 1080) // 2
    return big[oy:oy + 1080, ox:ox + 1920].copy()


def mask(im, box):
    x0, y0, x1, y1 = box
    crop = im[y0:y1, x0:x1]
    inp = cv2.resize(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB), (1024, 1024)).astype(np.float32) / 255
    inp = ((inp - MEAN) / STD).transpose(2, 0, 1)[None].astype(np.float32)
    m = sess.run(None, {"input_image": inp})[0][0, 0]
    m = 1 / (1 + np.exp(-m)) if m.min() < 0 or m.max() > 1 else m
    full = np.zeros(im.shape[:2], np.float32)
    full[y0:y1, x0:x1] = cv2.resize(m, (x1 - x0, y1 - y0))
    # fade the mask out near the crop border so nothing ends in a hard straight edge
    ramp = np.zeros_like(full)
    ramp[y0:y1, x0:x1] = 1
    ramp = cv2.GaussianBlur(cv2.erode(ramp, np.ones((15, 15), np.uint8)), (0, 0), 5)
    return full * ramp


def plate(im, alpha):
    hole = cv2.dilate((alpha > 0.1).astype(np.uint8) * 255, np.ones((21, 21), np.uint8))
    hole = cv2.morphologyEx(hole, cv2.MORPH_CLOSE, np.ones((41, 41), np.uint8))
    cnts, _ = cv2.findContours(hole, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(hole, cnts, -1, 255, thickness=cv2.FILLED)
    fill = cv2.inpaint(im, hole, 9, cv2.INPAINT_TELEA)
    soft = cv2.GaussianBlur(hole.astype(np.float32) / 255, (0, 0), 4)[..., None]
    return (im * (1 - soft) + fill * soft).astype(np.uint8)


info_p = OUT / "parts.json"
info = json.load(open(info_p)) if info_p.exists() else {}
plates = {}
for arg in sys.argv[2:]:
    name, rest = arg.split("=")
    img, box, *mode = rest.split(":")
    box = tuple(int(v) for v in box.split(","))
    im = frame(img)
    a = mask(im, box)
    if not mode:   # keep the largest blob only
        n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0.5).astype(np.uint8))
        if n > 1:
            big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
            a *= cv2.dilate((lab == big).astype(np.uint8), np.ones((9, 9), np.uint8))
    ys, xs = np.where(a > 0.03)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    rgba = np.dstack([im, (np.clip(a, 0, 1) * 255).astype(np.uint8)])[y0:y1, x0:x1]
    cv2.imwrite(str(OUT / f"{name}.png"), rgba)
    info[name] = {"img": img, "x": int(x0), "y": int(y0), "w": int(x1 - x0), "h": int(y1 - y0)}
    plates.setdefault(img, []).append(a)
    print(name, info[name])
for img, alphas in plates.items():
    cv2.imwrite(str(OUT / f"{img}_parts_plate.jpg"), plate(frame(img), np.maximum.reduce(alphas)), [cv2.IMWRITE_JPEG_QUALITY, 92])
json.dump(info, open(info_p, "w"), indent=1)
