"""Write graphics/data_final.js. usage: data.py frames_dir/ cutouts_dir/"""
import json,sys
from pathlib import Path
R=Path(__file__).resolve().parent.parent; j=lambda x:json.dumps(x,ensure_ascii=False)
(R/"graphics/data_final.js").write_text(f'const FR={j(sys.argv[1])},CUT={j(sys.argv[2])};const SEGS={j([s["text"] for s in json.load(open(R/"transcription/transkrip.json"))])};\nconst EDL={j(json.load(open(R/"plan/edl_final.json")))};')
