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
          cam=(1.0, 1.08, 960, 540, 0, 0, 0, 0), ov=(), note="", img_style=None, ease="none"):
    S.append(dict(id=id, img=img, vo=vo, lead=lead, tail=tail, dur=dur, xin=xin, fout=fout,
                  cam=cam, ov=list(ov), note=note, img_style=img_style, ease=ease))


# HOOK ------------------------------------------------------------------------
scene("s00", "img13", "h1", lead=0.9, tail=0.45, xin=("fade", 0.9),
      cam=(1.0, 1.16, 937, 473, 0, 0, 0, 0), note="Hook A: busur bergetar — 'ia menyanyi'",
      ov=[("rings", dict(x=937, y=473, at=("h1", "Ia"), n=4, color=GOLD))])
scene("s01", "img15", "h2", lead=0.35, tail=0.8, xin=("cut", 0), fout=0.6,
      cam=(1.14, 1.0, 1500, 620, 0, 0, 0, 0), note="Hook B: langit kosong, remaja & telefon",
      ov=[("vignette", dict(strength=0.55))])
# BABAK 1 ---------------------------------------------------------------------
scene("s02", "img01", "k01", lead=0.7, tail=0.45, xin=("fade", 0.9),
      cam=(1.0, 1.12, 1060, 520, 0, 0, 0, 0), note="Klip 1: pulang ke kampung")
scene("s03", "img02", "k02", lead=0.35, tail=0.45, xin=("x", 0.6),
      cam=(1.0, 1.10, 1000, 470, 0, 0, 0, 0), note="Klip 2: para rumah, kain lusuh",
      ov=[("dust", dict(x0=1080, x1=1500, y0=0, y1=820, n=26, seed=7))])
scene("s04", "img07", "k03", lead=0.25, tail=0.6, xin=("cut", 0),
      cam=(2.55, 2.30, 1140, 760, 0, 0, 0, 0), ease="power2.out",
      note="Klip 3: wau terserlah (petikan dari img07 — tiada gambar khas Klip 3)",
      ov=[("cloth", dict(at=0.0, dur=1.1)), ("sweep", dict(at=0.9, dur=1.6))])
scene("s05", "img04", None, dur=6.6, xin=("x", 0.8), fout=0.5,
      cam=(1.18, 1.04, 960, 300, 0, 0, 80, -20), ease="power1.inOut", note="Klip 4: TAJUK",
      ov=[("shade", dict()), ("title", dict(at=1.0))])
# BABAK 2 ---------------------------------------------------------------------
scene("s06", "img05", "k05", lead=0.6, tail=0.5, xin=("fade", 0.6),
      cam=(1.06, 1.0, 960, 540, -30, 30, 0, 0), note="Klip 5: imbas kembali sepia",
      ov=[("tag", dict(at=0.4, text="IMBAS KEMBALI", sub="Kelantan · 1960-an"))])
scene("s07", "img06", "k06", lead=0.4, tail=0.8, xin=("x", 0.8),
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
          ("chip", dict(x=150, y=900, at=("k08", "syiling"), text="Syiling 50 sen · siri 1989"))])
# BABAK 3 ---------------------------------------------------------------------
scene("s10", "img09", "k09", lead=0.4, tail=1.1, xin=("x", 0.5),
      cam=(1.0, 1.12, 900, 640, 0, 0, 0, 0), note="Klip 9: meraut buluh",
      ov=[("chip", dict(x=150, y=300, at=("k09", "ringan"), text="Ringan")),
          ("chip", dict(x=150, y=392, at=("k09", "kuat"), text="Kuat")),
          ("chip", dict(x=150, y=484, at=("k09", "lentur"), text="Lentur"))])
scene("s11", "img10", "k10", lead=0.3, tail=0.5, xin=("cut", 0),
      cam=(1.0, 1.10, 960, 600, 0, 0, 0, 0), note="Klip 10: tebuk motif",
      ov=[("fact", dict(at=("k10", "motif"), kicker="MOTIF TRADISIONAL", text="Awan Larat & Pucuk Rebung", pos="tl"))])
scene("s12", "img11", "k11", lead=0.3, tail=0.7, xin=("cut", 0),
      cam=(1.0, 1.06, 810, 520, 0, 0, 0, 0), note="Klip 11: tampal kertas, saiz 3.5 m",
      ov=[("measure", dict(at=("k11", "tiga"), x0=232, x1=1392, y=78, text="hingga 3.5 meter"))])
scene("s13", "img12", "k12", lead=0.3, tail=0.4, xin=("cut", 0),
      cam=(1.0, 1.08, 1000, 560, 0, 0, 0, 0), note="Klip 12: pasang busur")
scene("s14", "img13", "k13", lead=0.4, tail=1.3, xin=("cut", 0), fout=0.5,
      cam=(1.06, 1.0, 937, 473, 0, 0, 0, 0), note="Klip 13: busur berdengung",
      ov=[("rings", dict(x=937, y=473, at=("k13", "bergetar"), n=6, color=GOLD))])
# BABAK 4 ---------------------------------------------------------------------
scene("s15", "img14", "k14", lead=0.5, tail=0.6, xin=("fade", 0.5),
      cam=(1.08, 1.08, 960, 540, 60, -60, 0, 0), note="Klip 14: Festival Wau Tumpat",
      ov=[("tag", dict(at=0.4, text="FESTIVAL WAU ANTARABANGSA", sub="Tumpat, Kelantan"))])
scene("s16", "img15", "k15", lead=0.4, tail=0.8, xin=("x", 0.8),
      cam=(1.0, 1.12, 1500, 620, 0, 0, 0, 0), note="Klip 15: anak muda & dunia digital",
      ov=[("vignette", dict(strength=0.45))])
scene("s17", "img16", "k16", lead=0.6, tail=1.0, xin=("x", 0.8), fout=0.8,
      cam=(1.0, 1.08, 960, 560, 0, 0, 0, 0), note="Klip 16: malam, pelita",
      img_style="square", ov=[("glow", dict(x=1653, y=352, r=260, seed=3))])
# BABAK 5 ---------------------------------------------------------------------
scene("s18", "img17", "k17", lead=0.7, tail=0.4, xin=("fade", 0.8),
      cam=(1.0, 1.10, 900, 560, 0, 0, 0, 0), note="Klip 17: subuh ke sawah")
scene("s19", "img18", "k18", lead=0.3, tail=0.35, xin=("cut", 0),
      cam=(1.0, 1.07, 1000, 500, 0, 0, 0, 0), note="Klip 18: lepaskan wau")
scene("s20", "img19", "k19", lead=0.25, tail=2.0, xin=("cut", 0),
      cam=(1.12, 1.0, 1100, 300, 0, 0, 60, -10), ease="power2.out", note="Klip 19: KLIMAKS — wau megah",
      ov=[("rings", dict(x=1150, y=330, at=("k19", "nyanyiannya"), n=5, color=CREAM))])
scene("s21", "img20", "k20", lead=0.4, tail=0.6, xin=("x", 0.5),
      cam=(1.0, 1.08, 900, 400, 0, 0, 0, 0), note="Klip 20: tali yang teguh")
scene("s22", "img21", "k21", lead=0.4, tail=0.9, xin=("x", 0.8),
      cam=(1.0, 1.08, 1000, 600, 0, 0, 0, 0), note="Klip 21: mewariskan")
scene("s23", "img37", None, dur=7.2, xin=("x", 1.0),
      cam=(1.0, 1.06, 960, 380, 0, 0, 0, 0), note="Klip 22A: penutup",
      ov=[("closing", dict(at=1.2))])
scene("s24", "img38", None, dur=10.0, xin=("x", 1.0), fout=1.0,
      cam=(1.0, 1.0, 960, 540, 0, 0, 0, 0), note="Klip 22B: kredit",
      ov=[("credits", dict(at=0.6))])

# ----------------------------------------------------------------------------
# 3. Timing
# ----------------------------------------------------------------------------
t = 0.0
for sc in S:
    vo_d = cuts[sc["vo"]]["duration"] if sc["vo"] else 0
    sc["dur"] = round(sc["dur"] or (sc["lead"] + vo_d + sc["tail"]), 3)
    xin_kind, xin_s = sc["xin"]
    overlap = xin_s if xin_kind == "x" else 0.0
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
  .kicker {{ font-family:'Lato',sans-serif; font-weight:700; letter-spacing:0.22em; font-size:20px; color:{GOLD}; }}
  .big {{ font-family:'Playfair Display',serif; font-weight:700; font-size:44px; color:{CREAM}; margin-top:4px; }}
  .chip {{ font-family:'Lato',sans-serif; font-weight:700; font-size:34px; letter-spacing:0.04em; color:{INK};
          background:{GOLD}; border-radius:999px; padding:10px 28px; box-shadow:0 6px 18px rgba(0,0,0,0.35); }}
"""


def esc(s):
    return html.escape(s, quote=True)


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
    <div class="kicker" style="font-size:18px;color:{'#FFE3A3' if hero else GOLD}">{esc(o['state']).upper()}</div>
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
        t0 = o["at"]
        rows = [
            ("Skrip & Olahan Naratif", "Draf awal dijana oleh Claude (Anthropic) & Gemini (Google), disemak dan diolah oleh kumpulan"),
            ("Ilustrasi & Visual", "Dijana oleh Gemini (Google)"),
            ("Suara Latar", "ElevenLabs — suara “Aisyah”"),
            ("Kesan Bunyi", "ElevenLabs Sound Effects & pustaka bunyi HyperFrames"),
            ("Animasi & Suntingan Video", "HyperFrames (HTML → video)"),
            ("Muzik", "Muzik Tradisional Tanpa Hak Cipta — [akan ditambah]"),
        ]
        rows_html = "".join(
            f'<div class="crow" style="display:flex;gap:28px;margin:7px 0"><div style="width:380px;text-align:right;'
            f'font-family:Lato,sans-serif;font-weight:700;font-size:22px;letter-spacing:0.06em;color:{RED}">{esc(a)}</div>'
            f'<div style="width:760px;font-family:Lato,sans-serif;font-size:22px;color:#3a2016;line-height:1.35">{esc(b)}</div></div>'
            for a, b in rows)
        mk = f"""
<div class="ov" style="display:flex;flex-direction:column;align-items:center;justify-content:center">
  <div id="{pid}-h" style="font-family:'Playfair Display',serif;font-weight:700;font-size:46px;color:{RED};letter-spacing:0.04em">
    WAU BULAN: <span style="font-style:italic;font-weight:400">Bulan Sabit di Langit Kelantan</span></div>
  <div style="width:520px;height:2px;background:{GOLD};margin:16px 0 18px"></div>
  <div id="{pid}-rows">{rows_html}</div>
  <div id="{pid}-n" style="width:1140px;margin-top:18px;font-family:Lato,sans-serif;font-size:19px;line-height:1.45;color:#4a2a1c;text-align:center">
    <b style="color:{RED};letter-spacing:0.06em">NOTA KETELUSAN AI & ETIKA</b> — Watak-watak dalam video ini adalah rekaan bagi tujuan penceritaan kreatif.
    Semua fakta sejarah, motif seni, dan nilai budaya Wau Bulan dirujuk daripada sumber sahih bagi menghormati keaslian warisan Melayu Kelantan.</div>
</div>"""
        js += [f'tl.fromTo("#{pid}-h", {{opacity:0, y:12}}, {{opacity:1, y:0, duration:0.6, ease:"expo.out"}}, {t0});',
               f'tl.fromTo("#{pid}-rows .crow", {{opacity:0}}, {{opacity:1, duration:0.35, stagger:0.12, ease:"power1.out"}}, {t0+0.4});',
               f'tl.fromTo("#{pid}-n", {{opacity:0}}, {{opacity:1, duration:0.5}}, {t0+1.4});']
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
        overlays.append((kind in ("maplabel", "arc", "crescent", "rings", "dust", "glow"), mk))
        js += j
    in_cam = "".join(m for c, m in overlays if c)
    on_top = "".join(m for c, m in overlays if not c)
    kind, xs = sc["xin"]
    fx_js = []
    if kind in ("fade", "x"):
        fx_js.append(f'tl.fromTo("#{sid}-fx", {{opacity:0}}, {{opacity:1, duration:{xs}, ease:"power1.inOut"}}, 0);')
    if sc["fout"]:
        fx_js.append(f'tl.to("#{sid}-fx", {{opacity:0, duration:{sc["fout"]}, ease:"power1.in"}}, {D - sc["fout"]:.3f});')
    img_cls = "plate square" if sc["img_style"] == "square" else "plate"
    doc = f"""<template>
  <style>{SCENE_CSS}</style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}" data-layout-allow-overflow data-layout-allow-overlap>
    <div id="{sid}-fx" class="fx">
      <div id="{sid}-cam" class="cam">
        <img id="{sid}-img" class="{img_cls}" src="assets/img/{sc['img']}.jpg" alt="" />
        {in_cam}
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
fx("sfx-riser", "assets/sfx/riser.mp3", S1("s19") - 2.4, 2.4, 0.07)
fx("sfx-impact", "assets/sfx/impact-bass-1.mp3", S0("s20"), 2.12, 0.08)
# Klip 19: hum at -12 dB, swelling with the climax; then distant under Klip 20
bed("hum-k19", HUM, S0("s20"), S1("s20"), 0.17, fi=0.3, fo=0.8, ms=40)
bed("hum-k20", HUM, S0("s21"), S1("s21"), 0.05, fi=0.6, fo=0.8, ms=52)
fx("sfx-kids", "assets/sfx/kids_laugh.mp3", S0("s22") + 1.0, 1.04, 0.13)
# Closing: the hum returns and fades out with the moon
bed("hum-close", HUM, S0("s23"), S1("s23") + 0.5, 0.12, fi=1.0, fo=3.0, ms=25)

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
    base = {1: 4, 2: 5, 3: 8}[kind]
    k = 0
    while any(not (a1 <= b0 or a0 >= b1) for b0, b1 in lanes.get((kind, k), [])):
        k += 1
    lanes.setdefault((kind, k), []).append((a0, a1))
    return base + k if kind != 2 else base + k
audio = [a[:8] + (alloc(a[8], a[2], a[2] + a[3]),) for a in audio]
audio_tags = "\n".join(
    f'      <audio id="{a[0]}" class="clip" src="{a[1]}" data-start="{a[2]}" data-duration="{a[3]}" '
    f'data-volume="{a[4]}"' + (f' data-fade-in="{a[5]}"' if a[5] else "") + (f' data-fade-out="{a[6]}"' if a[6] else "")
    + (f' data-media-start="{a[7]}"' if a[7] else "") + f' data-track-index="{a[8]}"></audio>'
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
{audio_tags}
{PREVIEW_MARK}
      <!-- MUZIK: tambah trek di sini bila ada, contoh:
      <audio id="music" class="clip" src="assets/music/muzik.mp3" data-start="0" data-duration="{TOTAL}"
             data-volume="0.063" data-fade-in="1" data-fade-out="3" data-track-index="9"></audio>
           0.063 = -24 dB di bawah suara; naikkan ke 0.2 (-14 dB) semasa Tajuk ({S0('s05'):.1f}s) dan Penutup ({S0('s23'):.1f}s). -->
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
