"""Cut a whole limb (hand + tool + forearm/sleeve) out of an illustration so it can swing about its joint.

usage: python3 tools/cutout_arms.py <birefnet_lite.onnx> <spec.json>
spec: {name: {"img": "img10", "poly": [[x,y],...], "pivot": [x,y], "r": [r0, r1]}}  (1920x1080 frame coords)
The salient mask is limited to the polygon (feathered).  The plate keeps the ORIGINAL picture within r0 of the
pivot and paints the limb out beyond r1, so a small rotation about the pivot never opens a gap at the joint.
Writes assets/img/cut/<name>.png, assets/img/cut/<img>_arm_plate.jpg and merges into parts.json
(x, y, w, h and the pivot as fractions of the cut-out box).
"""
import sys, json
from pathlib import Path
import numpy as np, cv2, onnxruntime as ort

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "wau-bulan/assets/img"
OUT = IMG / "cut"
sess = ort.InferenceSession(sys.argv[1], providers=["CPUExecutionProvider"])
MEAN, STD = np.array([0.485, 0.456, 0.406]), np.array([0.229, 0.224, 0.225])


def frame(name):
    src = cv2.imread(str(IMG / f"{name}.jpg"))
    k = max(1920 / src.shape[1], 1080 / src.shape[0])
    big = cv2.resize(src, (round(src.shape[1] * k), round(src.shape[0] * k)), interpolation=cv2.INTER_CUBIC)
    ox, oy = (big.shape[1] - 1920) // 2, (big.shape[0] - 1080) // 2
    return big[oy:oy + 1080, ox:ox + 1920].copy()


def salient(im, box):
    x0, y0, x1, y1 = box
    crop = im[y0:y1, x0:x1]
    inp = cv2.resize(cv2.cvtColor(crop, cv2.COLOR_BGR2RGB), (1024, 1024)).astype(np.float32) / 255
    inp = ((inp - MEAN) / STD).transpose(2, 0, 1)[None].astype(np.float32)
    m = sess.run(None, {"input_image": inp})[0][0, 0]
    m = 1 / (1 + np.exp(-m)) if m.min() < 0 or m.max() > 1 else m
    full = np.zeros(im.shape[:2], np.float32)
    full[y0:y1, x0:x1] = cv2.resize(m, (x1 - x0, y1 - y0))
    return full


spec = json.load(open(sys.argv[2]))
info_p = OUT / "parts.json"
info = json.load(open(info_p))
for name, s in spec.items():
    im = frame(s["img"])
    poly = np.array(s["poly"], np.int32)
    pm = np.zeros(im.shape[:2], np.uint8)
    cv2.fillPoly(pm, [poly], 255)
    pm = cv2.GaussianBlur(pm.astype(np.float32) / 255, (0, 0), s.get("feather", 4))
    x, y, w, h = cv2.boundingRect(poly)
    pad = 40
    box = (max(0, x - pad), max(0, y - pad), min(1920, x + w + pad), min(1080, y + h + pad))
    a = salient(im, box) if s.get("salient", True) else np.ones(im.shape[:2], np.float32)
    for b in s.get("boxes", []):            # extra close-ups (e.g. a sleeve the whole-box pass missed)
        a = np.maximum(a, salient(im, tuple(b)))
    a = np.clip(a, 0, 1) * pm
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > 0.5).astype(np.uint8))
    if n > 2:
        big = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
        a *= cv2.GaussianBlur(cv2.dilate((lab == big).astype(np.uint8), np.ones((15, 15), np.uint8)).astype(np.float32), (0, 0), 3)
    # soften the limb into the body around the pivot (the plate is untouched there)
    px, py = s["pivot"]
    r0, r1 = s.get("r", (70, 190))
    yy, xx = np.mgrid[0:1080, 0:1920]
    dist = np.hypot(xx - px, yy - py)
    join = np.clip((dist - r0 * 0.4) / (r0 * 0.8), 0, 1)
    a = a * join
    ys, xs = np.where(a > 0.02)
    X0, Y0, X1, Y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    cv2.imwrite(str(OUT / f"{name}.png"), np.dstack([im, (a * 255).astype(np.uint8)])[Y0:Y1, X0:X1])
    # plate: inpaint the limb away from the joint, keep the original near it
    hole = cv2.dilate((a > 0.08).astype(np.uint8) * 255, np.ones((s.get("grow", 25),) * 2, np.uint8))
    cl = s.get("close", 31)
    if cl > 1:
        hole = cv2.morphologyEx(hole, cv2.MORPH_CLOSE, np.ones((cl, cl), np.uint8))
    fill = cv2.inpaint(im, hole, 9, cv2.INPAINT_TELEA)
    soft = cv2.GaussianBlur(hole.astype(np.float32) / 255, (0, 0), 4)
    keep = np.clip((dist - r0) / max(1, r1 - r0), 0, 1)
    wgt = (soft * keep)[..., None]
    cv2.imwrite(str(OUT / f"{s['img']}_arm_plate.jpg"), (im * (1 - wgt) + fill * wgt).astype(np.uint8),
                [cv2.IMWRITE_JPEG_QUALITY, 92])
    info[name] = {"img": s["img"], "x": int(X0), "y": int(Y0), "w": int(X1 - X0), "h": int(Y1 - Y0),
                  "pivot": [round(float(px - X0) / (X1 - X0), 4), round(float(py - Y0) / (Y1 - Y0), 4)]}
    print(name, info[name])
    if len(sys.argv) > 3:   # debug view: limb tinted over the frame
        dbg = im.copy(); dbg[..., 2] = np.clip(dbg[..., 2] + a * 120, 0, 255)
        cv2.polylines(dbg, [poly], True, (0, 255, 0), 2); cv2.circle(dbg, (px, py), 10, (255, 0, 255), -1)
        cv2.imwrite(f"{sys.argv[3]}/dbg_{name}.jpg", cv2.resize(dbg, (960, 540)))
json.dump(info, open(info_p, "w"), indent=1)
