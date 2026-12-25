import json,re
R="/home/user/Video-editing/podcast-batik/plan/"
P=json.load(open(R+"edl_full.json"))[0]; OFF=26.95
def m(x):
    for c in P["clips"]:
        if x<=c["e"]: return OFF+c["p"]+max(0,x-c["s"])
    return OFF+P["end"]
f=lambda t:"%d:%02d"%(t//60,t%60)
rows=[l.split("|") for l in '''
11.1|14.0|Salam pembuka|3 kad: Aina besar, panel di sisi|Kad penutur; bingkai kuning ikut penutur aktif|Whoosh masuk
14.0|27.3|Motif Siapa?, kursus, "Saya Aina"|Buang kod silap "1211" (19.0–20.5)|Lower-third nama penuh Aina|-
27.7|47.6|Isu hari ini + soalan besar|Rapatkan jeda|Kata kunci "AI", "siapa pemiliknya"|-
48.1|73.2|Pengenalan Ameera dan Mei|Buang "um"; kad penutur membesar bila bercakap|Lower-third nama penuh Ameera, Mei|Whoosh halus x2
74.5|82.1|Bimbingan Dr. Afifuddin; "jom kita mulakan"|Kekal|Kad: Prof. Madya Dr. Afifuddin Husairi bin Hussain|-
82.5|82.9|Peralihan|Stinger 2 s|Bahagian 1: "Batik bertemu AI"|Whoosh + gong
82.9|109.3|KPDN, MyIPO, IPX, 21 Julai 2026|Buang "um"|Kad tarikh; singkatan dikembangkan bila disebut (KPDN, MyIPO, IPX)|Pop x3
109.6|119.5|Lebih 500 peserta|Kekal|500 titik lilin terisi + 5 kumpulan peserta|Whoosh, pop halus
119.9|143.6|100 pengusaha muda, WIPO; AI digalakkan|Kekal|100 daripada titik diserlahkan; "tanpa jejaskan keaslian"|Pop
144.9|168.9|Mei: "Oh, maksudnya kerajaan..."; garis jadi kabur|Kekalkan reaksi Mei; jeda pendek sebelum "Betul"|Pencipta / alat / warisan: garis pemisah menjadi kabur; 3 ikon sudut|-
170.2|179.9|Soalan kepada Ameera|Buang "um" + jeda 1.1 s; stinger|Bahagian 2: "Pereka lwn pengguna AI"|Whoosh + gong
181.3|201.6|Dulu berminggu-minggu, kini beberapa minit|Buang "um"|Dulu / Sekarang|Sparkle
202.1|217.3|Pemasaran, pasaran luar negara|Buang "um"|Tiada (biar bernafas)|-
217.7|235.2|Masih dikira pencipta? Siapa ada hak?|Punch-in; kekalkan jeda antara dua soalan|Dua motif hampir serupa bersebelahan|Impak lembut
236.7|243.6|"Soalan yang sangat penting"|Rapatkan|-|-
244.8|291.7|Mei: kreativiti bermula daripada manusia; AI = alat|Rapatkan; kekalkan isi tambahan|Prompt: motif + warna + gaya menjadi corak; ikon berus dan canting|Pop x3
292.0|305.9|Nilai hasil AI, etika|Kekal|Tiada|-
307.4|321.4|Ameera menyanggah|Buang "um"; reaksi Mei kekal dalam kad sisi|"Tak buat keputusan sendiri" sebagai sari kata besar|Whoosh
322.8|347.9|Taip sekali lwn olah berulang kali|Kekal|1 prompt lwn beberapa pusingan olahan|-
350.0|356.1|Suara yang selalu dilupakan|Buang "um" + jeda 1.7 s; stinger|Bahagian 3: "Suara yang selalu dilupakan"|Whoosh + gong
356.4|376.6|3 motif; AI belajar daripada mana?|Kekal|3 motif dilukis, kemudian jadi piksel|Pop x3, impak lembut
376.7|390.5|"Komuniti asal langsung tak dapat apa-apa"|Punch-in|Tiada grafik, fokus muka|-
391.6|414.7|Dari mana data, siapa untung|Kekal isi tambahan|"Dari mana data?" "Siapa untung?"|-
417.0|423.5|Bawa ke konteks Malaysia|Potong jeda 2.3 s; stinger|Bahagian 4: "Kenapa penting untuk Malaysia?"|Whoosh + gong
425.0|448.1|1. Identiti negara|Buang ulangan "di majlis", "yang tak"|Penanda 1/3 Identiti|-
449.7|477.8|2. Ekonomi usahawan kecil|Jeda 1.2 s dipendekkan|Penanda 2/3 Ekonomi|-
479.1|495.3|3. Undang-undang: pencipta ialah manusia|Jeda 1.4 s dipendekkan|Penanda 3/3 Undang-undang|-
497.4|535.4|Peluang: pasaran global, arkib digital|Buang "um"|Motif masuk ke grid arkib digital|-
537.2|545.1|Satu cadangan setiap panel|Potong jeda 1.7 s; stinger|Bahagian 5: "Satu cadangan"|Whoosh + gong
546.5|570.0|Ameera: daftar, simpan rekod|Buang "aa"|Senarai semak: Daftar reka bentuk / Simpan rekod proses|Pop x2
571.3|607.2|Mei: jujur, jangan tiru|Buang 3 "um"|Senarai semak: Nyatakan guna AI / Jangan tiru motif milik orang|Pop x2
609.5|622.9|Aina: libatkan komuniti|Jeda 1.3 s dipendekkan|Senarai semak: Libatkan tukang batik|Pop
623.3|641.3|Rumusan|Punch-in "bukan musuh kepada batik"|Tiga kata: Inovasi, Hak pencipta, Warisan|-
641.8|661.0|Terima kasih, rujukan di skrin, salam|Potong selepas "Terima kasih semua"|**Kad rujukan + alat AI mesti muncul pada 10:47**, kemudian kad penutup dengan logo|Muzik naik
'''.strip().split("\n")]
o=["# Blueprint suntingan (untuk kelulusan)","",f"Asal **11:12.6**. Selepas potongan: **{f(P['end'])}** dialog ({len(P['clips'])-1} titik potong), tambah hook + tajuk 27 s dan 5 stinger lebih kurang 2 s setiap satu: anggaran akhir **sekitar {f(P['end']+OFF+10)}** (sasaran 8–15 minit).","","`Masa baharu` ialah anggaran, belum termasuk stinger. Baris bertanda ✔ sudah ada dalam pratonton.","",
"| Masa asal | Masa baharu | Kandungan | Tindakan suntingan | Visual / grafik | SFX |","|---|---|---|---|---|---|",
"| 04:39.9, 05:07.3, 00:42.9 | 0:00–0:20 ✔ | Hook: canting tak buat keputusan sendiri | 3 petikan, potongan keras | Sari kata besar, bunga jadi piksel | Whoosh, sparkle |",
"| - | 0:20–0:27 ✔ | Frontpage | Animasi 6.7 s | Garis lilin, celupan, piksel; semua logo dan nama | Riser, impak, sparkle |",
"| 00:00–00:10 | - | Sembang ujian mikrofon | **Buang** | - | - |"]
DONE={11.1,14.0,109.6,181.3,350.0,356.4}
for a,b,*r in rows: a,b=float(a),float(b); o.append(f"| {int(a//60):02d}:{a%60:04.1f}–{int(b//60):02d}:{b%60:04.1f} | {f(m(a))}–{f(m(b))}{' ✔' if a in DONE else ''} | "+" | ".join(r)+" |")
o+=["| 11:01–11:12.6 | - | Hujung rakaman | **Buang** | - | - |","",
"## Peraturan gaya","- **Pemotongan:** jeda dalam ayat orang yang sama dihadkan kepada 0.34 s, pertukaran penutur 0.5 s. Potongan pada titik paling senyap, bukan di tengah perkataan.",
"- **Kamera:** penutur aktif paling besar; dua lagi sentiasa kelihatan untuk reaksi sebenar pada masa yang sama. Punch-in hanya pada baris yang ditanda.",
"- **Grafik:** garis putih = lilin canting (manusia), warna = celupan, petak = AI. Tiada grafik ketika hujah beremosi.",
"- **Tema (dipilih): batik biru.** Biru #427A9F dengan jalinan bunga putih, bunga merah #D3182B dengan titik isen, daun #2C4A1E, kuning #FFD84D, panel #17405A. **Fon:** Bricolage Grotesque, Plus Jakarta Sans.",
"- **Audio:** suara -16 LUFS, muzik lofi gamelan jauh di bawah suara, naik hanya pada tajuk dan stinger.",
"","## Had rakaman","- Sumber ialah Zoom 720p, 16 fps, audio mono 16 kHz. Setiap muka hanya kira-kira 640x360 (Aina 205x360), jadi muka tidak akan setajam grafik walaupun dieksport 1080p."]
open(R+"03_blueprint.md","w").write("\n".join(o)+"\n"); print("\n".join(o[:4])); print(len(rows))
