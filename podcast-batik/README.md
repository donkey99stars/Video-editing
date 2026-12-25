# Podcast "Motif Siapa?" - fail projek

- `transcription/` transkrip penuh (`transkrip.md`), teks sumber (`dialog.txt`), masa setiap perkataan (`transkrip.json`)
- `plan/` perbandingan skrip, hook, blueprint, senarai potongan (`edl_*.json`)
- `graphics/` tema, motif dan frontpage (`cover.html`), komposisi pratonton (`preview.html`)
- `audio/` senarai SFX pratonton
- `previews/` pratonton, `exports/` video akhir (video tidak dimasukkan ke git) dan sari kata .srt
- Intro: `graphics/cover.js`, muzik `tools/intro_music.py`; peningkatan video: `tools/enhance.py` (Real-ESRGAN)
- Video akhir: `graphics/final.html` > `tools/render_all.sh`, audio: `tools/mix_final.py`
- `tools/` urutan: `asr_*.py` > `align.py` > `edl.py` > `cutaudio.py` > `render.js` + `mix.py`

Rakaman asal tidak disimpan di sini dan tidak pernah diubah. `graphics/data.js` dijana: `FR` (folder bingkai 16 fps bagi L/M/A), `EDL_PV` dan `EDL_BA`.
Laluan folder sementara dalam `asr_*.py` dan `speakers.py` perlu ditukar jika dijalankan di komputer lain.
