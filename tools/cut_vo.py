"""Split the raw ElevenLabs take into one file per line and shorten awkward pauses.

Cut points sit inside measured silences (ffmpeg silencedetect, -42 dB, >=0.3 s).
Inside a line, any pause longer than MAX_GAP is shortened to KEEP_GAP, except
pauses marked as deliberate (dramatic beats), which are shortened to DRAMA_GAP.
"""
import json, subprocess, sys
SRC = "wau-bulan/assets/vo/vo_raw.mp3"
OUT = "wau-bulan/assets/vo"
MAX_GAP, KEEP_GAP, DRAMA_GAP, PAD = 0.42, 0.26, 0.55, 0.06

# (id, start, end, [internal pauses (start,end,kind)])  - times in raw take seconds
LINES = [
 ("h1",  0.00,  4.95, [(3.40, 4.04, "drama")]),           # ...terbang. [beat] Ia menyanyi.
 ("h2",  6.10, 10.21, []),
 ("k01", 11.70, 15.45, []),
 ("k02", 15.98, 20.76, []),
 ("k03", 21.66, 27.63, []),
 ("k05", 28.48, 34.84, []),
 ("k06", 35.31, 44.51, [(38.50, 39.00, "cut")]),
 ("k07", 45.56, 53.03, []),
 ("k08", 54.36, 63.02, []),
 ("k09", 64.06, 72.34, [(67.06, 67.76, "cut")]),
 ("k10", 73.30, 79.94, []),
 ("k11", 80.94, 89.79, [(84.15, 85.14, "cut")]),
 ("k12", 91.12, 94.47, []),
 ("k13", 95.26, 103.39, [(100.66, 101.19, "drama")]),
 ("k14", 104.49, 114.20, [(109.14, 109.91, "cut")]),
 ("k15", 114.96, 120.12, []),
 ("k16", 121.10, 128.83, [(124.24, 125.04, "drama")]),
 ("k17", 130.05, 136.35, []),
 ("k18", 137.33, 142.15, []),
 ("k19", 143.16, 148.74, []),
 ("k20", 149.85, 158.31, [(153.31, 153.85, "cut")]),
 ("k21", 159.35, 164.56, []),
]

def run(cmd): subprocess.run(cmd, check=True)

meta = {}
for lid, s, e, gaps in LINES:
    s0, e0 = max(0, s - PAD), e + PAD
    pieces, cursor, removed = [], s0, 0.0
    for gs, ge, kind in gaps:
        g = ge - gs
        keep = DRAMA_GAP if kind == "drama" else KEEP_GAP
        if g <= max(keep, MAX_GAP if kind != "drama" else keep): continue
        pieces.append((cursor, gs + keep / 2))
        cursor = ge - keep / 2
        removed += g - keep
    pieces.append((cursor, e0))
    parts = "".join(f"[0:a]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.015,afade=t=out:st={b-a-0.015:.3f}:d=0.015[p{i}];" for i, (a, b) in enumerate(pieces))
    concat = "".join(f"[p{i}]" for i in range(len(pieces))) + f"concat=n={len(pieces)}:v=0:a=1[o]"
    out = f"{OUT}/{lid}.wav"
    run(["ffmpeg", "-loglevel", "error", "-y", "-i", SRC, "-filter_complex", parts + concat, "-map", "[o]", "-ar", "44100", out])
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out]))
    meta[lid] = {"raw_start": s0, "raw_end": e0, "pieces": pieces, "duration": round(dur, 3), "pause_removed": round(removed, 2)}
    print(f"{lid}: {e0-s0:6.2f}s -> {dur:6.2f}s  (removed {removed:.2f}s internal)")
json.dump(meta, open("script/vo_cuts.json", "w"), indent=1)
print("total VO", round(sum(m["duration"] for m in meta.values()), 2))
