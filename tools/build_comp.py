"""Generate the Wau Bulan HyperFrames project (index.html + one scene file per shot + captions).

Inputs:  script/narration.txt, script/transcript_raw.json, script/vo_cuts.json
Outputs: wau-bulan/index.html, wau-bulan/compositions/*.html, script/timeline.json

Re-run after changing SCENES, timings or overlays:  python3 tools/build_comp.py
"""
import json, re, random, difflib, html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJ = ROOT / "wau-bulan"
COMP = PROJ / "compositions"
COMP.mkdir(exist_ok=True)

W, H = 1920, 1080
KITES = json.load(open(ROOT / "wau-bulan/assets/img/cut/kites.json"))   # in-place kite cutouts (tools/kite_cutout.py)
PARTS = json.load(open(ROOT / "wau-bulan/assets/img/cut/parts.json"))   # hands, tools, figures (tools/cutout_parts.py)
FAR = {"19": (320, 303), "20": (293, 320), "04": (298, 320), "20b": (293, 320), "04b": (298, 320)}               # small far-kite sprites, px
GOLD, CREAM, RED, INK = "#E2B04A", "#FFF4DC", "#8E1B12", "#1A0F0A"

# ----------------------------------------------------------------------------
# 1. Voiceover lines: script text, word timings inside each cut file
# ----------------------------------------------------------------------------
cuts = json.load(open(ROOT / "script/vo_cuts.json"))
segs = json.load(open(ROOT / "script/transcript_raw.json"))
raw_words = [w for s in segs for w in s["words"]]

script_lines = [re.sub(r"\[[^\]]*\]\s*", "", l).strip()
                for l in open(ROOT / "script/narration.txt", encoding="utf-8") if l.strip()]
LINE_IDS = ["h1", "h2", "k01", "k02", "k03", "k05", "k06", "k07", "k08", "k09", "k10",
            "k11", "k12", "k13", "k14", "k15", "k16", "k17", "k18", "k19", "k20", "k21"]
assert len(script_lines) == len(LINE_IDS), (len(script_lines), len(LINE_IDS))
LINE_TEXT = dict(zip(LINE_IDS, script_lines))


def raw_to_clip(lid, t):
    """Map a time in the raw take to a time inside the cut file of line `lid`."""
    off = 0.0
    for a, b in cuts[lid]["pieces"]:
        if t < a:
            return off
        if t <= b:
            return off + (t - a)
        off += b - a
    return off


def norm(tok):
    return re.sub(r"[^0-9a-z]", "", tok.lower())


def line_words(lid):
    """Script words of a line, each with clip-local start/end (aligned to whisper by position)."""
    s0, e0 = cuts[lid]["raw_start"], cuts[lid]["raw_end"]
    ww = [w for w in raw_words if s0 - 0.05 <= w["s"] < e0]
    toks = LINE_TEXT[lid].replace("...", "… ").split()
    toks = [t for t in toks if norm(t) or t == "…"]
    toks = [t for t in toks if t != "…"]
    a = [norm(t) for t in toks]
    b = [norm(w["w"]) for w in ww]
    times = [None] * len(toks)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                times[i1 + k] = (ww[j1 + k]["s"], ww[j1 + k]["e"])
        elif op == "replace":
            ts, te = ww[j1]["s"], ww[j2 - 1]["e"]
            lens = [max(1, len(x)) for x in a[i1:i2]]
            tot, acc = sum(lens), ts
            for k, L in enumerate(lens):
                d = (te - ts) * L / tot
                times[i1 + k] = (acc, acc + d)
                acc += d
    # interpolate script words whisper did not hear
    for i, t in enumerate(times):
        if t is None:
            prev = next((times[j][1] for j in range(i - 1, -1, -1) if times[j]), s0)
            nxt = next((times[j][0] for j in range(i + 1, len(times)) if times[j]), prev + 0.3)
            times[i] = (prev, max(prev + 0.05, nxt))
    out = []
    for tok, (s, e) in zip(toks, times):
        out.append({"text": tok, "s": round(raw_to_clip(lid, s), 3), "e": round(raw_to_clip(lid, e), 3)})
    return out


WORDS = {lid: line_words(lid) for lid in LINE_IDS}


def word_t(lid, prefix, nth=0):
    """Clip-local start of the nth word in line `lid` starting with `prefix`."""
    hits = [w for w in WORDS[lid] if norm(w["text"]).startswith(norm(prefix))]
    return hits[nth]["s"]


# ----------------------------------------------------------------------------
# 2. Scenes  (img, vo line, lead, tail, transition in, fade out, camera, overlays)
#    cam: (scale_from, scale_to, origin_x, origin_y, x_from, x_to, y_from, y_to)
#    xin: ("fade", s) from black | ("x", s) crossfade | ("cut", 0)
# ----------------------------------------------------------------------------
S = []


def scene(id, img, vo=None, lead=0.5, tail=0.5, dur=None, xin=("cut", 0), fout=0.0,
          cam=(1.0, 1.08, 960, 540, 0, 0, 0, 0), ov=(), note="", img_style=None, ease="none", plate=None):
    S.append(dict(id=id, img=img, vo=vo, lead=lead, tail=tail, dur=dur, xin=xin, fout=fout,
                  cam=cam, ov=list(ov), note=note, img_style=img_style, ease=ease, plate=plate))


# MUKA DEPAN --------------------------------------------------------------------
scene("cover", "img19", None, dur=7.2, xin=("fade", 0.6),
      cam=(1.15, 1.19, 0, 420, 0, 0, 0, 0), note="Muka depan tugasan", plate="cut/img19_plate.jpg",
      ov=[("kites_far", dict(items=[dict(sp="20b", x=1240, y=170, w=46, at=0.4, dx=-30),
                                    dict(sp="04b", x=1780, y=120, w=38, at=0.9, dx=20, flip=True)])),
          ("birds", dict(n=5, x0=2000, y0=240, x1=900, y1=180, dur=7.5, at=0.6, seed=3, size=22)),
          ("kite_live", dict(name="img19", sway=4, bob=14, drift=16, pivot=(0.55, 0.42))),
          ("cover", dict(at=0.25)),
          ("sweep", dict(at=4.6, dur=1.6))])
# HOOK ------------------------------------------------------------------------
scene("s00", "img13", "h1", lead=0.9, tail=0.45, xin=("x", 0.9),
      cam=(1.0, 1.16, 937, 473, 0, 0, 0, 0), note="Hook A: busur bergetar — 'ia menyanyi'",
      ov=[("rings", dict(x=937, y=473, at=("h1", "Ia"), n=4, color=GOLD)),
          ("shake", dict(at=("h1", "Ia"), dur=1.5, amp=6, seed=11)),
          ("kinetic", dict(text="IA MENYANYI", at=("h1", "menyanyi"), x=1450, y=560, size=104, style="pop"))])
scene("s01", "img15", "h2", lead=0.35, tail=0.8, xin=("cut", 0), fout=0.6,
      cam=(1.14, 1.0, 1500, 620, 0, 0, 0, 0), note="Hook B: langit kosong, remaja & telefon",
      ov=[("kites_far", dict(items=[dict(sp="20", x=560, y=210, w=64, at=0.0, rd=0.4, dx=60, sway=7,
                                         fall=300, fall_at=("h2", "semakin"), fd=2.6)])),
          ("vignette", dict(strength=0.55)),
          ("kinetic", dict(text="SEMAKIN JARANG", at=("h2", "semakin"), x=700, y=250, size=84, color=CREAM, style="rise",
                           fall=True, out=("h2", "kedengaran")))])
# BABAK 1 ---------------------------------------------------------------------
scene("s02", "img01", "k01", lead=0.7, tail=0.45, xin=("fade", 0.9),
      cam=(1.0, 1.12, 1060, 520, 0, 0, 0, 0), note="Klip 1: pulang ke kampung",
      plate="cut/img01_parts_plate.jpg",
      ov=[("birds", dict(n=7, x0=1700, y0=170, x1=-250, y1=110, dur=8.5, at=0.2, seed=5, size=28)),
          ("part", dict(name="girl01", pivot=(0.5, 1.0), par=0.06, motions=[("y", 3, 1.1), ("rotation", 0.8, 2.2)]))])
scene("s03", "img02", "k02", lead=0.35, tail=0.45, xin=("x", 0.6),
      cam=(1.0, 1.10, 1000, 470, 0, 0, 0, 0), note="Klip 2: para rumah, kain lusuh",
      ov=[("dust", dict(x0=1080, x1=1500, y0=0, y1=820, n=26, seed=7))])
scene("s04", "img07", "k03", lead=0.25, tail=0.6, xin=("cut", 0),
      cam=(2.55, 2.30, 1140, 760, 0, 0, 0, 0), ease="power2.out",
      note="Klip 3: wau terserlah (petikan dari img07 — tiada gambar khas Klip 3)",
      ov=[("cloth", dict(at=0.0, dur=1.1)), ("sweep", dict(at=0.9, dur=1.6))])
scene("s05", "img04", None, dur=6.2, xin=("x", 0.8), fout=0.5,
      cam=(1.18, 1.04, 960, 300, 0, 0, 40, -10), ease="power1.inOut", note="Klip 4: TAJUK",
      plate="cut/img04_plate.jpg",
      ov=[("kites_far", dict(items=[dict(sp="20", x=420, y=250, w=86, at=0.5, rise=60, dx=40),
                                    dict(sp="04", x=700, y=130, w=54, at=1.3, rise=50, dx=30, flip=True)])),
          ("kite_live", dict(name="img04", sway=3.2, bob=12, drift=16, par=0.05)),
          ("shade", dict()), ("title", dict(at=1.0))])
# BABAK 2 ---------------------------------------------------------------------
scene("s06", "img05", "k05", lead=0.6, tail=0.5, xin=("fade", 0.6),
      cam=(1.08, 1.04, 960, 540, -24, 24, 0, 0), note="Klip 5: imbas kembali sepia",
      plate="cut/img05_plate.jpg",
      ov=[("kites_far", dict(items=[dict(sp="19", x=1230, y=105, w=70, at=0.8, tint="sepia", dx=-30, op=0.8)])),
          ("kite_live", dict(name="img05", sway=4.5, bob=14, drift=18, ps=2.2, pivot=(0.45, 0.4))),
          ("tag", dict(at=0.4, text="IMBAS KEMBALI", sub="Kelantan · 1960-an"))])
scene("s07", "img06", "k06", lead=0.4, tail=0.6, xin=("x", 0.8),
      cam=(1.0, 1.12, 940, 300, 0, 0, 0, 0), ease="power1.inOut", note="Klip 6: peta tiga negeri",
      ov=[("maplabel", dict(x=1350, y=368, at=("k06", "Burung"), name="Wau Burung", state="Terengganu", side="r")),
          ("maplabel", dict(x=532, y=180, at=("k06", "Jala"), name="Wau Jala Budi", state="Kedah", side="bl")),
          ("maplabel", dict(x=1035, y=165, at=("k06", "Bulan"), name="Wau Bulan", state="Kelantan", side="b", hero=True))])
scene("s08", "img07", "k07", lead=0.3, tail=0.6, xin=("x", 0.5),
      cam=(1.0, 1.10, 1150, 760, 0, 0, 0, 0), note="Klip 7: ekor bulan sabit",
      ov=[("arc", dict(at=("k07", "melengkung"), dur=1.6,
                       d="M 905 878 C 1000 960, 1180 985, 1320 930 S 1500 800, 1528 700")),
          ("crescent", dict(x=1360, y=560, at=("k07", "bulan"), text="bulan sabit"))])
scene("s09", "img08", "k08", lead=0.7, tail=0.6, xin=("cut", 0),
      cam=(1.0, 1.18, 960, 520, 0, 0, 0, 0), note="Klip 8: syiling 50 sen",
      ov=[("fact", dict(at=("k08", "diiktiraf"), kicker="DIIKTIRAF SEBAGAI", text="Warisan Kebangsaan Malaysia")),
          ("chip", dict(x=150, y=900, at=("k08", "syiling"), text="Syiling 50 sen · siri 1989")),
          ("glint", dict(name="coin08", at=[0.5, ("k08", "syiling"), ("k08", "diiktiraf")], dur=1.2))])
# BABAK 3 ---------------------------------------------------------------------
scene("s10", "img09", "k09", lead=0.4, tail=0.8, xin=("whip", 0.4), plate="cut/img09_parts_plate.jpg",
      cam=(1.0, 1.12, 900, 640, 0, 0, 0, 0), note="Klip 9: meraut buluh",
      ov=[("part", dict(name="hands09", pivot=(0.85, 0.3), motions=[("x", -11, 0.95), ("y", 8, 0.95, 0.0), ("rotation", 1.2, 1.9)])),
          ("sparks", dict(style="shaving", x=900, y=640, n=16, seed=3, angle=(170, 300), dist=(50, 150), gravity=180)),
          ("chip", dict(x=150, y=300, at=("k09", "ringan"), text="Ringan")),
          ("chip", dict(x=150, y=392, at=("k09", "kuat"), text="Kuat")),
          ("chip", dict(x=150, y=484, at=("k09", "lentur"), text="Lentur"))])
scene("s11", "img10", "k10", lead=0.3, tail=0.5, xin=("whip", 0.4), plate="cut/img10_parts_plate.jpg",
      cam=(1.0, 1.10, 960, 600, 0, 0, 0, 0), note="Klip 10: tebuk motif",
      ov=[("glow", dict(x=1160, y=190, r=220, seed=5)),
          ("part", dict(name="hand10", pivot=(1.0, 0.72), tip=(7, 285),
                        motions=[("rotation", 2.4, 1.3), ("x", 9, 1.05, 0.3), ("y", 6, 0.75, 0.1)])),
          ("sparks", dict(style="spark", x=964, y=617, n=22, seed=6, angle=(150, 330), dist=(30, 110), gravity=40)),
          ("sparks", dict(style="paper", x=960, y=620, n=12, seed=7, angle=(120, 240), dist=(40, 130), gravity=200)),
          ("fact", dict(at=("k10", "motif"), kicker="MOTIF TRADISIONAL", text="Awan Larat & Pucuk Rebung", pos="tl"))])
scene("s12", "img11", "k11", lead=0.3, tail=0.7, xin=("whip", 0.4), plate="cut/img11_parts_plate.jpg",
      cam=(1.0, 1.06, 810, 520, 0, 0, 0, 0), note="Klip 11: tampal kertas, saiz 3.5 m",
      ov=[("glow", dict(x=130, y=190, r=170, seed=8)),
          ("part", dict(name="brush11", pivot=(1.0, 0.8), motions=[("rotation", 3.2, 1.25), ("x", 14, 1.25, 0.0), ("y", -6, 1.25, 0.0)])),
          ("measure", dict(at=("k11", "tiga"), x0=232, x1=1392, y=78, text="hingga 3.5 meter"))])
scene("s13", "img12", "k12", lead=0.3, tail=0.4, xin=("whip", 0.4),
      cam=(1.0, 1.08, 1000, 560, 0, 0, 0, 0), note="Klip 12: pasang busur")
scene("s14", "img13", "k13", lead=0.4, tail=0.9, xin=("cut", 0), fout=0.5,
      cam=(1.06, 1.0, 937, 473, 0, 0, 0, 0), note="Klip 13: busur berdengung",
      ov=[("rings", dict(x=937, y=473, at=("k13", "bergetar"), n=6, color=GOLD)),
          ("shake", dict(at=("k13", "bergetar"), dur=1.8, amp=4, seed=13)),
          ("kinetic", dict(text="DENGUNGAN MERDU", at=("k13", "dengungan"), x=1430, y=600, size=78, style="tremble"))])
# BABAK 4 ---------------------------------------------------------------------
scene("s15", "img14", "k14", lead=0.5, tail=0.6, xin=("fade", 0.5),
      cam=(1.08, 1.08, 960, 540, 60, -60, 0, 0), note="Klip 14: Festival Wau Tumpat",
      ov=[("kites_far", dict(items=[dict(sp="19", x=330, y=360, w=150, at=0.1, dx=160, sway=6, blur=0),
                                    dict(sp="04", x=1480, y=210, w=110, at=0.5, dx=-140, flip=True, sway=6, blur=0.2),
                                    dict(sp="20", x=1010, y=110, w=66, at=0.9, dx=90)])),
          ("tag", dict(at=0.4, text="FESTIVAL WAU ANTARABANGSA", sub="Tumpat, Kelantan"))])
scene("s16", "img15", "k15", lead=0.4, tail=0.6, xin=("x", 0.8),
      cam=(1.0, 1.12, 1500, 620, 0, 0, 0, 0), note="Klip 15: anak muda & dunia digital",
      ov=[("screens", dict(pts=[(1190, 745), (1272, 712), (1432, 722), (1612, 738)])),
          ("notif", dict(items=[dict(x=1180, y=560, icon="heart", at=0.5, badge="99+"), dict(x=1330, y=520, icon="play", at=1.2),
                                dict(x=1480, y=560, icon="chat", at=1.9, badge="12"), dict(x=1650, y=590, icon="bell", at=2.6, badge="3"),
                                dict(x=1250, y=500, icon="heart", at=3.3), dict(x=1560, y=500, icon="play", at=4.0, badge="5")])),
          ("vignette", dict(strength=0.45))])
scene("s17", "img16", "k16", lead=0.6, tail=0.8, xin=("x", 0.8), fout=0.8,
      cam=(1.0, 1.08, 960, 560, 0, 0, 0, 0), note="Klip 16: malam, pelita",
      img_style="square", ov=[("glow", dict(x=1653, y=352, r=260, seed=3)),
                              ("fireflies", dict(n=16, x0=1450, x1=1900, y0=120, y1=650, seed=17))])
# BABAK 5 ---------------------------------------------------------------------
scene("s18", "img17", "k17", lead=0.7, tail=0.4, xin=("fade", 0.8),
      cam=(1.0, 1.10, 900, 560, 0, 0, 0, 0), note="Klip 17: subuh ke sawah",
      ov=[("birds", dict(n=6, x0=-150, y0=190, x1=2050, y1=120, dur=7.0, at=0.3, seed=8, size=30))])
scene("s19", "img18", "k18", lead=0.3, tail=0.35, xin=("cut", 0),
      cam=(1.0, 1.07, 1000, 500, 0, 0, 0, 0), note="Klip 18: lepaskan wau",
      ov=[("wind", dict(n=7, y0=60, y1=430, at=0.1, gap=0.6, seed=4))])
scene("s20", "img19", "k19", lead=0.25, tail=1.6, xin=("cut", 0),
      cam=(1.12, 1.03, 1100, 300, 0, 0, 20, -6), ease="power2.out", note="Klip 19: KLIMAKS — wau megah",
      plate="cut/img19_plate.jpg",
      ov=[("kites_far", dict(items=[dict(sp="20", x=300, y=300, w=84, at=("k19", "nyanyiannya"), off=0.0, rise=280, dx=30),
                                    dict(sp="04", x=590, y=170, w=60, at=("k19", "nyanyiannya"), off=0.6, rise=300, dx=25, flip=True),
                                    dict(sp="19", x=150, y=130, w=52, at=("k19", "nyanyiannya"), off=1.2, rise=300, dx=20),
                                    dict(sp="20b", x=760, y=400, w=44, at=("k19", "nyanyiannya"), off=1.8, rise=200, dx=20, flip=True),
                                    dict(sp="04b", x=1810, y=330, w=56, at=("k19", "nyanyiannya"), off=2.3, rise=280, dx=-20)])),
          ("kite_live", dict(name="img19", sway=3.5, bob=14, drift=18, rise=(90, 2.4), par=0.0, pivot=(0.55, 0.42))),
          ("rings", dict(x=1150, y=330, at=("k19", "nyanyiannya"), n=5, color=CREAM)),
          ("kinetic", dict(text="BERGEMA SEMULA", at=("k19", "bergema"), x=560, y=560, size=92, style="rise"))])
scene("s21", "img20", "k20", lead=0.4, tail=0.6, xin=("x", 0.5),
      cam=(1.0, 1.08, 900, 400, 0, 0, 0, 0), note="Klip 20: tali yang teguh", plate="cut/img20_plate.jpg",
      ov=[("kites_far", dict(items=[dict(sp="19", x=430, y=150, w=58, at=0.3, dx=25),
                                    dict(sp="04", x=800, y=95, w=40, at=0.8, dx=20, flip=True)])),
          ("kite_live", dict(name="img20", sway=4, bob=12, drift=14, ps=2.3, pivot=(0.5, 0.4)))])
scene("s22", "img21", "k21", lead=0.4, tail=0.7, xin=("x", 0.8),
      cam=(1.0, 1.08, 1000, 600, 0, 0, 0, 0), note="Klip 21: mewariskan", plate="cut/img21_parts_plate.jpg",
      ov=[("stars", dict(n=18, x0=1050, x1=1750, y0=10, y1=170, seed=31)),
          ("fireflies", dict(n=14, x0=1060, x1=1750, y0=160, y1=480, seed=23)),
          ("glow", dict(x=1673, y=380, r=210, seed=9)),
          ("part", dict(name="hands21", pivot=(0.5, 0.5), motions=[("x", 3.5, 0.55), ("y", 2.5, 0.38, 0.1), ("rotation", 1.4, 0.75)]))])
scene("s23", "img37", None, dur=6.6, xin=("x", 1.0),
      cam=(1.0, 1.06, 960, 380, 0, 0, 0, 0), note="Klip 22A: penutup",
      ov=[("stars", dict(n=46, x0=0, x1=1920, y0=0, y1=520, seed=21, avoid=(930, 330, 300))),
          ("kites_far", dict(items=[dict(sp="20", x=1470, y=220, w=66, at=0.4, tint="sil", dx=-40, op=0.85),
                                    dict(sp="04", x=360, y=300, w=48, at=1.0, tint="sil", dx=30, op=0.8, flip=True)])),
          ("closing", dict(at=1.2))])
scene("s24", "img38", None, dur=14.0, xin=("x", 1.0), fout=1.0,
      cam=(1.0, 1.03, 960, 540, 0, 0, 0, 0), note="Klip 22B: kredit",
      ov=[("credits", dict(at=0.6, flip=6.6))])

# ----------------------------------------------------------------------------
# 3. Timing
# ----------------------------------------------------------------------------
t = 0.0
for sc in S:
    vo_d = cuts[sc["vo"]]["duration"] if sc["vo"] else 0
    sc["dur"] = round(sc["dur"] or (sc["lead"] + vo_d + sc["tail"]), 3)
    xin_kind, xin_s = sc["xin"]
    overlap = xin_s if xin_kind in ("x", "whip") else 0.0
    sc["start"] = round(max(0.0, t - overlap), 3)
    t = sc["start"] + sc["dur"]
    if sc["vo"]:
        sc["vo_start"] = round(sc["start"] + sc["lead"], 3)
TOTAL = round(t, 2)


def at_time(sc, a):
    """Overlay anchor -> scene-local seconds. `a` is seconds or (line, word-prefix[, nth])."""
    if isinstance(a, (int, float)):
        return float(a)
    lid, pre, *n = a
    return sc["lead"] + word_t(lid, pre, *(n or [0]))


# ----------------------------------------------------------------------------
# 4. Scene files
# ----------------------------------------------------------------------------
SCENE_CSS = f"""
  #root {{ position:absolute; inset:0; overflow:hidden; background:transparent; }}
  .fx {{ position:absolute; inset:0; }}
  .cam {{ position:absolute; inset:0; will-change:transform; }}
  .plate {{ position:absolute; left:0; top:0; width:{W}px; height:{H}px; object-fit:cover; }}
  .plate.square {{ top:-640px; height:{W}px; }}
  .ov {{ position:absolute; inset:0; pointer-events:none; }}
  .label {{ position:absolute; font-family:'Lato',sans-serif; color:{CREAM}; white-space:nowrap; }}
  .card {{ background:rgba(20,10,6,0.62); border:1.5px solid rgba(226,176,74,0.85); border-radius:10px;
           padding:14px 24px 16px; box-shadow:0 10px 30px rgba(0,0,0,0.35); }}
  .kicker {{ font-family:'Lato',sans-serif; font-weight:700; letter-spacing:0.18em; font-size:28px; color:{GOLD}; }}
  .big {{ font-family:'Playfair Display',serif; font-weight:700; font-size:44px; color:{CREAM}; margin-top:4px; }}
  .chip {{ font-family:'Lato',sans-serif; font-weight:700; font-size:34px; letter-spacing:0.04em; color:{INK};
          background:{GOLD}; border-radius:999px; padding:10px 28px; box-shadow:0 6px 18px rgba(0,0,0,0.35); }}
"""


def esc(s):
    return html.escape(s, quote=True)


def osc(sel, prop, amp, period, D, ph=0.0, base=0.0):
    """Swing `prop` of `sel` between base-amp and base+amp, half a period each way, ending inside the scene."""
    half = period / 2
    n = int((D - ph) // half)
    if n < 1:
        return []
    return [f'tl.fromTo("{sel}", {{{prop}:{base - amp:.3f}}}, {{{prop}:{base + amp:.3f}, duration:{half:.3f}, '
            f'ease:"sine.inOut", repeat:{n - 1}, yoyo:true}}, {ph:.3f});']


def render_overlay(sc, k, kind, o, tl):
    """Return (markup, list of tween JS lines)."""
    pid = f"{sc['id']}-o{k}"
    D = sc["dur"]
    js = []
    if kind == "rings":
        t0 = at_time(sc, o["at"])
        n = o["n"]
        rings = "".join(
            f'<ellipse id="{pid}-r{i}" cx="{o["x"]}" cy="{o["y"]}" rx="230" ry="95" fill="none" '
            f'stroke="{o["color"]}" stroke-width="6" opacity="0" style="filter:drop-shadow(0 0 10px rgba(255,210,120,0.9))" '
            f'transform="rotate(-17 {o["x"]} {o["y"]})"/>'
            for i in range(3))
        mk = f'<svg class="ov" width="{W}" height="{H}" viewBox="0 0 {W} {H}" data-layout-ignore>{rings}</svg>'
        # n pulses, cycling through 3 rings, each expanding outward and fading
        for p in range(n):
            r = f"#{pid}-r{p % 3}"
            st = t0 + p * 0.55
            if st > D - 0.3:
                break
            js.append(f'tl.fromTo("{r}", {{scale:0.3, opacity:1, transformOrigin:"50% 50%"}}, '
                      f'{{scale:2.1, opacity:0, duration:1.6, ease:"sine.out"' + (', immediateRender:false' if p >= 3 else '') + f'}}, {st:.3f});')
        return mk, js
    if kind == "vignette":
        mk = (f'<div class="ov" style="background:radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 45%, '
              f'rgba(0,0,0,{o["strength"]}) 100%)"></div>')
        return mk, js
    if kind == "shade":
        mk = ('<div class="ov" style="background:linear-gradient(180deg, rgba(0,0,0,0) 35%, '
              'rgba(25,12,4,0.55) 100%)"></div>')
        return mk, js
    if kind == "dust":
        rnd = random.Random(o["seed"])
        dots = []
        for i in range(o["n"]):
            x = rnd.uniform(o["x0"], o["x1"])
            y = rnd.uniform(o["y0"], o["y1"])
            r = rnd.uniform(2, 5.5)
            a = rnd.uniform(0.35, 0.85)
            dots.append(f'<div id="{pid}-d{i}" style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;'
                        f'width:{2*r:.1f}px;height:{2*r:.1f}px;border-radius:50%;opacity:0;'
                        f'background:rgba(255,236,190,{a:.2f});box-shadow:0 0 {2*r:.0f}px rgba(255,236,190,{a*0.6:.2f})"></div>')
            dx, dy = rnd.uniform(-60, 60), rnd.uniform(-120, -20)
            t1 = rnd.uniform(0, 0.8)
            d1 = D * 0.45
            js.append(f'tl.fromTo("#{pid}-d{i}", {{x:0, y:0, opacity:0}}, {{x:{dx:.0f}, y:{dy:.0f}, opacity:1, '
                      f'duration:{d1:.2f}, ease:"sine.inOut"}}, {t1:.2f});')
            js.append(f'tl.to("#{pid}-d{i}", {{x:{dx*2:.0f}, y:{dy*2:.0f}, opacity:0.2, duration:{D - t1 - d1:.2f}, '
                      f'ease:"sine.inOut"}}, {t1 + d1:.2f});')
        return f'<div class="ov" data-layout-ignore>{"".join(dots)}</div>', js
    if kind == "cloth":
        # an old cloth (warm brown, textured by stripes) pulled off to the right, revealing the kite
        mk = (f'<div id="{pid}" class="ov" style="background:repeating-linear-gradient(100deg,#5a4128 0 14px,#634830 14px 30px,'
              f'#4e3822 30px 41px);box-shadow:-30px 0 60px rgba(0,0,0,0.6)"></div>')
        js.append(f'tl.fromTo("#{pid}", {{xPercent:0}}, {{xPercent:105, duration:{o["dur"]}, ease:"power3.inOut"}}, {o["at"]});')
        return mk, js
    if kind == "sweep":
        mk = (f'<div id="{pid}" class="ov" style="background:linear-gradient(105deg, rgba(255,220,140,0) 35%, '
              f'rgba(255,226,160,0.45) 50%, rgba(255,220,140,0) 65%);mix-blend-mode:screen"></div>')
        js.append(f'tl.fromTo("#{pid}", {{xPercent:-80}}, {{xPercent:90, duration:{o["dur"]}, ease:"power2.inOut"}}, {o["at"]});')
        return mk, js
    if kind == "title":
        t0 = o["at"]
        mk = f"""
<div class="ov" style="display:flex;flex-direction:column;align-items:center;justify-content:center;padding-top:470px">
  <div id="{pid}-t" style="font-family:'Playfair Display',serif;font-weight:700;font-size:150px;letter-spacing:0.14em;
       color:{GOLD};text-shadow:0 6px 30px rgba(0,0,0,0.55);line-height:1">WAU BULAN</div>
  <svg width="760" height="44" viewBox="0 0 760 44" style="margin:22px 0 14px;overflow:visible">
    <line id="{pid}-l1" x1="360" y1="22" x2="20" y2="22" stroke="{GOLD}" stroke-width="2.5" stroke-linecap="round"/>
    <line id="{pid}-l2" x1="400" y1="22" x2="740" y2="22" stroke="{GOLD}" stroke-width="2.5" stroke-linecap="round"/>
    <path id="{pid}-m" d="M 392 6 A 17 17 0 1 0 392 38 A 13 13 0 1 1 392 6 Z" fill="{GOLD}"/>
  </svg>
  <div id="{pid}-s" style="font-family:'Playfair Display',serif;font-style:italic;font-size:50px;color:{CREAM};
       text-shadow:0 4px 18px rgba(0,0,0,0.6)">Bulan Sabit di Langit Kelantan</div>
</div>"""
        js += [f'tl.fromTo("#{pid}-t", {{opacity:0, scale:1.12, filter:"blur(10px)"}}, '
               f'{{opacity:1, scale:1, filter:"blur(0px)", duration:1.4, ease:"expo.out"}}, {t0});',
               f'tl.fromTo("#{pid}-m", {{opacity:0, scale:0.4, transformOrigin:"50% 50%"}}, {{opacity:1, scale:1, duration:0.6, ease:"back.out(1.6)"}}, {t0+0.7});',
               f'tl.fromTo(["#{pid}-l1","#{pid}-l2"], {{attr:{{x2:(i)=>i?400:360}}}}, {{attr:{{x2:(i)=>i?740:20}}, duration:0.9, ease:"power3.out"}}, {t0+0.8});',
               f'tl.fromTo("#{pid}-s", {{opacity:0, filter:"blur(8px)"}}, {{opacity:1, filter:"blur(0px)", duration:0.5, ease:"power2.out"}}, {t0+1.3});']
        return mk, js
    if kind == "tag":
        t0 = o["at"]
        mk = f"""
<div id="{pid}" class="label card" style="left:110px;top:90px;padding:14px 26px 14px 18px">
  <div style="display:flex;align-items:center;gap:16px">
    <div id="{pid}-bar" style="width:6px;height:64px;background:{GOLD};border-radius:3px"></div>
    <div><div class="kicker">{esc(o['text'])}</div>
         <div style="font-family:'Playfair Display',serif;font-style:italic;font-size:36px;color:{CREAM};
              text-shadow:0 3px 12px rgba(0,0,0,0.7)">{esc(o['sub'])}</div></div>
  </div>
</div>"""
        js += [f'tl.fromTo("#{pid}-bar", {{scaleY:0, transformOrigin:"50% 0%"}}, {{scaleY:1, duration:0.5, ease:"power3.out"}}, {t0});',
               f'tl.fromTo("#{pid} .kicker", {{opacity:0, x:-14}}, {{opacity:1, x:0, duration:0.5, ease:"expo.out"}}, {t0+0.15});',
               f'tl.fromTo("#{pid} .kicker + div", {{opacity:0, filter:"blur(6px)"}}, {{opacity:1, filter:"blur(0px)", duration:0.4, ease:"power2.out"}}, {t0+0.35});',
               f'tl.to("#{pid}", {{opacity:0, duration:0.4, ease:"power2.in"}}, {D-0.9:.2f});']
        return mk, js
    if kind == "maplabel":
        t0 = at_time(sc, o["at"])
        hero = o.get("hero")
        side = o["side"]
        pos = {"r": f"left:{o['x']+70}px;top:{o['y']-40}px",
               "l": f"left:{o['x']-420}px;top:{o['y']+60}px",
               "b": f"left:{o['x']-150}px;top:{o['y']+90}px",
               "bl": f"left:{o['x']-60}px;top:{o['y']+95}px"}[side]
        border = f"2.5px solid {GOLD}" if hero else "1.5px solid rgba(226,176,74,0.85)"
        bg = "rgba(142,27,18,0.94)" if hero else "rgba(20,10,6,0.86)"
        mk = f"""
<div id="{pid}-ring" style="position:absolute;left:{o['x']-80}px;top:{o['y']-80}px;width:160px;height:160px;border-radius:50%;
     border:3px solid {GOLD};opacity:0"></div>
<div id="{pid}" class="label" style="{pos}">
  <div style="background:{bg};border:{border};border-radius:10px;padding:10px 22px 12px;box-shadow:0 8px 24px rgba(0,0,0,0.35)">
    <div style="font-family:'Playfair Display',serif;font-weight:700;font-size:{40 if hero else 34}px;color:{CREAM}">{esc(o['name'])}</div>
    <div class="kicker" style="font-size:24px;color:{'#FFE3A3' if hero else GOLD}">{esc(o['state']).upper()}</div>
  </div>
</div>"""
        js += [f'tl.fromTo("#{pid}-ring", {{opacity:0.9, scale:0.3}}, {{opacity:0, scale:1.4, duration:1.0, ease:"sine.out"}}, {t0-0.05:.3f});',
               f'tl.fromTo("#{pid}", {{opacity:0, scale:0.86, transformOrigin:"0% 50%"}}, {{opacity:1, scale:1, duration:0.45, ease:"back.out(1.5)"}}, {t0:.3f});']
        return mk, js
    if kind == "arc":
        t0 = at_time(sc, o["at"])
        mk = (f'<svg class="ov" width="{W}" height="{H}" viewBox="0 0 {W} {H}" data-layout-ignore style="overflow:visible">'
              f'<path id="{pid}-g" d="{o["d"]}" fill="none" stroke="rgba(255,214,120,0.35)" stroke-width="22" stroke-linecap="round" pathLength="100" stroke-dasharray="100 120" stroke-dashoffset="110"/>'
              f'<path id="{pid}" d="{o["d"]}" fill="none" stroke="{GOLD}" stroke-width="10" stroke-linecap="round" pathLength="100" stroke-dasharray="100 120" stroke-dashoffset="110"/></svg>')
        js.append(f'tl.fromTo(["#{pid}","#{pid}-g"], {{strokeDashoffset:110}}, {{strokeDashoffset:0, duration:{o["dur"]}, ease:"power2.inOut"}}, {t0:.3f});')
        return mk, js
    if kind == "crescent":
        t0 = at_time(sc, o["at"])
        mk = f"""
<div id="{pid}" class="label" style="left:{o['x']}px;top:{o['y']}px;display:flex;align-items:center;gap:12px">
  <svg width="44" height="44" viewBox="0 0 44 44"><path d="M 30 4 A 19 19 0 1 0 30 40 A 15 15 0 1 1 30 4 Z" fill="{GOLD}"/></svg>
  <div style="font-family:'Playfair Display',serif;font-style:italic;font-size:40px;color:{CREAM};text-shadow:0 3px 14px rgba(0,0,0,0.8)">{esc(o['text'])}</div>
</div>"""
        js.append(f'tl.fromTo("#{pid}", {{opacity:0, filter:"blur(8px)"}}, {{opacity:1, filter:"blur(0px)", duration:0.35, ease:"power2.out"}}, {t0:.3f});')
        return mk, js
    if kind == "fact":
        t0 = at_time(sc, o["at"])
        pos = "left:120px;top:100px" if o.get("pos") == "tl" else "right:120px;top:100px"
        mk = f"""
<div id="{pid}" class="label card" style="{pos}">
  <div class="kicker">{esc(o['kicker'])}</div>
  <div class="big">{esc(o['text'])}</div>
</div>"""
        js += [f'tl.fromTo("#{pid}", {{opacity:0, y:-18}}, {{opacity:1, y:0, duration:0.55, ease:"expo.out"}}, {t0:.3f});',
               f'tl.to("#{pid}", {{opacity:0, duration:0.3, ease:"power2.in"}}, {D-0.7:.2f});']
        return mk, js
    if kind == "chip":
        t0 = at_time(sc, o["at"])
        mk = f'<div id="{pid}" class="label chip" style="left:{o["x"]}px;top:{o["y"]}px">{esc(o["text"])}</div>'
        js += [f'tl.fromTo("#{pid}", {{opacity:0, scale:0.7, transformOrigin:"0% 50%"}}, {{opacity:1, scale:1, duration:0.4, ease:"back.out(1.7)"}}, {t0:.3f});',
               f'tl.to("#{pid}", {{opacity:0, duration:0.25, ease:"power2.in"}}, {max(t0 + 0.6, D - 0.45):.2f});']
        return mk, js
    if kind == "measure":
        t0 = at_time(sc, o["at"])
        x0, x1, y = o["x0"], o["x1"], o["y"]
        mid = (x0 + x1) / 2
        mk = f"""
<svg class="ov" width="{W}" height="{H}" viewBox="0 0 {W} {H}" data-layout-ignore style="overflow:visible">
  <line id="{pid}-a" x1="{mid}" y1="{y}" x2="{mid}" y2="{y}" stroke="{GOLD}" stroke-width="4"/>
  <line id="{pid}-b" x1="{mid}" y1="{y}" x2="{mid}" y2="{y}" stroke="{GOLD}" stroke-width="4"/>
  <line id="{pid}-ta" x1="{x0}" y1="{y-18}" x2="{x0}" y2="{y+18}" stroke="{GOLD}" stroke-width="4" opacity="0"/>
  <line id="{pid}-tb" x1="{x1}" y1="{y-18}" x2="{x1}" y2="{y+18}" stroke="{GOLD}" stroke-width="4" opacity="0"/>
</svg>
<div id="{pid}" class="label" style="left:{mid-200}px;top:{y+22}px;width:400px;text-align:center">
  <span class="chip" style="font-size:36px">{esc(o['text'])}</span></div>"""
        js += [f'tl.fromTo("#{pid}-a", {{attr:{{x2:{mid}}}}}, {{attr:{{x2:{x0}}}, duration:0.6, ease:"power3.out"}}, {t0:.3f});',
               f'tl.fromTo("#{pid}-b", {{attr:{{x2:{mid}}}}}, {{attr:{{x2:{x1}}}, duration:0.6, ease:"power3.out"}}, {t0:.3f});',
               f'tl.fromTo(["#{pid}-ta","#{pid}-tb"], {{opacity:0}}, {{opacity:1, duration:0.1}}, {t0+0.55:.3f});',
               f'tl.fromTo("#{pid}", {{opacity:0, scale:0.6, transformOrigin:"50% 0%"}}, {{opacity:1, scale:1, duration:0.45, ease:"back.out(1.8)"}}, {t0+0.35:.3f});']
        return mk, js
    if kind == "glow":
        rnd = random.Random(o["seed"])
        r = o["r"]
        mk = (f'<div id="{pid}" class="ov" style="left:{o["x"]-r}px;top:{o["y"]-r}px;width:{2*r}px;height:{2*r}px;inset:auto;'
              f'border-radius:50%;background:radial-gradient(circle, rgba(255,190,90,0.55) 0%, rgba(255,160,60,0.18) 45%, '
              f'rgba(255,150,50,0) 70%);mix-blend-mode:screen;opacity:0.7"></div>')
        tt = 0.0
        while tt < D:
            d = round(rnd.uniform(0.12, 0.35), 2)
            js.append(f'tl.to("#{pid}", {{opacity:{rnd.uniform(0.45, 1.0):.2f}, scale:{rnd.uniform(0.94, 1.06):.3f}, '
                      f'duration:{d:.2f}, ease:"sine.inOut"}}, {tt:.2f});')
            tt += d
        return mk, js
    if kind == "closing":
        t0 = o["at"]
        mk = f"""
<div class="ov" style="background:linear-gradient(180deg, rgba(0,0,0,0) 50%, rgba(10,4,2,0.6) 100%)"></div>
<div class="ov" style="display:flex;flex-direction:column;align-items:center;justify-content:flex-end;padding-bottom:150px">
  <div id="{pid}-a" style="font-family:'Playfair Display',serif;font-style:italic;font-size:66px;color:{CREAM};
       text-shadow:0 4px 22px rgba(0,0,0,0.8)">Jagalah warisan,</div>
  <div id="{pid}-b" style="font-family:'Playfair Display',serif;font-style:italic;font-size:66px;color:{GOLD};
       text-shadow:0 4px 22px rgba(0,0,0,0.8);margin-top:6px">kerana ia identiti kita.</div>
</div>"""
        js += [f'tl.fromTo("#{pid}-a", {{opacity:0, filter:"blur(10px)"}}, {{opacity:1, filter:"blur(0px)", duration:0.9, ease:"power2.out"}}, {t0});',
               f'tl.fromTo("#{pid}-b", {{opacity:0, filter:"blur(10px)"}}, {{opacity:1, filter:"blur(0px)", duration:0.9, ease:"power2.out"}}, {t0+1.1});']
        return mk, js
    if kind == "credits":
        # two pages: (1) every AI / software tool and what it made, (2) licences + ethics note
        t0 = o["at"]
        flip = o["flip"]
        rows = [
            ("Skrip & Naratif", "Draf awal: Claude (Anthropic) & Gemini (Google) — disemak, diolah & disahkan faktanya oleh kumpulan"),
            ("Ilustrasi", "Gemini (Google) — dijana mengikut arahan babak kumpulan"),
            ("Suara Latar", "ElevenLabs v3 — suara “Aisyah”"),
            ("Muzik", "ElevenLabs Sound Effects v3 — gamelan, lofi & rebana (dijana AI)"),
            ("Kesan Bunyi", "ElevenLabs Sound Effects v3 & pustaka bunyi HyperFrames"),
            ("Suntingan, Animasi & Miks", "Claude Code (Anthropic) dengan HyperFrames — atas arahan & semakan kumpulan"),
            ("Transkripsi & Sari Kata", "Whisper (OpenAI) melalui faster-whisper"),
            ("Pemotongan Imej", "BiRefNet — wau, tangan & watak dipisahkan untuk animasi"),
            ("Perisian Sokongan", "FFmpeg, GSAP, OpenCV"),
        ]
        rows_html = "".join(
            f'<div class="crow" style="display:flex;gap:26px;margin:6px 0"><div style="width:400px;text-align:right;'
            f'font-family:Lato,sans-serif;font-weight:700;font-size:28px;letter-spacing:0.03em;color:{RED}">{esc(x)}</div>'
            f'<div style="width:820px;font-family:Lato,sans-serif;font-size:28px;color:#3a2016;line-height:1.25">{esc(y)}</div></div>'
            for x, y in rows)
        notes = [
            ("LESEN", "Suara, muzik & kesan bunyi ElevenLabs dijana di bawah pelan percuma — untuk kegunaan pendidikan, bukan komersial, dengan atribusi kepada ElevenLabs. Bunyi HyperFrames mengikut lesen pustakanya."),
            ("KETELUSAN AI & ETIKA", "Watak-watak dalam video ini adalah rekaan bagi tujuan penceritaan kreatif. Fakta sejarah, motif seni dan nilai budaya Wau Bulan telah disemak oleh kumpulan bagi menghormati keaslian warisan Melayu Kelantan."),
        ]
        notes_html = "".join(
            f'<div class="nrow" style="width:1180px;margin:14px 0;text-align:center;font-family:Lato,sans-serif;font-size:29px;line-height:1.4;color:#3a2016">'
            f'<b style="color:{RED};letter-spacing:0.08em">{esc(x)}</b><br/>{esc(y)}</div>' for x, y in notes)
        head = (f'<div style="font-family:\'Playfair Display\',serif;font-weight:700;font-size:50px;color:{RED};letter-spacing:0.03em">'
                f'WAU BULAN: <span style="font-style:italic;font-weight:400">Bulan Sabit di Langit Kelantan</span></div>'
                f'<div style="width:560px;height:2px;background:{GOLD};margin:12px 0 14px"></div>')
        mk = f"""
<div id="{pid}-p1" class="ov" style="display:flex;flex-direction:column;align-items:center;justify-content:center">
  <div id="{pid}-h">{head}</div>
  <div class="kicker" style="color:{RED};margin-bottom:8px">KREDIT ALAT AI & PERISIAN</div>
  <div id="{pid}-rows">{rows_html}</div>
</div>
<div id="{pid}-p2" class="ov" style="display:flex;flex-direction:column;align-items:center;justify-content:center;opacity:0">
  {head}
  <div id="{pid}-notes">{notes_html}</div>
</div>"""
        js += [f'tl.fromTo("#{pid}-h", {{opacity:0, y:12}}, {{opacity:1, y:0, duration:0.6, ease:"expo.out"}}, {t0});',
               f'tl.fromTo("#{pid}-rows .crow", {{opacity:0, x:-10}}, {{opacity:1, x:0, duration:0.35, stagger:0.1, ease:"power1.out"}}, {t0 + 0.3});',
               f'tl.to("#{pid}-p1", {{opacity:0, duration:0.5, ease:"power1.in"}}, {flip:.2f});',
               f'tl.to("#{pid}-p2", {{opacity:1, duration:0.6, ease:"power1.out"}}, {flip + 0.4:.2f});',
               f'tl.fromTo("#{pid}-notes .nrow", {{opacity:0, y:10}}, {{opacity:1, y:0, duration:0.45, stagger:0.35, ease:"power2.out"}}, {flip + 0.5:.2f});']
        return mk, js
    if kind == "part":
        # a cut-out hand / tool / figure moving on its own layer over the painted-out plate.
        # motions: list of (prop, amp, period[, phase]) — each on its own nested wrapper
        k = PARTS[o["name"]]
        px, py = o.get("pivot", (0.5, 0.5))
        org = f"{px*100:.0f}% {py*100:.0f}%"
        mots = o.get("motions", [])
        opens = "".join(f'<div id="{pid}-m{i}" style="position:absolute;inset:0;transform-origin:{org}">' for i in range(len(mots)))
        closes = "</div>" * len(mots)
        kids = ""
        if o.get("tip"):
            tx, ty = o["tip"]
            kids = (f'<div id="{pid}-tip" style="position:absolute;left:{tx - 22}px;top:{ty - 22}px;width:44px;height:44px;border-radius:50%;'
                    f'background:radial-gradient(circle, #FFFFFF 0%, #FFE7A0 22%, rgba(255,214,120,0) 68%);mix-blend-mode:screen"></div>')
            js += osc(f"#{pid}-tip", "scale", 0.35, 0.5, D, base=0.85)
        mk = (f'<div id="{pid}" style="position:absolute;left:{k["x"]}px;top:{k["y"]}px;width:{k["w"]}px;height:{k["h"]}px;transform-origin:{org}">'
              f'{opens}<img src="assets/img/cut/{o["name"]}.png" alt="" style="position:absolute;inset:0;width:100%;height:100%"/>{kids}{closes}</div>')
        if o.get("par"):
            js.append(f'tl.fromTo("#{pid}", {{scale:1}}, {{scale:{1 + o["par"]}, duration:{D:.3f}, ease:"none"}}, 0);')
        for i, m in enumerate(mots):
            prop, amp, per, *ph = m
            js += osc(f"#{pid}-m{i}", prop, amp, per, D, ph=(ph[0] if ph else 0.1 * i))
        return mk, js
    if kind == "glint":
        # a light sweep across one cut-out (masked by its own alpha), e.g. the coin
        k = PARTS[o["name"]]
        url = f'assets/img/cut/{o["name"]}.png'
        mk = (f'<div class="label" style="left:{k["x"]}px;top:{k["y"]}px;width:{k["w"]}px;height:{k["h"]}px;overflow:hidden;'
              f'-webkit-mask-image:url({url});mask-image:url({url});-webkit-mask-size:100% 100%;mask-size:100% 100%">'
              f'<div id="{pid}" style="position:absolute;top:-20%;bottom:-20%;left:0;width:45%;mix-blend-mode:screen;'
              f'background:linear-gradient(100deg, rgba(255,255,255,0) 0%, rgba(255,250,230,0.85) 50%, rgba(255,255,255,0) 100%)"></div></div>')
        js.append(f'tl.set("#{pid}", {{x:{-0.5 * k["w"]:.0f}}}, 0);')
        for t0 in o["at"]:
            js.append(f'tl.fromTo("#{pid}", {{x:{-0.5 * k["w"]:.0f}}}, {{x:{1.2 * k["w"]:.0f}, duration:{o.get("dur", 1.1)}, ease:"power2.inOut", immediateRender:false}}, {at_time(sc, t0):.3f});')
        return mk, js
    if kind == "sparks":
        # particles thrown from a point: gold specks, paper scraps or bamboo shavings
        import math
        rnd = random.Random(o["seed"])
        parts = []
        style = o.get("style", "spark")
        cols = {"spark": ["#FFE7A0", "#FFD36A", "#FFF4DC"], "paper": ["#C8261B", "#E2B04A", "#B71C1C", "#F0C75E"],
                "shaving": ["#E8D3A0", "#D9BE84", "#F2E2B8"]}[style]
        t_a, t_b = at_time(sc, o.get("from", 0.3)), min(D - 1.0, at_time(sc, o.get("to", D)))
        for i in range(o["n"]):
            q = f"{pid}-p{i}"
            c = rnd.choice(cols)
            if style == "spark":
                sz = rnd.uniform(3, 7)
                shape = f'width:{sz:.1f}px;height:{sz:.1f}px;border-radius:50%;background:{c};box-shadow:0 0 {sz*2:.0f}px {c}'
            elif style == "paper":
                w, h = rnd.uniform(8, 16), rnd.uniform(5, 10)
                shape = f'width:{w:.0f}px;height:{h:.0f}px;background:{c};clip-path:polygon(0 0,100% 20%,70% 100%)'
            else:
                w = rnd.uniform(14, 26)
                shape = f'width:{w:.0f}px;height:{w*0.55:.0f}px;border:3px solid {c};border-color:{c} transparent transparent transparent;border-radius:50%'
            parts.append(f'<div id="{q}" style="position:absolute;left:{o["x"]}px;top:{o["y"]}px;{shape};opacity:0"></div>')
            t0 = t_a + (t_b - t_a) * (i + rnd.uniform(0, 0.8)) / o["n"]
            dur = rnd.uniform(0.7, 1.2) if style == "spark" else rnd.uniform(1.0, 1.6)
            ang = rnd.uniform(*o.get("angle", (200, 340)))
            dist = rnd.uniform(*o.get("dist", (40, 120)))
            dx, dy = math.cos(math.radians(ang)) * dist, math.sin(math.radians(ang)) * dist
            g = o.get("gravity", 60 if style == "spark" else 160)
            js.append(f'tl.fromTo("#{q}", {{x:0, y:0, opacity:1, rotation:0}}, {{x:{dx:.0f}, y:{dy + g:.0f}, opacity:0, '
                      f'rotation:{rnd.uniform(-260, 260):.0f}, duration:{dur:.2f}, ease:"power1.out"}}, {t0:.3f});')
        return f'<div class="ov" data-layout-ignore>{"".join(parts)}</div>', js
    if kind == "fireflies":
        rnd = random.Random(o["seed"])
        dots = []
        for i in range(o["n"]):
            x, y = rnd.uniform(o["x0"], o["x1"]), rnd.uniform(o["y0"], o["y1"])
            r = rnd.uniform(2.2, 4)
            q = f"{pid}-f{i}"
            dots.append(f'<div id="{q}" style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{2*r:.1f}px;height:{2*r:.1f}px">'
                        f'<div id="{q}-g" style="width:100%;height:100%;border-radius:50%;background:#F4FF9A;'
                        f'box-shadow:0 0 {4*r:.0f}px 2px rgba(220,255,120,0.9);opacity:0.2"></div></div>')
            js.append(f'tl.fromTo("#{q}", {{x:0, y:0}}, {{x:{rnd.uniform(-90, 90):.0f}, y:{rnd.uniform(-70, 40):.0f}, duration:{D:.3f}, ease:"sine.inOut"}}, 0);')
            js += osc(f"#{q}-g", "opacity", 0.45, rnd.uniform(0.8, 1.8), D, ph=rnd.uniform(0, 0.7), base=0.5)
        return f'<div class="ov" data-layout-ignore>{"".join(dots)}</div>', js
    if kind == "notif":
        # small social-media style pop-ups over the phones (generic icons, no brands)
        icons = {"heart": '<path d="M12 21 C 5 15, 2 11, 5 7 C 7 4, 11 5, 12 8 C 13 5, 17 4, 19 7 C 22 11, 19 15, 12 21 Z" fill="#FF4D6D"/>',
                 "chat": '<path d="M4 5 H20 A2 2 0 0 1 22 7 V15 A2 2 0 0 1 20 17 H10 L5 21 V17 H4 A2 2 0 0 1 2 15 V7 A2 2 0 0 1 4 5 Z" fill="#3DA9FC"/>',
                 "play": '<circle cx="12" cy="12" r="10" fill="#FF3B30"/><path d="M10 8 L16 12 L10 16 Z" fill="#fff"/>',
                 "bell": '<path d="M12 3 C 8 3, 6 6, 6 10 V15 L4 17 H20 L18 15 V10 C 18 6, 16 3, 12 3 Z M10 19 A2 2 0 0 0 14 19 Z" fill="#FFB020"/>'}
        parts = []
        for i, it in enumerate(o["items"]):
            q = f"{pid}-n{i}"
            badge = (f'<div style="position:absolute;right:-8px;top:-8px;min-width:28px;height:28px;border-radius:14px;background:#FF3B30;color:#fff;'
                     f'font:700 17px Lato,sans-serif;display:flex;align-items:center;justify-content:center;padding:0 6px">{it["badge"]}</div>') if it.get("badge") else ""
            parts.append(f'<div id="{q}" style="position:absolute;left:{it["x"] - 34}px;top:{it["y"] - 34}px;width:68px;height:68px;border-radius:18px;'
                         f'background:rgba(255,255,255,0.95);box-shadow:0 6px 18px rgba(0,0,0,0.35);display:flex;align-items:center;justify-content:center;opacity:0">'
                         f'<svg width="42" height="42" viewBox="0 0 24 24">{icons[it["icon"]]}</svg>{badge}</div>')
            t0 = at_time(sc, it["at"])
            js.append(f'tl.fromTo("#{q}", {{opacity:0, scale:0.2, y:20}}, {{opacity:1, scale:1, y:0, duration:0.35, ease:"back.out(2.2)"}}, {t0:.3f});')
            js.append(f'tl.to("#{q}", {{y:-70, opacity:0, duration:1.1, ease:"power1.in"}}, {t0 + 1.3:.3f});')
        return f'<div class="ov" data-layout-ignore>{"".join(parts)}</div>', js
    if kind == "screens":
        # soft phone-screen glow on the faces
        parts = []
        for i, (x, y) in enumerate(o["pts"]):
            q = f"{pid}-g{i}"
            parts.append(f'<div id="{q}" style="position:absolute;left:{x - 60}px;top:{y - 60}px;width:120px;height:120px;border-radius:50%;'
                         f'background:radial-gradient(circle, rgba(150,210,255,0.75) 0%, rgba(120,190,255,0.25) 40%, rgba(120,190,255,0) 70%);'
                         f'mix-blend-mode:screen;opacity:0.6"></div>')
            js += osc(f"#{q}", "opacity", 0.25, 1.3 + 0.21 * i, D, ph=0.17 * i, base=0.65)
        return f'<div class="ov" data-layout-ignore>{"".join(parts)}</div>', js
    if kind == "kinetic":
        # a key phrase punched up big: letters pop / rise / tremble, then leave (or fall apart)
        t0 = at_time(sc, o["at"])
        out = at_time(sc, o["out"]) if "out" in o else D - 0.45
        style = o.get("style", "pop")
        spans, n = [], 0
        for wd in o["text"].split(" "):
            letters = "".join(f'<span id="{pid}-c{n + j}" style="display:inline-block">{esc(ch)}</span>' for j, ch in enumerate(wd))
            n += len(wd)
            spans.append(f'<span style="display:inline-block;white-space:nowrap">{letters}</span>')
        mk = (f'<div id="{pid}" class="label" style="left:{o["x"] - 900}px;top:{o["y"] - o["size"] * 0.6:.0f}px;width:1800px;text-align:center;'
              f'font-family:\'Playfair Display\',serif;font-weight:700;font-size:{o["size"]}px;letter-spacing:0.06em;color:{o.get("color", GOLD)};'
              f'text-shadow:0 3px 0 rgba(70,28,6,0.75), 0 0 6px rgba(40,15,0,0.6), 0 10px 34px rgba(30,10,0,0.8);line-height:1.1">{"&nbsp;".join(spans)}</div>')
        ids = [f"#{pid}-c{i}" for i in range(n)]
        arr = "[" + ",".join(f'"{x}"' for x in ids) + "]"
        if style == "pop":
            js.append(f'tl.fromTo({arr}, {{opacity:0, scale:0.2, y:30}}, {{opacity:1, scale:1, y:0, duration:0.45, ease:"back.out(2.4)", stagger:0.045}}, {t0:.3f});')
        elif style == "rise":
            js.append(f'tl.fromTo({arr}, {{opacity:0, y:60, filter:"blur(8px)"}}, {{opacity:1, y:0, filter:"blur(0px)", duration:0.7, ease:"power3.out", stagger:0.05}}, {t0:.3f});')
        else:  # tremble with the hum
            js.append(f'tl.fromTo({arr}, {{opacity:0}}, {{opacity:1, duration:0.25, ease:"power1.out", stagger:0.03}}, {t0:.3f});')
            js += osc(f"#{pid}", "x", 3, 0.09, out - 0.05, ph=t0 + 0.05)
        if o.get("fall"):
            rnd = random.Random(5)
            for x in ids:
                js.append(f'tl.to("{x}", {{y:{rnd.uniform(160, 320):.0f}, x:{rnd.uniform(-40, 40):.0f}, rotation:{rnd.uniform(-70, 70):.0f}, opacity:0, '
                          f'duration:{rnd.uniform(0.9, 1.4):.2f}, ease:"power2.in"}}, {out + rnd.uniform(0, 0.35):.3f});')
        else:
            js.append(f'tl.to("#{pid}", {{opacity:0, scale:1.06, duration:0.4, ease:"power1.in"}}, {out:.3f});')
        return mk, js
    if kind == "kite_live":
        # the kite cut out of this very picture, flying on its own layer over the clean plate
        k = KITES[o["name"]]
        px, py = o.get("pivot", (0.5, 0.45))
        org = f"{px*100:.0f}% {py*100:.0f}%"
        mk = (f'<div id="{pid}" style="position:absolute;left:{k["x"]}px;top:{k["y"]}px;width:{k["w"]}px;height:{k["h"]}px;transform-origin:{org}">'
              f'<div id="{pid}-m" style="position:absolute;inset:0;transform-origin:{org}">'
              f'<img id="{pid}-k" src="assets/img/cut/{o["name"]}_kite_crop.png" alt="" '
              f'style="position:absolute;inset:0;width:100%;height:100%;transform-origin:{org}"/></div></div>')
        par = o.get("par", 0.0)
        if par or o.get("rise"):
            dy, rd = o.get("rise", (0, 1))
            js.append(f'tl.fromTo("#{pid}", {{scale:{1 + par}, y:{dy}}}, {{scale:1, y:0, duration:{rd if dy else D:.2f}, ease:"power2.out"}}, 0);')
        js += osc(f"#{pid}-k", "rotation", o.get("sway", 3), o.get("ps", 2.6), D)
        js += osc(f"#{pid}-m", "y", o.get("bob", 12), o.get("pb", 3.4), D, ph=0.4)
        js += osc(f"#{pid}-m", "x", o.get("drift", 14), o.get("pd", 4.6), D, ph=0.9)
        return mk, js
    if kind == "kites_far":
        # distant kites: small sprites with haze; optional rise from the horizon
        parts = []
        for i, it in enumerate(o["items"]):
            sw, sh = FAR[it["sp"]]
            w = it["w"]
            h = w * sh / sw
            tint = {"sepia": "sepia(1) saturate(0.7) brightness(0.95)", "sil": "brightness(0)",
                    None: "saturate(0.8) brightness(1.04) contrast(0.9)"}[it.get("tint")]
            blur = it.get("blur", 0.6 if w < 120 else 0.3)
            flip = "scaleX(-1)" if it.get("flip") else "none"
            q = f"{pid}-{i}"
            parts.append(
                f'<div id="{q}" style="position:absolute;left:{it["x"] - w/2:.0f}px;top:{it["y"] - h/2:.0f}px;width:{w}px;height:{h:.0f}px;opacity:0">'
                f'<div id="{q}-m" style="position:absolute;inset:0">'
                f'<svg width="{w*4}" height="{w*6}" viewBox="0 0 {w*4} {w*6}" style="position:absolute;left:{w*0.45:.0f}px;top:{h*0.62:.0f}px;overflow:visible">'
                f'<path d="M 0 0 Q {-w*0.5:.0f} {w*2.4:.0f} {-w*1.6*(1 if not it.get("flip") else -1):.0f} {w*6:.0f}" fill="none" stroke="rgba(255,240,210,{0.35 if it.get("tint") != "sil" else 0.5})" stroke-width="{max(0.8, w/110):.1f}"/></svg>'
                f'<img id="{q}-k" src="assets/img/cut/far_{it["sp"]}.png" alt="" style="position:absolute;inset:0;width:100%;height:100%;'
                f'filter:{tint} blur({blur}px);transform:{flip}"/></div></div>')
            t0 = at_time(sc, it.get("at", 0.0)) + it.get("off", 0.0)
            rise = it.get("rise", 0)
            op = it.get("op", 0.92)
            js.append(f'tl.fromTo("#{q}", {{opacity:0, y:{rise}}}, {{opacity:{op}, y:0, duration:{it.get("rd", 1.2 if not rise else 2.4)}, ease:"power2.out"}}, {t0:.3f});')
            js.append(f'tl.fromTo("#{q}-m", {{x:0}}, {{x:{it.get("dx", 30)}, duration:{D:.3f}, ease:"none"}}, 0);')
            js += osc(f"#{q}-k", "rotation", it.get("sway", 5), it.get("ps", 2.0 + 0.37 * i), D, ph=0.21 * i)
            if it.get("fall"):   # a kite losing the wind: drifts down and away
                js.append(f'tl.to("#{q}", {{y:{it["fall"]}, opacity:0, duration:{it.get("fd", 3)}, ease:"power1.in"}}, {at_time(sc, it["fall_at"]):.3f});')
        return f'<div class="ov" data-layout-ignore>{"".join(parts)}</div>', js
    if kind == "birds":
        rnd = random.Random(o["seed"])
        parts = []
        t0 = at_time(sc, o.get("at", 0.0))
        for i in range(o["n"]):
            q = f"{pid}-b{i}"
            sz = o.get("size", 26) * rnd.uniform(0.7, 1.2)
            ox, oy = rnd.uniform(-160, 160), rnd.uniform(-70, 70)
            parts.append(f'<div id="{q}" style="position:absolute;left:{o["x0"] + ox:.0f}px;top:{o["y0"] + oy:.0f}px;width:{sz:.0f}px;height:{sz/2:.0f}px">'
                         f'<svg id="{q}-w" width="{sz:.0f}" height="{sz/2:.0f}" viewBox="-20 -10 40 20" style="overflow:visible">'
                         f'<path d="M -19 -1 Q -10 -10 0 2 Q 10 -10 19 -1" fill="none" stroke="{o.get("color", "rgba(40,28,20,0.8)")}" '
                         f'stroke-width="2.6" stroke-linecap="round"/></svg></div>')
            dur = o["dur"] * rnd.uniform(0.9, 1.1)
            js.append(f'tl.fromTo("#{q}", {{x:0, y:0}}, {{x:{o["x1"] - o["x0"]:.0f}, y:{o["y1"] - o["y0"] + rnd.uniform(-40, 40):.0f}, '
                      f'duration:{min(dur, D - t0):.2f}, ease:"none"}}, {t0:.2f});')
            js += osc(f"#{q}-w", "scaleY", 0.75, rnd.uniform(0.32, 0.46), D, ph=t0 + rnd.uniform(0, 0.2), base=0.25)
        return f'<div class="ov" data-layout-ignore>{"".join(parts)}</div>', js
    if kind == "wind":
        rnd = random.Random(o["seed"])
        paths = []
        for i in range(o["n"]):
            y = rnd.uniform(o["y0"], o["y1"])
            x = rnd.uniform(-200, 600)
            L = rnd.uniform(700, 1200)
            d = f"M {x:.0f} {y:.0f} C {x + L*0.3:.0f} {y - 40:.0f}, {x + L*0.6:.0f} {y + 40:.0f}, {x + L:.0f} {y - 20:.0f}"
            paths.append(f'<path id="{pid}-w{i}" d="{d}" fill="none" stroke="rgba(255,250,232,0.85)" stroke-width="{rnd.uniform(3, 5):.1f}" style="filter:drop-shadow(0 0 4px rgba(255,255,255,0.6))" '
                         f'stroke-linecap="round" pathLength="100" stroke-dasharray="30 140" stroke-dashoffset="30"/>')
            st = at_time(sc, o.get("at", 0.0)) + i * o.get("gap", 0.45)
            if st < D - 1.2:
                js.append(f'tl.fromTo("#{pid}-w{i}", {{strokeDashoffset:30}}, {{strokeDashoffset:-100, duration:1.3, ease:"power1.inOut"}}, {st:.2f});')
        mk = f'<svg class="ov" width="{W}" height="{H}" viewBox="0 0 {W} {H}" data-layout-ignore>{"".join(paths)}</svg>'
        return mk, js
    if kind == "stars":
        rnd = random.Random(o["seed"])
        dots = []
        for i in range(o["n"]):
            x, y = rnd.uniform(o["x0"], o["x1"]), rnd.uniform(o["y0"], o["y1"])
            r = rnd.uniform(1.2, 2.6)
            if "avoid" in o and (x - o["avoid"][0]) ** 2 + (y - o["avoid"][1]) ** 2 < o["avoid"][2] ** 2:
                continue
            dots.append(f'<div id="{pid}-s{i}" style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{2*r:.1f}px;height:{2*r:.1f}px;'
                        f'border-radius:50%;background:#FFF4DC;box-shadow:0 0 {3*r:.0f}px rgba(255,236,190,0.9);opacity:0.3"></div>')
            js += osc(f"#{pid}-s{i}", "opacity", 0.35, rnd.uniform(0.9, 2.2), D, ph=rnd.uniform(0, 0.8), base=0.5)
        return f'<div class="ov" data-layout-ignore>{"".join(dots)}</div>', js
    if kind == "shake":
        # the picture trembles with the kite's hum
        rnd = random.Random(o.get("seed", 1))
        t0 = at_time(sc, o["at"])
        t, a = t0, o["amp"]
        while t < t0 + o["dur"]:
            k = 1 - (t - t0) / o["dur"]
            js.append(f'tl.to("#{sc["id"]}-shk", {{x:{rnd.uniform(-a, a) * k:.1f}, y:{rnd.uniform(-a, a) * k:.1f}, duration:0.045, ease:"none"}}, {t:.3f});')
            t += 0.045
        js.append(f'tl.to("#{sc["id"]}-shk", {{x:0, y:0, duration:0.1, ease:"power1.out"}}, {t:.3f});')
        return "", js
    if kind == "cover":
        # assignment cover: logo strip, course, title, group + lecturer plaque
        t0 = o.get("at", 0.2)
        logos = [("ukm", None), ("logo/tekad57.png", 74), ("logo/citra.png", 84), ("logo/sdg.png", 74), ("logo/sdg4.png", 92)]
        ukm = (f'<div id="{pid}-lg0" style="display:flex;align-items:center;gap:14px">'
               f'<img src="assets/img/logo/ukm_crest.png" style="height:100px" alt=""/>'
               f'<div style="font-family:\'Times New Roman\',\'Liberation Serif\',serif;color:#1a1a1a;line-height:1.0">'
               f'<div style="font-size:27px;letter-spacing:0.02em"><span style="font-size:36px">U</span>NIVERSITI</div>'
               f'<div style="font-size:27px;letter-spacing:0.02em"><span style="font-size:36px">K</span>EBANGSAAN</div>'
               f'<div style="font-size:27px;letter-spacing:0.02em"><span style="font-size:36px">M</span>ALAYSIA</div>'
               f'<div style="font-size:17px;font-style:italic;margin-top:4px;color:#333">The National University of Malaysia</div>'
               f'</div></div>')
        strip = ukm + "".join(
            f'<div style="width:2px;height:70px;background:rgba(80,50,20,0.25)"></div>'
            f'<img id="{pid}-lg{i}" src="assets/img/{src}" style="height:{h}px" alt=""/>'
            for i, (src, h) in enumerate(logos) if src != "ukm")
        names = [("NUR AMEERA NADIA BINTI MOHD ALI", "A201675"),
                 ("NUR AINA SAFIA BINTI JELATULAH", "A200966"),
                 ("MEI LISYA A/P MALITOU", "A202446")]
        rows = "".join(
            f'<div id="{pid}-n{i}" style="display:flex;justify-content:space-between;gap:30px;margin:5px 0">'
            f'<span>{esc(n)}</span><span style="font-weight:400;letter-spacing:0.06em">{m}</span></div>'
            for i, (n, m) in enumerate(names))
        grad = "linear-gradient(180deg,#FFF0B8 0%,#F2C55C 45%,#C98A1E 100%)"
        title_css = (f"font-family:'Playfair Display',serif;font-weight:800;background:{grad};"
                     f"-webkit-background-clip:text;background-clip:text;color:transparent;"
                     f"filter:drop-shadow(0 3px 0 rgba(70,28,6,0.9)) drop-shadow(0 10px 22px rgba(20,8,0,0.7));line-height:1.04")
        wau = "".join(f'<span id="{pid}-w{i}" style="display:inline-block">{c if c != " " else "&nbsp;"}</span>'
                      for i, c in enumerate("WAU BULAN"))
        mk = f"""
<div class="ov" style="background:linear-gradient(90deg, rgba(24,10,3,0.72) 0%, rgba(24,10,3,0.5) 38%, rgba(24,10,3,0) 62%)"></div>
<div class="ov" style="background:linear-gradient(180deg, rgba(24,10,3,0.35) 0%, rgba(24,10,3,0) 22%)"></div>
<div id="{pid}-strip" style="position:absolute;left:50%;top:30px;transform:translateX(-50%);display:flex;align-items:center;gap:30px;
     padding:14px 40px;background:rgba(255,252,244,0.93);border-radius:22px;border:2px solid rgba(226,176,74,0.9);
     box-shadow:0 12px 34px rgba(0,0,0,0.35);white-space:nowrap">{strip}</div>
<div style="position:absolute;left:90px;top:228px;width:1060px">
  <div id="{pid}-k" style="font-family:'Lato',sans-serif;font-weight:700;font-size:28px;letter-spacing:0.24em;color:{CREAM};
       text-shadow:0 2px 10px rgba(0,0,0,0.8)">LMCR1212 &nbsp;·&nbsp; SASTERA SIBER</div>
  <div id="{pid}-t1" style="{title_css};font-size:74px;margin-top:10px">PROJEK VIDEO KREATIF:</div>
  <div id="{pid}-t2" style="{title_css};font-size:74px">WARISAN <span style="font-weight:400">×</span> AI</div>
  <svg width="620" height="40" viewBox="0 0 620 40" style="display:block;margin:12px 0 4px;overflow:visible">
    <line id="{pid}-l1" x1="0" y1="20" x2="280" y2="20" stroke="{GOLD}" stroke-width="2.5" stroke-linecap="round"/>
    <path id="{pid}-m" d="M 312 4 A 17 17 0 1 0 312 36 A 13 13 0 1 1 312 4 Z" fill="{GOLD}"/>
    <line id="{pid}-l2" x1="340" y1="20" x2="620" y2="20" stroke="{GOLD}" stroke-width="2.5" stroke-linecap="round"/>
  </svg>
  <div id="{pid}-wb" style="font-family:'Playfair Display',serif;font-weight:700;font-size:112px;letter-spacing:0.1em;color:{CREAM};
       text-shadow:0 3px 0 rgba(70,28,6,0.85), 0 10px 34px rgba(20,8,0,0.85);line-height:1.0">{wau}</div>
  <div id="{pid}-sub" style="font-family:'Playfair Display',serif;font-style:italic;font-size:44px;color:{GOLD};margin-top:8px;
       text-shadow:0 3px 16px rgba(0,0,0,0.85)">Bulan Sabit di Langit Kelantan</div>
</div>
<div id="{pid}-pl" style="position:absolute;left:90px;top:742px;width:880px;padding:18px 34px 20px;border-radius:18px;
     background:linear-gradient(180deg,#FBE7A8 0%,#E9C46A 55%,#C9962E 100%);border:3px solid #7A4A12;
     box-shadow:inset 0 0 0 5px rgba(255,244,210,0.55), 0 14px 34px rgba(0,0,0,0.5);
     font-family:'Lato',sans-serif;font-weight:700;font-size:27px;color:#3A1E06">
  <div style="font-size:22px;letter-spacing:0.2em;color:#6B3A0C;margin-bottom:6px">DISEDIAKAN OLEH:</div>
  {rows}
  <div id="{pid}-lec" style="border-top:2px solid rgba(122,74,18,0.45);margin-top:12px;padding-top:10px;font-size:25px">
    <span style="font-size:22px;letter-spacing:0.2em;color:#6B3A0C">PENSYARAH: </span>PROF. MADYA DR. AFIFUDDIN HUSAIRI BIN HUSSAIN</div>
</div>"""
        js += [
            f'tl.fromTo("#{pid}-strip", {{opacity:0, y:-50}}, {{opacity:1, y:0, duration:0.8, ease:"power3.out"}}, {t0});',
            f'tl.fromTo("#{pid}-strip img, #{pid}-lg0", {{opacity:0, scale:0.6}}, {{opacity:1, scale:1, duration:0.5, stagger:0.09, ease:"back.out(2)"}}, {t0 + 0.3});',
            f'tl.fromTo("#{pid}-k", {{opacity:0, x:-30}}, {{opacity:1, x:0, duration:0.6, ease:"power2.out"}}, {t0 + 0.5});',
            f'tl.fromTo("#{pid}-t1", {{opacity:0, y:40, filter:"blur(8px)"}}, {{opacity:1, y:0, filter:"blur(0px)", duration:0.8, ease:"power3.out"}}, {t0 + 0.7});',
            f'tl.fromTo("#{pid}-t2", {{opacity:0, y:40, filter:"blur(8px)"}}, {{opacity:1, y:0, filter:"blur(0px)", duration:0.8, ease:"power3.out"}}, {t0 + 0.9});',
            f'tl.fromTo("#{pid}-l1", {{attr:{{x2:0}}}}, {{attr:{{x2:280}}, duration:0.7, ease:"power2.out"}}, {t0 + 1.3});',
            f'tl.fromTo("#{pid}-l2", {{attr:{{x1:620}}}}, {{attr:{{x1:340}}, duration:0.7, ease:"power2.out"}}, {t0 + 1.3});',
            f'tl.fromTo("#{pid}-m", {{opacity:0, rotation:-90, scale:0.3, transformOrigin:"50% 50%"}}, {{opacity:1, rotation:0, scale:1, duration:0.7, ease:"back.out(2)"}}, {t0 + 1.3});',
            f'tl.fromTo("#{pid}-wb span", {{opacity:0, y:60, scale:0.5}}, {{opacity:1, y:0, scale:1, duration:0.55, stagger:0.06, ease:"back.out(2.2)"}}, {t0 + 1.5});',
            f'tl.fromTo("#{pid}-sub", {{opacity:0, y:16}}, {{opacity:1, y:0, duration:0.7, ease:"power2.out"}}, {t0 + 2.1});',
            f'tl.fromTo("#{pid}-pl", {{opacity:0, y:70}}, {{opacity:1, y:0, duration:0.8, ease:"power3.out"}}, {t0 + 2.3});',
            f'tl.fromTo("#{pid}-pl > div:not(:first-child)", {{opacity:0, x:-20}}, {{opacity:1, x:0, duration:0.45, stagger:0.15, ease:"power2.out"}}, {t0 + 2.6});',
        ]
        return mk, js
    raise ValueError(kind)


def write_scene(sc):
    sid = sc["id"]
    D = sc["dur"]
    sf, st, ox, oy, xf, xt, yf, yt = sc["cam"]
    overlays, js = [], []
    for k, (kind, o) in enumerate(sc["ov"]):
        mk, j = render_overlay(sc, k, kind, o, None)
        # map labels ride with the camera; everything else sits on top of it
        overlays.append((kind in ("maplabel", "arc", "crescent", "rings", "dust", "glow", "kite_live", "kites_far",
                                  "birds", "wind", "stars", "part", "glint", "sparks", "fireflies",
                                  "notif", "screens"), mk))
        js += j
    in_cam = "".join(m for c, m in overlays if c)
    on_top = "".join(m for c, m in overlays if not c)
    kind, xs = sc["xin"]
    fx_js = []
    if kind in ("fade", "x"):
        fx_js.append(f'tl.fromTo("#{sid}-fx", {{opacity:0}}, {{opacity:1, duration:{xs}, ease:"power1.inOut"}}, 0);')
    if kind == "whip":
        fx_js.append(f'tl.fromTo("#{sid}-fx", {{opacity:0, x:420, filter:"blur(22px)"}}, '
                     f'{{opacity:1, x:0, filter:"blur(0px)", duration:{xs}, ease:"power3.out"}}, 0);')
    if sc["fout"]:
        fx_js.append(f'tl.to("#{sid}-fx", {{opacity:0, duration:{sc["fout"]}, ease:"power1.in"}}, {D - sc["fout"]:.3f});')
    img_cls = "plate square" if sc["img_style"] == "square" else "plate"
    doc = f"""<template>
  <style>{SCENE_CSS}</style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}" data-layout-allow-overflow data-layout-allow-overlap>
    <div id="{sid}-fx" class="fx">
     <div id="{sid}-shk" class="cam">
      <div id="{sid}-cam" class="cam">
        <img id="{sid}-img" class="{img_cls}" src="assets/img/{sc['plate'] or sc['img'] + '.jpg'}" alt="" />
        {in_cam}
      </div>
     </div>
      {on_top}
    </div>
  </div>
  <script>
    // {sc['note']}
    const tl = gsap.timeline({{ paused: true }});
    tl.fromTo("#{sid}-cam", {{scale:{sf}, x:{xf}, y:{yf}, transformOrigin:"{ox}px {oy}px"}},
              {{scale:{st}, x:{xt}, y:{yt}, duration:{D:.3f}, ease:"{sc['ease']}"}}, 0);
    {chr(10).join('    ' + l for l in fx_js).strip()}
    {chr(10).join('    ' + l for l in js).strip()}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""
    (COMP / f"{sid}.html").write_text(doc, encoding="utf-8")


for sc in S:
    write_scene(sc)

# ----------------------------------------------------------------------------
# 5. Captions (one composition, phrase groups of <=6 words)
# ----------------------------------------------------------------------------
groups = []
for sc in S:
    if not sc["vo"]:
        continue
    words = WORDS[sc["vo"]]
    # 1) phrases: break at punctuation or a real pause
    phrases, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if nxt is None or re.search(r"[.,!?…]$", w["text"]) or (nxt["s"] - w["e"] > 0.25):
            phrases.append(cur)
            cur = []
    # 2) merge a lone word into its neighbour; 3) split long phrases into balanced chunks of <=6
    merged = []
    for p in phrases:
        if merged and (len(p) == 1 or len(merged[-1]) == 1) and len(merged[-1]) + len(p) <= 7:
            merged[-1] = merged[-1] + p
        else:
            merged.append(p)
    KEEP = {("tok", "wan"), ("wau", "bulan"), ("awan", "larat"), ("pucuk", "rebung"), ("tukang", "wau"),
            ("jala", "budi"), ("wau", "jala"), ("wau", "burung"), ("lima", "puluh"), ("puluh", "sen"),
            ("tiga", "setengah"), ("setengah", "meter"), ("warisan", "kebangsaan")}
    for p in merged:
        n = -(-len(p) // 6)
        size = -(-len(p) // n)
        cuts_at = []
        for j in range(size, len(p), size):
            c = j
            for d in (0, -1, 1, -2, 2):
                k = j + d
                if 0 < k < len(p) and (norm(p[k - 1]["text"]), norm(p[k]["text"])) not in KEEP:
                    c = k
                    break
            cuts_at.append(c)
        bounds = [0] + cuts_at + [len(p)]
        for j0, j1 in zip(bounds, bounds[1:]):
            cur = p[j0:j1]
            s = sc["vo_start"] + cur[0]["s"] - 0.08
            e = sc["vo_start"] + cur[-1]["e"] + 0.18
            groups.append({"text": " ".join(x["text"] for x in cur), "s": round(s, 3), "e": round(e, 3)})
# no overlap between consecutive groups
for a, b in zip(groups, groups[1:]):
    if a["e"] > b["s"] - 0.02:
        a["e"] = round(b["s"] - 0.02, 3)

cap_items = "".join(
    f'<div id="cap{i}" class="capg"><span class="capt">{esc(g["text"])}</span></div>' for i, g in enumerate(groups))
cap_js = []
for i, g in enumerate(groups):
    cap_js.append(f'tl.fromTo("#cap{i}", {{opacity:0, visibility:"visible"}}, {{opacity:1, duration:0.12, ease:"power1.out"}}, {g["s"]:.3f});')
    cap_js.append(f'tl.to("#cap{i}", {{opacity:0, duration:0.12, ease:"power2.in"}}, {g["e"]-0.12:.3f});')
    cap_js.append(f'tl.set("#cap{i}", {{opacity:0, visibility:"hidden"}}, {g["e"]:.3f});')
(COMP / "captions.html").write_text(f"""<template>
  <style>
    #root {{ position:absolute; inset:0; pointer-events:none; }}
    .capg {{ position:absolute; left:0; right:0; bottom:92px; text-align:center; opacity:0; visibility:hidden; overflow:visible; }}
    .capt {{ display:inline-block; font-family:'Lato',sans-serif; font-weight:700; font-size:44px; line-height:1.25;
             color:{CREAM}; background:rgba(12,6,3,0.42); border-radius:10px; padding:6px 22px 9px;
             text-shadow:0 2px 6px rgba(0,0,0,0.85); max-width:1500px; }}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}" data-layout-allow-caption-zone>
    {cap_items}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + l for l in cap_js).strip()}
    window.__timelines["captions"] = tl;
  </script>
</template>
""", encoding="utf-8")

# ----------------------------------------------------------------------------
# 6. Audio plan  (volume: 1 = 0 dB; VO measured -17.4 LUFS)
# ----------------------------------------------------------------------------
def sc_by(id):
    return next(s for s in S if s["id"] == id)


audio = []   # (id, src, start, dur, vol, fade_in, fade_out, media_start, lane)
for sc in S:
    if sc["vo"]:
        audio.append((f"vo-{sc['vo']}", f"assets/vo/{sc['vo']}.wav", sc["vo_start"], cuts[sc["vo"]]["duration"], 1.0, 0, 0, 0, 1))


def bed(id, src, a, b, vol, fi=0.8, fo=0.8, ms=0.0):
    audio.append((id, src, round(a, 3), round(b - a, 3), vol, fi, fo, ms, 2))


def fx(id, src, t, dur, vol, lane=3):
    audio.append((id, src, round(t, 3), dur, vol, 0, 0.15, 0, lane))


def S0(id): return sc_by(id)["start"]
def S1(id): s = sc_by(id); return s["start"] + s["dur"]
def T(id, a): s = sc_by(id); return s["start"] + at_time(s, a)


HUM, PADDY, CRICK = "assets/sfx/kite_hum_bed.mp3", "assets/sfx/paddy_morning_bed.mp3", "assets/sfx/night_crickets_bed.mp3"
# Hook: the hum rises out of black, swells in the beat before "Ia menyanyi", then cuts dead on the empty sky.
bed("hum-hook", HUM, 0.0, S1("s00"), 0.11, fi=0.9, fo=0.05)
bed("hum-hook-swell", HUM, T("s00", ("h1", "Ia")) - 0.7, S1("s00"), 0.12, fi=0.6, fo=0.05, ms=20)
bed("wind-hook", PADDY, S0("s01"), S1("s01"), 0.05, fi=0.3, fo=0.6, ms=30)
# Morning village
bed("amb-morning-1", PADDY, S0("s02"), S1("s02") + 0.3, 0.09, fi=0.9, fo=0.6)
fx("sfx-cloth", "assets/sfx/cloth_creak.mp3", S0("s03") + 0.6, 3.03, 0.35)
fx("sfx-reveal", "assets/sfx/sparkle.mp3", S0("s04") + 0.95, 1.8, 0.09)
fx("sfx-cloth2", "assets/sfx/cloth_creak.mp3", S0("s04"), 1.2, 0.28)
# Title: hum at -12 dB under the title
bed("hum-title", HUM, S0("s05"), S1("s05"), 0.15, fi=0.8, fo=0.5, ms=5)
fx("sfx-title", "assets/sfx/whoosh-cinematic.mp3", S0("s05") + 0.6, 3.0, 0.16)
bed("amb-sepia", PADDY, S0("s06"), S1("s06"), 0.08, fi=0.5, fo=0.6, ms=40)
for i, (lid, w) in enumerate([("k06", "Burung"), ("k06", "Jala"), ("k06", "Bulan")]):
    fx(f"sfx-pop{i}", "assets/sfx/pop.mp3", T("s07", (lid, w)) + 0.03, 0.72, 0.3 if i < 2 else 0.4)
fx("sfx-coin", "assets/sfx/coin_ting.mp3", S0("s09") + 0.05, 3.03, 0.5)
for sid in ("s10", "s11", "s12", "s13"):
    fx(f"sfx-whip-{sid}", "assets/sfx/whoosh-short.mp3", S0(sid) - 0.05, 0.57, 0.2)
fx("sfx-bamboo1", "assets/sfx/bamboo_shave.mp3", S0("s10") + 0.3, 2.04, 0.26)
fx("sfx-bamboo2", "assets/sfx/bamboo_shave.mp3", S0("s10") + 4.6, 2.04, 0.2)
fx("sfx-measure", "assets/sfx/whoosh-short.mp3", T("s12", ("k11", "tiga")) - 0.02, 0.57, 0.22)
fx("sfx-measure-pop", "assets/sfx/pop.mp3", T("s12", ("k11", "tiga")) + 0.4, 0.72, 0.35)
# Klip 13: hum at -12 dB
bed("hum-k13", HUM, S0("s14"), S1("s14"), 0.15, fi=0.4, fo=0.5, ms=12)
bed("amb-festival", PADDY, S0("s15"), S1("s15"), 0.07, fi=0.5, fo=0.8, ms=50)
fx("sfx-beach", "assets/sfx/beach_festival.mp3", S0("s15") + 0.2, 1.04, 0.1)
bed("hum-festival", HUM, S0("s15"), S1("s15"), 0.05, fi=0.8, fo=0.8, ms=33)
bed("amb-empty", PADDY, S0("s16"), S1("s16"), 0.05, fi=0.8, fo=0.8, ms=60)
bed("amb-night", CRICK, S0("s17"), S1("s17"), 0.3, fi=0.8, fo=0.8)
bed("amb-morning-2", PADDY, S0("s18"), S1("s21"), 0.09, fi=0.8, fo=1.0, ms=5)
fx("sfx-release", "assets/sfx/whoosh.mp3", S0("s19") + 0.25, 0.57, 0.22)
fx("sfx-riser", "assets/sfx/riser.mp3", S1("s19") - 2.4, 2.4, 0.12)
fx("sfx-impact", "assets/sfx/impact-bass-1.mp3", S0("s20"), 2.12, 0.14)
# Klip 19: hum at -12 dB, swelling with the climax; then distant under Klip 20
bed("hum-k19", HUM, S0("s20"), S1("s20"), 0.17, fi=0.3, fo=0.8, ms=40)
bed("hum-k20", HUM, S0("s21"), S1("s21"), 0.05, fi=0.6, fo=0.8, ms=52)
fx("sfx-kin-sing", "assets/sfx/sparkle.mp3", T("s00", ("h1", "menyanyi")), 1.8, 0.1)
fx("sfx-kin-echo", "assets/sfx/whoosh-cinematic.mp3", T("s20", ("k19", "bergema")) - 0.3, 3.0, 0.12)
fx("sfx-notif", "assets/sfx/pop.mp3", S0("s16") + 0.5, 0.72, 0.18)
fx("sfx-notif2", "assets/sfx/pop.mp3", S0("s16") + 1.9, 0.72, 0.15)
fx("sfx-kids", "assets/sfx/kids_laugh.mp3", S0("s22") + 1.0, 1.04, 0.13)
# Closing: the hum returns and fades out with the moon
bed("hum-close", HUM, S0("s23"), S1("s23") + 0.5, 0.12, fi=1.0, fo=3.0, ms=25)

# Gongs mark the three structural beats: title lands, climax, closing line.
GONG = "assets/sfx/gong.mp3"
fx("gong-cover", GONG, S0("cover") + 0.3, 5.0, 0.42)
fx("sfx-cover", "assets/sfx/whoosh-cinematic.mp3", S0("cover") + 1.4, 3.0, 0.12)
fx("gong-title", GONG, S0("s05") + 1.0, 5.0, 0.5)
fx("gong-climax", GONG, S0("s20"), 5.0, 0.42)
fx("gong-close", GONG, S0("s23") + 1.2, 5.0, 0.5)

# Music: three loudness-matched beds (-20 LUFS each), placed by mood, ducked under every VO line.
VO_WIN = sorted((sc["vo_start"], sc["vo_start"] + cuts[sc["vo"]]["duration"]) for sc in S if sc["vo"])
WINS = []
for va, vb in VO_WIN:                       # lines closer than 1.8 s stay under one duck
    if WINS and va - WINS[-1][1] < 1.8:
        WINS[-1][1] = vb
    else:
        WINS.append([va, vb])
AUTO = {}


def music(id, src, a, b, up, duck, fi, fo, ms=0.0, pre=None):
    """Bed from a to b. `up` between lines, `duck` under the voice, `pre`=(until, level) for a no-voice intro."""
    def outside(t):
        return pre[1] if pre and t < pre[0] else up
    inwin = lambda t: any(wa - 0.4 <= t <= wb + 0.6 for wa, wb in WINS)
    pts = [(0.0, duck if inwin(a) else outside(a))]
    if pre and a < pre[0] < b:
        pts += [(pre[0] - a - 0.8, pre[1]), (pre[0] - a, up)]
    for wa, wb in WINS:
        if wb + 0.6 < a or wa - 0.4 > b:
            continue
        pts += [(wa - a - 0.4, outside(wa - 0.4)), (wa - a, duck), (wb - a, duck), (wb - a + 0.6, outside(wb + 0.6))]
    d = b - a
    pts = sorted((round(min(max(t, 0.0), d), 3), round(v, 3)) for t, v in pts)
    clean = []
    for t, v in pts:
        if clean and t <= clean[-1][0]:
            if t == clean[-1][0] and clean[-1][0] > 0:
                clean[-1] = (t, v)
            continue
        clean.append((t, v))
    AUTO[id] = {"version": 1, "lanes": [{"target": "volume", "points": [{"t": t, "v": v} for t, v in clean]}]}
    audio.append((id, src, round(a, 3), round(d, 3), 1.0, fi, fo, ms, 4))


LOFI, CALM, FEST = "assets/music/lofi_gamelan_bed.mp3", "assets/music/calm_gamelan_bed.mp3", "assets/music/festive_bed.mp3"
music("mus-cover", CALM, S0("cover"), S0("s00") + 0.9, up=0.6, duck=0.2, fi=1.0, fo=0.9, ms=8)
music("mus-calm-a", CALM, S0("s02") - 0.6, S0("s05") + 0.6, up=0.38, duck=0.2, fi=2.5, fo=0.8)
music("mus-lofi", LOFI, S0("s05"), S0("s14") + 1.0, up=0.36, duck=0.2, fi=0.3, fo=1.4, pre=(S1("s05"), 0.75))
music("mus-fest-a", FEST, S0("s15"), S0("s16") + 0.8, up=0.5, duck=0.24, fi=0.5, fo=0.9)
music("mus-calm-b", CALM, S0("s16"), S0("s20") + 0.3, up=0.36, duck=0.2, fi=1.2, fo=1.0, ms=31)
music("mus-fest-b", FEST, S0("s20"), S1("s22") + 0.6, up=0.62, duck=0.25, fi=0.05, fo=1.8, ms=12)
music("mus-calm-c", CALM, S0("s23") - 0.4, TOTAL, up=0.75, duck=0.75, fi=1.6, fo=4.0, ms=64)

# ----------------------------------------------------------------------------
# 6b. Craft steps tracker (s10–s13) + registry overlays (light leaks, climax flash)
# ----------------------------------------------------------------------------
STEPS = [("s10", "Meraut buluh"), ("s11", "Menebuk motif"), ("s12", "Menampal kertas"), ("s13", "Memasang busur")]
st0 = S0("s10") + 0.2
st_dur = round(S1("s13") - st0 - 0.05, 3)
dots = "".join(f'<div id="st-d{i}" class="sd">{i + 1}</div>' for i in range(4))
labels = "".join(f'<div id="st-l{i}" class="sl">{esc(t)}</div>' for i, (_, t) in enumerate(STEPS))
st_js = ['tl.fromTo("#st-card", {opacity:0, y:-14}, {opacity:1, y:0, duration:0.5, ease:"expo.out"}, 0);']
for i, (sid, _) in enumerate(STEPS):
    t = max(0.15, S0(sid) - st0)
    st_js.append(f'tl.fromTo("#st-d{i}", {{backgroundColor:"rgba(255,244,220,0.12)", color:"#FFF4DC", scale:1}}, '
                 f'{{backgroundColor:"{GOLD}", color:"{INK}", scale:1.18, duration:0.25, ease:"back.out(2)"}}, {t:.3f});')
    st_js.append(f'tl.to("#st-d{i}", {{scale:1, duration:0.2, ease:"power1.out"}}, {t + 0.25:.3f});')
    st_js.append(f'tl.fromTo("#st-l{i}", {{opacity:0, x:12}}, {{opacity:1, x:0, duration:0.35, ease:"power2.out"}}, {t + 0.05:.3f});')
    if i < 3:
        nt = S0(STEPS[i + 1][0]) - st0
        st_js.append(f'tl.to("#st-l{i}", {{opacity:0, duration:0.15, ease:"power1.in"}}, {nt - 0.15:.3f});')
st_js.append(f'tl.to("#st-card", {{opacity:0, duration:0.3, ease:"power1.in"}}, {st_dur - 0.35:.3f});')
(COMP / "steps.html").write_text(f"""<template>
  <style>
    #root {{ position:absolute; inset:0; pointer-events:none; }}
    #st-card {{ position:absolute; right:110px; top:96px; width:430px; background:rgba(20,10,6,0.62);
               border:1.5px solid rgba(226,176,74,0.85); border-radius:10px; padding:14px 22px 16px;
               box-shadow:0 10px 30px rgba(0,0,0,0.35); opacity:0; }}
    .kk {{ font-family:'Lato',sans-serif; font-weight:700; letter-spacing:0.18em; font-size:28px; color:{GOLD}; }}
    .row {{ display:flex; align-items:center; gap:14px; margin-top:12px; }}
    .sd {{ width:44px; height:44px; border-radius:50%; display:flex; align-items:center; justify-content:center;
          font-family:'Lato',sans-serif; font-weight:700; font-size:26px; color:{CREAM};
          background:rgba(255,244,220,0.12); border:1.5px solid rgba(226,176,74,0.7); }}
    .lab {{ position:relative; height:46px; margin-top:10px; }}
    .sl {{ position:absolute; left:0; top:0; font-family:'Playfair Display',serif; font-style:italic; font-size:36px;
          color:{CREAM}; opacity:0; white-space:nowrap; text-shadow:0 3px 12px rgba(0,0,0,0.7); }}
  </style>
  <div id="root" data-composition-id="steps" data-width="{W}" data-height="{H}">
    <div id="st-card"><div class="kk">SENI PEMBUATAN</div><div class="row">{dots}</div><div class="lab">{labels}</div></div>
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10).join('    ' + l for l in st_js).strip()}
    window.__timelines["steps"] = tl;
  </script>
</template>
""", encoding="utf-8")

EXTRA_HOSTS = "\n".join([
    f'      <div id="steps" data-composition-id="steps" data-composition-src="compositions/steps.html" data-start="{st0:.3f}" '
    f'data-duration="{st_dur}" data-track-index="11" data-width="{W}" data-height="{H}" style="z-index:60"></div>',
    # warm leak as the story slips into the sepia past, and again at the dawn of the return
    f'      <div id="leak-a" data-composition-id="organic-light-leak-overlay" data-composition-src="compositions/organic-light-leak-overlay.html" '
    f'data-start="{S0("s06") - 1.3:.3f}" data-duration="2.8" data-track-index="12" data-width="{W}" data-height="{H}" style="z-index:61;opacity:0.5"></div>',
    f'      <div id="leak-b" data-composition-id="organic-light-leak-b" data-composition-src="compositions/organic-light-leak-b.html" '
    f'data-start="{S0("s18") - 0.2:.3f}" data-duration="3.2" data-track-index="12" data-width="{W}" data-height="{H}" style="z-index:61;opacity:0.45"></div>',
    # one flash on the cut into the climax (block peaks at 58% of its duration)
    f'      <div id="flash-climax" data-composition-id="editorial-flash-overlay" data-composition-src="compositions/editorial-flash-overlay.html" '
    f'data-start="{S0("s20") - 0.58:.3f}" data-duration="1.0" data-track-index="13" data-width="{W}" data-height="{H}" style="z-index:62"></div>',
])

# ----------------------------------------------------------------------------
# 7. index.html
# ----------------------------------------------------------------------------
hosts = "\n".join(
    f'      <div id="{sc["id"]}" data-composition-id="{sc["id"]}" data-composition-src="compositions/{sc["id"]}.html" '
    f'data-start="{sc["start"]}" data-duration="{sc["dur"]}" data-track-index="{1 + (i % 2)}" data-track-kind="graphics" '
    f'data-width="{W}" data-height="{H}" style="z-index:{10 + i}"></div>'
    for i, sc in enumerate(S))
lanes = {}
def alloc(kind, a0, a1):
    base = {1: 4, 2: 5, 3: 8, 4: 14}[kind]
    k = 0
    while any(not (a1 <= b0 or a0 >= b1) for b0, b1 in lanes.get((kind, k), [])):
        k += 1
    lanes.setdefault((kind, k), []).append((a0, a1))
    return base + k if kind != 2 else base + k
audio = [a[:8] + (alloc(a[8], a[2], a[2] + a[3]),) for a in audio]
audio_tags = "\n".join(
    f'      <audio id="{a[0]}" class="clip" src="{a[1]}" data-start="{a[2]}" data-duration="{a[3]}" '
    f'data-volume="{a[4]}"' + (f' data-fade-in="{a[5]}"' if a[5] else "") + (f' data-fade-out="{a[6]}"' if a[6] else "")
    + (f' data-media-start="{a[7]}"' if a[7] else "")
    + (f' data-automation="{esc(json.dumps(AUTO[a[0]], separators=(",", ":")))}"' if a[0] in AUTO else "")
    + f' data-track-index="{a[8]}"></audio>'
    for a in audio)

import os
PREVIEW_MARK = (f'      <div id="preview-mark" class="clip" data-start="0" data-duration="{TOTAL}" data-track-index="10" '
                f'style="position:absolute;right:36px;top:28px;z-index:200;font-family:Lato,sans-serif;font-weight:700;font-size:20px;'
                f'letter-spacing:0.2em;color:rgba(255,244,220,0.75);background:rgba(0,0,0,0.35);padding:6px 14px;border-radius:6px">'
                f'PRATONTON · DRAF</div>') if os.environ.get("PREVIEW", "1") == "1" else ""
index = f"""<!doctype html>
<html lang="ms" data-resolution="landscape">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <title>Wau Bulan — Bulan Sabit di Langit Kelantan</title>
    <script src="assets/js/gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:{W}px; height:{H}px; overflow:hidden; background:#000; }}
      #root {{ position:relative; width:100%; height:100%; background:#000; }}
    </style>
  </head>
  <body>
    <!-- Generated by tools/build_comp.py — edit SCENES there and re-run, or edit here in the HyperFrames app. -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="{W}" data-height="{H}">
{hosts}
      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" data-start="0"
           data-duration="{TOTAL}" data-track-index="3" data-track-kind="captions" data-width="{W}" data-height="{H}" style="z-index:100"></div>
{EXTRA_HOSTS}
{audio_tags}
{PREVIEW_MARK}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
(PROJ / "index.html").write_text(index, encoding="utf-8")

# ----------------------------------------------------------------------------
# 8. Timeline report
# ----------------------------------------------------------------------------
rep = {"total": TOTAL, "scenes": [{k: sc[k] for k in ("id", "img", "vo", "start", "dur", "note")} | {"vo_start": sc.get("vo_start")} for sc in S],
       "captions": groups, "audio": [dict(zip(("id", "src", "start", "dur", "vol", "fade_in", "fade_out", "media_start", "lane"), a)) for a in audio]}
json.dump(rep, open(ROOT / "script/timeline.json", "w"), ensure_ascii=False, indent=1)
for sc in S:
    m, s = divmod(sc["start"], 60)
    print(f"{int(m)}:{s:05.2f}  {sc['id']}  {sc['dur']:5.2f}s  {sc['note']}")
print(f"TOTAL {TOTAL}s  ({int(TOTAL // 60)}:{TOTAL % 60:05.2f}),  {len(groups)} caption groups, {len(audio)} audio clips")
