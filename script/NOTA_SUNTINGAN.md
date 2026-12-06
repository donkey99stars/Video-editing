# Wau Bulan — Nota Suntingan (Pratonton Draf)

**Durasi:** 3:04.9 · **Format:** 1920×1080, 30 fps · **Status:** PRATONTON v3 — belum render akhir

## 1. Hook baharu (0:00–0:11)
Video kini dibuka dengan **soalan + taruhan** sebelum cerita bermula:
1. Busur wau bergetar (img13) + dengungan wau naik dari senyap → *"Di Kelantan, ada wau yang bukan sekadar terbang... ia menyanyi."* (gelang getaran emas muncul tepat pada "ia menyanyi")
2. **Potong keras** ke sawah kosong & remaja dengan telefon (img15); dengungan **terhenti serta-merta** → *"Tapi hari ini, nyanyian itu semakin jarang kedengaran."*
3. Klimaks (Klip 19) menyahut hook ini: *"...dan nyanyiannya bergema semula."*

## 2. Jeda janggal yang dibuang
- Take ElevenLabs asal: **164.6 s**, dengan jeda berulang ~1.0–1.3 s antara **setiap** ayat (34 jeda dikesan dengan `silencedetect`, −42 dB).
- Suara dipotong per baris (22 fail `assets/vo/*.wav`); jeda dalam ayat > 0.42 s dimampatkan ke 0.26 s; jeda dramatik ("terbang... ia menyanyi", "saya sedar.", "merdu... identiti") dikekalkan ~0.55 s.
- Jumlah suara selepas potong: **143.5 s** (−21 s). Masa antara baris kini ditentukan oleh visual, bukan oleh jeda TTS.

## 3. Perubahan skrip (berbanding draf asal)
| Klip | Asal | Kini | Sebab |
|---|---|---|---|
| Hook | — | 2 baris baharu | Hook kuat dalam 5 s pertama |
| 3 | "...penuh dengan nilai sejarah" | "...sarat dengan nilai sejarah" | Lebih padat |
| 7 | "Ia dinamakan Wau Bulan kerana..." | "Namanya diambil daripada bahagian ekornya..." | Elak ulang "Wau Bulan" |
| 11 | "Saiz sebatang Wau Bulan..." | "Lapis demi lapis ditampal pada rangka buluh. Sebuah Wau Bulan tradisional boleh mencecah tiga setengah meter!" | Sepadan dengan visual (menampal kertas) |
| 13 | "...menjadi identiti Wau Bulan" | "...dengungan merdu... identiti sebenar Wau Bulan" | Rentak |
| 16 | "Melihat wau di sisi Tok Wan, saya sedar..." | "Malam itu, di sisi Tok Wan, saya sedar. Warisan ini..." | Penanda masa malam |
| 18 | "Dengan bantuan Tok Wan..." | "Tok Wan melepaskannya, dan saya menarik tali..." | Sepadan dengan aksi |
| 19 | "...menghidupkan semula semangat budaya..." | "...dan nyanyiannya bergema semula." | Menyahut hook |

## 4. Garis masa
| Mula | Durasi | Gambar | Babak |
|---|---|---|---|
| 0:00.0 | 6.3s | `img13.jpg` | Hook A: busur bergetar — 'ia menyanyi' |
| 0:06.3 | 5.4s | `img15.jpg` | Hook B: langit kosong, remaja & telefon |
| 0:11.7 | 5.0s | `img01.jpg` | Klip 1: pulang ke kampung |
| 0:16.1 | 5.7s | `img02.jpg` | Klip 2: para rumah, kain lusuh |
| 0:21.8 | 6.9s | `img07.jpg` | Klip 3: wau terserlah (petikan dari img07 — tiada gambar khas Klip 3) |
| 0:27.9 | 6.6s | `img04.jpg` | Klip 4: TAJUK |
| 0:34.5 | 7.6s | `img05.jpg` | Klip 5: imbas kembali sepia |
| 0:41.3 | 10.3s | `img06.jpg` | Klip 6: peta tiga negeri |
| 0:51.1 | 8.5s | `img07.jpg` | Klip 7: ekor bulan sabit |
| 0:59.6 | 10.1s | `img08.jpg` | Klip 8: syiling 50 sen |
| 1:09.1 | 9.5s | `img09.jpg` | Klip 9: meraut buluh |
| 1:18.6 | 7.6s | `img10.jpg` | Klip 10: tebuk motif |
| 1:26.2 | 9.2s | `img11.jpg` | Klip 11: tampal kertas, saiz 3.5 m |
| 1:35.4 | 4.2s | `img12.jpg` | Klip 12: pasang busur |
| 1:39.6 | 9.9s | `img13.jpg` | Klip 13: busur berdengung |
| 1:49.5 | 10.4s | `img14.jpg` | Klip 14: Festival Wau Tumpat |
| 1:59.1 | 6.5s | `img15.jpg` | Klip 15: anak muda & dunia digital |
| 2:04.8 | 9.2s | `img16.jpg` | Klip 16: malam, pelita |
| 2:14.0 | 7.5s | `img17.jpg` | Klip 17: subuh ke sawah |
| 2:21.5 | 5.6s | `img18.jpg` | Klip 18: lepaskan wau |
| 2:27.1 | 8.0s | `img19.jpg` | Klip 19: KLIMAKS — wau megah |
| 2:34.6 | 9.3s | `img20.jpg` | Klip 20: tali yang teguh |
| 2:43.1 | 6.6s | `img21.jpg` | Klip 21: mewariskan |
| 2:48.7 | 7.2s | `img37.jpg` | Klip 22A: penutup |
| 2:54.8 | 10.0s | `img38.jpg` | Klip 22B: kredit |
## 5. Grafik bergerak
### Baharu dalam v3
- **Aisyah menebuk motif (Klip 10):** tangan dan pisau dipisahkan daripada gambar, dan kini bergerak menebuk kertas. Hujung pisau berkilau, serpihan emas dan cebisan kertas merah gugur, dan cahaya pelita berkelip
- **Aisyah bersama kanak-kanak (Klip 21):** tangan-tangan yang mengikat tali wau kini bergerak. Ada juga kunang-kunang, bintang dan cahaya pelita berkelip
- **Tok Wan meraut buluh (Klip 9):** tangan menolak pisau, dan serpihan buluh melentik terbang. **Menampal kertas (Klip 11):** berus bergerak menyapu
- **Peralihan "whip"** (luncur dan kabur, dengan bunyi whoosh) antara langkah pembuatan, Klip 9–12
- **Tipografi kinetik:** "IA MENYANYI" (huruf melantun), "SEMAKIN JARANG" (huruf runtuh berguguran), "DENGUNGAN MERDU" (huruf bergetar), "BERGEMA SEMULA" (huruf naik bercahaya)
- **Dunia digital (Klip 15):** notifikasi media sosial (ikon generik, tiada jenama) muncul di atas telefon remaja, dan skrin bercahaya
- **Syiling 50 sen:** kilauan cahaya melintasi syiling pada setiap sebutan
- **Aisyah pulang ke kampung (Klip 1):** kesan kedalaman 2.5D, iaitu watak bergerak berasingan daripada latar
- **Kunang-kunang** pada babak malam (Klip 16)
- **Slaid kredit 2 halaman:** halaman 1 menyenaraikan **semua alat AI dan perisian** (Claude, Gemini, ElevenLabs, **Claude Code**, HyperFrames, Whisper, BiRefNet, FFmpeg, GSAP, OpenCV) dan bahagian yang dihasilkan oleh setiap satu. Halaman 2 ialah **lesen** dan **nota ketelusan & etika**. Tulisan dibesarkan (28–29 px)
- Durasi dikekalkan **3:04.9**: hujung beberapa babak diketatkan untuk memberi ruang kepada kredit yang lebih panjang

### Dari v2 — elemen bergerak
- **Wau sebenar dalam gambar kini terbang** — wau dipotong keluar daripada gambar (segmentasi BiRefNet, `tools/kite_cutout.py`) dan latar langit di belakangnya ditampal semula. Wau itu berayun, terapung dan hanyut ditiup angin di **Tajuk (img04), Imbas kembali (img05), Klimaks (img19, wau naik ke langit), Klip 20 (img20)**
- **Wau-wau jauh** di langit: Tajuk, Imbas kembali (sepia), Festival (3 wau melayang melintas), Klip 20, Penutup (siluet di bawah bulan)
- **Klimaks:** pada "nyanyiannya bergema semula", **5 wau naik satu demi satu dari kaki langit**: langit yang kosong di Hook kini penuh semula
- **Hook B:** satu wau terakhir di langit **jatuh dan hilang** pada "semakin jarang", sebagai simbol warisan yang pudar
- **Gegaran kamera** mengikut dengungan busur (Hook, Klip 13)
- **Burung terbang** (Klip 1, Klip 17), **jalur angin** (Klip 18), **bintang berkelip** (Penutup)
- **Penjejak langkah "SENI PEMBUATAN" 1→4** (Meraut buluh → Menebuk motif → Menampal kertas → Memasang busur) di Klip 9–12
- **Kesan cahaya hangat** (light leak) semasa masuk ke imbas kembali sepia dan pada subuh Klip 17; **kilatan cahaya** pada potongan ke klimaks
- Dibetulkan: jalur hitam nipis di tepi frame semasa zum (Klip 5, Klip 19)

### Dari v1
- **Gelang getaran** emas dari tali busur (Hook, Klip 13, Klip 19) — divisualkan bunyi "menyanyi"
- **Kain diselak + sapuan cahaya** mendedahkan wau (Klip 3)
- **Tajuk** "WAU BULAN" + garis emas + bulan sabit (Klip 4)
- **Label imbas kembali** "Kelantan · 1960-an" (Klip 5), **label festival** (Klip 14)
- **Label peta** muncul tepat ketika setiap wau disebut (Klip 6)
- **Garisan emas mengikut lengkung ekor** + label "bulan sabit" (Klip 7)
- **Kad fakta** Warisan Kebangsaan + cip "Syiling 50 sen" (Klip 8)
- **Cip** Ringan / Kuat / Lentur pada setiap perkataan (Klip 9), kad motif (Klip 10)
- **Garis ukuran** "hingga 3.5 meter" (Klip 11)
- **Habuk berterbangan** dalam sinar cahaya (Klip 2), **cahaya pelita berkelip** (Klip 16)
- Kamera Ken Burns perlahan pada setiap gambar; sari kata 4–6 perkataan diselaraskan ikut perkataan (73 kumpulan)

## 6. Audio
| Lapisan | Aras | Nota |
|---|---|---|
| Suara latar | 0 dB (−17.4 LUFS, puncak −1.0 dBFS) | |
| Ambien (sawah pagi, cengkerik, angin) | ~−20 dB di bawah suara | ElevenLabs SFX, loop |
| Dengungan wau | −12 dB pada Tajuk, Klip 13, Klip 19 | Lebih perlahan di Hook, Festival, Klip 20, Penutup |
| Aksen (kain, kilauan, syiling, raut buluh, pop label, whoosh, riser→impak klimaks, gelak kanak-kanak) | −26 hingga −32 LUFS | |
| **Muzik — gamelan tenang** | penuh ~−22 LUFS; bawah suara ~−34 LUFS | Klip 1–3, Klip 15–18, Penutup |
| **Muzik — lofi gamelan (beat)** | "drop" pada Tajuk; kemudian di bawah suara | Tajuk → Klip 12 (berhenti pada Klip 13 supaya dengungan busur menonjol) |
| **Muzik — rebana & gamelan meriah** | | Festival (Klip 14) dan Klimaks → Klip 21 |
| **Gong** | | Tajuk muncul, potongan ke klimaks, "Jagalah warisan" |

> Muzik **diturunkan secara automatik setiap kali suara bercakap** (ducking ~16 dB di bawah suara) dan naik semula di celah ayat yang panjang. Semua muzik dijana dengan ElevenLabs Sound Effects v3 (gelung 30 s; ~317 kredit).
>
> Aras diukur dengan alat (LUFS), **belum didengar oleh manusia** — sila semak terutamanya bunyi dengungan wau.

## 7. Perlu semakan anda
1. **Gambar Klip 3 tiada** — `3.jpg` hampir sama dengan `10.jpg` (menebuk kertas). Klip 3 kini guna petikan wau dari `7.jpg`. Jika anda ada gambar "tangan membuka kain, wau terserlah", hantar dan saya ganti.
2. **`16.jpg` berbentuk segi empat (1024×1024)** — dipotong ke 16:9 (bahagian Tok Wan, gadis, wau & pelita kekal).
3. **Fakta untuk disahkan:** "Wau Burung (Terengganu)", "Wau Jala Budi (Kedah)", "Warisan Kebangsaan", "syiling 50 sen siri 1989".
4. **Kredit:** "Animasi Video: Google Flow (Veo)" ditukar kepada "Animasi & Suntingan Video: HyperFrames" kerana video ini dibina daripada gambar pegun, bukan klip Flow. Baris "Muzik" kini: "Gamelan, lofi & rebana dijana dengan ElevenLabs Sound Effects (AI)".
5. **Sebutan TTS** — perkataan berkeyakinan rendah dalam transkripsi: "giliran" (2:43), beberapa "wau". Dengar sama ada sebutan betul.
