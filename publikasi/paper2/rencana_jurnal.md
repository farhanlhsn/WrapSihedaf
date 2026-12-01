# Rencana versi jurnal paper 2 (draf, 29 November 2026)

Rencana ini berlaku **bila paper 2 tidak dikirim ke ICIMPACT** (keputusan pemilik repo belum ada per 29 Nov 2026). Kalau paper 2 tetap
dikirim ke ICIMPACT dan diterima, versi jurnal harus diperluas secara substansial dan menyebut paper konferensinya (kebijakan IOP:
boleh, asal "tidak dalam bentuk yang pada dasarnya sama" dan menambah kontribusi baru).

Prinsip: **tidak ada training baru.** Semua angka utama sudah ada di cache v3.2–v16.9 dan paper 2; yang baru hanya analisis evaluasi dari
cache, satu pemeriksaan oleh klinisi, dan penelusuran literatur.

## 1. Jurnal target

| Pilihan | Alasan | Aturan yang relevan |
|---|---|---|
| **1. Physiological Measurement (IOP)** | Scope menyebut validasi skala besar metode yang sudah ada, *benchmarking*, dan regulasi perangkat | Jalur langganan "usually no fee"; format bebas (PDF tunggal, ≥ 12 pt); abstrak ≤ 300 kata; struktur IMRaD. **Cek:** model review (single/double anonymous) dan apakah abstrak harus terstruktur (Objective/Approach/Main results/Significance) |
| 2. Biomedical Signal Processing and Control (Elsevier) | Scope luas, jalur langganan tanpa biaya (terkonfirmasi di halaman OA) | Full paper ±5.000 kata, abstrak < 250 kata, single anonymized review. **Cek:** apakah *highlights* wajib |
| Cadangan: Journal of Electrocardiology | Pembaca klinis | Jalur langganan tanpa biaya (terkonfirmasi); butuh pembingkaian klinis yang lebih kuat |
| **Hindari:** Computers in Biology and Medicine | "On Hold" sejak April 2024, cakupan Web of Science dihentikan 17 Nov 2025 (guide for authors CBM) | – |

Mulai dengan PMEA. Kalau ditolak, BSPC; naskah ±6.000–7.000 kata cukup dipindah detailnya ke supplementary.

## 2. Klaim

Judul kerja: *Sinus tachycardia is a blind spot of RR-interval atrial fibrillation and flutter classifiers: evidence from labelled
clinical, ambulatory and wearable ECG, and the cost of mitigations.*

| Klaim | Isi | Status bukti |
|---|---|---|
| C1 | Evaluasi di AFDB tidak bisa melihat masalah ini (0,1% window Normal ≥ 120 bpm; ambang sintetis 110–140 bpm di 12 konfigurasi) | Ada (paper 2) |
| C2 | Model RR yang dilatih di AFDB mengalarmkan ritme non-AF cepat di **semua** data berlabel yang diuji: EKG klinis, Holter, wearable, latihan fisik | Ada di cache v16.x, perlu dirakit (analisis B) |
| C3 | Setiap mitigasi berbiaya: varian training RR kehilangan flutter 2:1, aturan/conformal terbatas, gerbang bentuk gelombang (D-0/D-1 + 30 s) menghapus alarm tetapi Se turun di EKG pendek, flutter teratur hilang, alarm naik di detak lambat dan derau | Ada (paper 2 + v16.2–v16.9) |
| C4 | Trade-off flutter 2:1 berlaku di luar AFDB: P2 mengalarmkan semua flutter cepat-teratur (tetapi juga hampir semua ritme non-AF ≥ 120 bpm), gerbang bentuk gelombang hanya sebagian | **Selesai** (analisis A, 29 Nov 2026; lihat §5) |

Yang **tidak** diklaim: model baru, pengganti paket produksi, atau ambang baru. Pesannya evaluasi: apa yang harus diuji sebelum
klasifikator RR dipakai di wearable.

## 3. Kerangka naskah (target PMEA ±6.500 kata + supplementary)

| Bagian | Isi | Kata | Bahan |
|---|---|---|---|
| Abstrak | Masalah, data (jumlah dataset/subjek), temuan C1–C4, rekomendasi | ≤ 300 | Tulis ulang |
| 1. Pendahuluan | Wearable dan sinus takikardia, AFL 2:1, AFDB, celah literatur (dari penelusuran D) | 800 | Paper 2 §I + `catatan_literatur.md` |
| 2. Metode | 2.1 Model (12 konfigurasi AFDB + 4 varian), 2.2 data dan perannya (Tabel 1, Gambar 1), 2.3 uji stres (sintetis, klinis, latihan), 2.4 mitigasi (varian, aturan, conformal, D-0, D-1, aturan 30 s), 2.5 statistik dan analisis yang dikunci | 2.000 | Paper 2 §II + RANCANGAN v16.1–v16.7 |
| 3. Hasil | 3.1 AFDB dan sintetis, 3.2 sinus takikardia berlabel lintas data (Gambar 3), 3.3 latihan fisik (detektor vs R-peak referensi), 3.4 mitigasi RR dan trade-off flutter (termasuk analisis A), 3.5 gerbang bentuk gelombang dan validasi eksternal (Tabel 3), 3.6 biaya (Tabel 4) | 2.200 | Paper 2 §III + v16.x |
| 4. Diskusi | Kenapa AFDB tidak cukup, apa arti "flutter teratur hilang di semua sistem", rekomendasi pelaporan (3 butir paper 2 + butir baru), batasan | 1.300 | Paper 2 §IV, diperluas |
| 5. Kesimpulan | | 200 | |
| Supplementary | Tabel per konfigurasi, conformal, per dataset/pita, per pasien AFL, daftar hash rancangan | – | `angka.tex`, ringkasan v16.x |

### Gambar dan tabel

| No. | Isi | Status |
|---|---|---|
| Gambar 1 | **Diagram desain studi:** setiap dataset dengan perannya (latih / memilih ambang D-1 / uji independen yang dikunci / evaluasi saja) | Baru; penting karena datanya banyak |
| Gambar 2 | Sapuan sintetis | Ada (`gambar/sintetis.pdf`) |
| Gambar 3 | Alarm per pita detak pada window non-AF, P2 vs D-1, per dataset (small multiples) | Baru (analisis B) |
| Gambar 4 | Trade-off latihan fisik vs flutter: panel 08378 (ada) + panel flutter cepat-teratur di luar AFDB | Panel kedua baru (analisis A) |
| Tabel 1 | Dataset: subjek, window, jenis label, lead/fs, lisensi, peran | Baru, dari README v16.x |
| Tabel 2 | Uji stres utama (Tabel I paper 2) | Ada |
| Tabel 3 | S1 vs R (v3.1 + 30 s) per dataset: Se episode, alarm palsu/jam | Ada di v16.5–v16.7, perlu dirakit |
| Tabel 4 | Biaya: Se non-Holter, AFL, detak lambat, derau | Ada di v16.3/v16.4/v16.7/v16.9 |

## 4. Angka yang sudah ada dan sumbernya

Semua angka di naskah tetap lewat makro (`angka.tex`) yang dihitung dari cache dengan `assert` ke ringkasan tiap versi, seperti sekarang.
Kolom "Nilai" di bawah disalin dari README/`angka.tex` hanya sebagai peta; jangan dipakai langsung di naskah.

### C1–C2: titik buta

| Data | Label | Nilai (P2 = paket v3.1) | Pembanding D-1 / S1 | Sumber |
|---|---|---|---|---|
| AFDB | Normal ≥ 120 bpm | 100 dari 99.000 window (0,1%) | – | paper 2 `nAfdbHi` |
| Sintetis | Ambang 50% Normal | P2 115 bpm; 12 konfigurasi 110–140 | – | paper 2 `thrPtwo`, `thrMin/Max` |
| Chapman–Shaoxing + Ningbo | ST berlabel dokter ≥ 120 bpm, 1.743 EKG | 99,2% [98,7; 99,5] | D-1 belum pernah dijalankan (sinyal tidak lokal) | paper 2 `chapPtwo` |
| Georgia | ST berlabel dokter, 1.233 EKG (semua detak) | 50,4% | 2,0% | `cache/v16.4/ringkasan.json` |
| Georgia | semua ritme non-AF ≥ 120 bpm | 97–98% | 7,5% | `cache/v16.4` |
| PTB-XL | STACH, 811 EKG, tanpa batas detak | 29,7% | D-0 1,6% | paper 2 `ptwoStach`, `gateStach` |
| CPSC 2021 | non-AF, label resmi | ≥ 120 bpm 93,8% | 25,1% | `cache/v16.2/ringkasan.json` |
| CinC 2017 | non-AF ≥ 120 bpm | 98,2% | 12,1% | `cache/v16.3/ringkasan.json` |
| MIT-BIH | SVTA (19 window) | 100% | 21% | `cache/v16.3` |
| NSRDB | Holter sehat 24 jam, semua window ≥ 120 bpm (semuanya non-AF) | 97–98% | 22% | `cache/v16.4` |
| SHDB-AF | waktu non-AF ≥ 120 bpm | 95% (v3.1 + 30 s) | 34% (S1) | `cache/v16.6` |
| Icentia11k | window non-AF ≥ 120 bpm, wearable | 52% (v3.1 + 30 s) | 0,7% (S1) | `cache/v16.7` |
| Latihan fisik | ≥ 120 bpm, 2.189 window, 41 subjek | 98,4% [96,5; 99,6] | D-0 0,1% | paper 2 `exPtwo`, `gateExHi` |

Catatan: ukurannya belum seragam (window vs aturan 30 s, semua detak vs ≥ 120 bpm). Analisis B menyeragamkannya.

### C3: mitigasi dan biayanya

| Hal | Nilai | Sumber |
|---|---|---|
| Varian training RR, latihan fisik ≥ 120 bpm | 60,3–70,9% (P2 98,4%) | paper 2 |
| Varian training RR, alarm flutter 2:1 (08378) | 51–74% (P2 100%) | paper 2 |
| D-0, flutter 08378 | 0/306 window; AFL AFDB 15% vs P2 85% | paper 2 |
| S1 vs R, alarm palsu/jam | latihan 0,13 vs 8,82; NSRDB 1,23 vs 3,57; EDB 0,18 vs 1,02 | v16.5 |
| S1 vs R, Se episode ≥ 30 s | AFDB 0,927 vs 0,947; LTAFDB 0,941 vs 0,922; MIT-BIH 0,977 vs 0,886; CPSC 2021 0,911 vs 0,892 | v16.5 |
| S1, data baru (dikunci) | SHDB-AF Se 0,942, 0,87/jam; afpdb 0,89/jam; incartdb 0,77/jam | v16.6 |
| S1, konfirmasi wearable (dikunci, 600 pasien) | Se 0,940 [0,916; 0,960], 0,50/jam [0,21; 0,86] vs R 0,899 dan 2,33 | v16.7 |
| D-1 vs P2, CPSC 2021 (label resmi) | Macro-F1 2 kelas 0,953 vs 0,881; Se 0,955 vs 0,951; Sp 0,958 vs 0,853 | v16.2 |
| Biaya: Se EKG non-Holter | CinC 2017 0,830 vs 0,884; Georgia 0,706 vs 0,770; Icentia (window) 0,843 vs 0,871 | v16.3, v16.4, v16.2 H4 |
| Biaya: AFL di luar AFDB | Georgia AFL 60,6% vs 67,1%; AF/AFL teratur (CV < 0,08, 167 EKG) 0,180 vs 0,293 | v16.4 (eksplorasi setelah hasil) |
| Biaya: detak lambat | Sinus bradikardia LTAFDB 8,89 vs 0,48 alarm palsu/jam; < 50 bpm > 1/jam di 8 dari 10 dataset | v16.9 |
| Biaya: derau | nstdb ≤ 6 dB: S1 5,5–7,6 alarm/jam, R 7,4–10,9; gerbang SQI v16.8 gagal | v16.7, v16.8 |

### Asal-usul ambang D-1 (wajib ditulis di Metode)

- D-0 (ambang 0) tidak disetel. D-1 (ambang −1) dipilih **setelah** melihat kurva ambang v16.1 (README v16.1, "Kurva ambang"), yang
  memuat AFDB, PTB-XL, Icentia11k, dan alarm sinus ≥ 120 bpm pada **data latihan fisik yang sama** dengan paper 2.
- Karena itu, hasil D-1 di data tersebut bukan bukti independen. Bukti independen D-1 dan S1 dimulai dari CPSC 2021 (v16.2). Rancangan
  v16.2–v16.7 dikunci sebelum sinyal dibaca.
- Icentia di v16.7 memakai segmen yang tidak pernah diproses v10 (pasien AF) dan pasien tanpa AF yang tidak pernah dipakai, jadi
  bukan pengulangan data kurva v16.1.
- Penyimpangan v16.2 (label Normal CPSC 2021) dilaporkan dengan kedua analisisnya.
- Aturan 30 s berasal dari definisi klinis (pedoman ESC), bukan dari data. Durasi yang dipilih dari data (45 s, v16.6) gagal; itu
  dilaporkan sebagai pelajaran.

Di Gambar 1, beri setiap dataset satu peran saja: latih, memilih ambang, atau uji independen.

## 5. Pekerjaan baru

Semua skrip di `publikasi/paper2/` (pola `tambahan.py`), hanya membaca cache, tanpa mengubah folder versi. Untuk A, tulis rancangan
singkat dan simpan hash-nya di `logs/` **sebelum** keluaran model dihitung, seperti v16.x.

### A. Flutter cepat dan teratur di luar AFDB (C4)

Pertanyaan: apakah P2 mengalarmkan flutter cepat-teratur di luar AFDB jauh lebih sering daripada D-0/D-1, seperti di 08378?

Data yang tersedia (deskripsi data saja, keluaran model belum dilihat, dihitung 29 Nov 2026):

| Data | Window/EKG AFL | Cepat dan teratur | P2 | D-1 |
|---|---|---|---|---|
| Chapman–Shaoxing + Ningbo (`cache/v8/chapman_windows.npz`) | 7.608 EKG lolos cek kualitas | 371 EKG ≥ 120 bpm dan CV < 0,08 | Bisa dijalankan dari X/M (CPU, paket v3.1) | Butuh sinyal mentah Chapman (tidak ada di lokal; unduh selektif dari S3 ±1 GB) |
| Georgia (`cache/v16.4/Georgia`) | 170 EKG | 26 EKG ≥ 120 bpm dan CV < 0,08 | Ada (`p31`) | Ada (`d1`) |
| PTB-XL (`cache/v15/ptbxl.npz` + `cache/v13/ptbxl_50hz.npz`) | 50 EKG (y = 2 = AFL) | Belum dihitung | Ada (`p31`) | Ada (logit) |
| MIT-BIH (`cache/v16.3/mitdb`) | 98 window dari rekaman 202, 203, 222 | Median 96 bpm, hanya 9% ≥ 120 bpm | Ada | Ada |
| CPSC 2021 | 144 window, 2 subjek | – | Ada | Ada |
| LTAFDB | 0 window `(AFL` | – | – | – |

Catatan kejujuran untuk naskah:
- Label AFL Ningbo berperilaku seperti AF (v8). Hasil dilaporkan per sumber; subset cepat-teratur mengurangi, tetapi tidak menghapus,
  masalah ini.
- Sebagian hasil sudah pernah dilihat: `cache/v8/ringkasan.json` punya `afl_bands` (pita detak AFL Chapman), v16.1 melaporkan AFL
  PTB-XL (semua AFL: D-0 36%, v3.1 92%), dan v16.4 melihat AF/AFL teratur Georgia setelah hasil. Analisis A jadi **tidak sepenuhnya
  buta**; sebut sebagai analisis sekunder, bukan konfirmasi.
- Definisi "cepat dan teratur" ditetapkan dari fenotipe AFL AFDB (median 139 bpm, CV 0,03; v8 `afl_label_check`) sebelum menghitung.

**Hasil (29 Nov 2026).** Rancangan dikunci di [jurnal/RANCANGAN.md](jurnal/RANCANGAN.md) (SHA-256 di
`logs/paper2_jurnal_praregistrasi.log`, 19:28 WIB, sebelum keluaran model dihitung). Kode: [jurnal/analisis.py](jurnal/analisis.py).
Hasil: `cache/publikasi/paper2/jurnal/a.json`. Paritas: ST Chapman ≥ 120 bpm 1.729/1.743 (= paper 2), `p31` PTB-XL hasil hitung ulang =
cache v15.

| Data (definisi primer: ≥ 120 bpm, CV < 0,08) | EKG | Alarm P2 | Kelas AFL P2 | Alarm D-0 | Alarm D-1 |
|---|---|---|---|---|---|
| Chapman–Shaoxing | 98 | 100% | 81,6% [73,5; 89,8] | – | – |
| Georgia | 26 | 100% | 65,4% [46,2; 80,8] | 23,1% [7,7; 38,5] | 38,5% [19,2; 57,7] |
| PTB-XL | 31 (24 pasien) | 100% | 74,2% [58,3; 89,7] | 16,1% [3,8; 29,0] | 38,7% [21,4; 57,1] |
| **Gabungan** | 155 | **100%** (H-A1 lolos) | 77,4% | 19,3% (Georgia + PTB-XL) | 38,6% (Georgia + PTB-XL) |
| Sekunder: Chapman–Ningbo | 273 | 100% | 78,0% | – | – |

- **H-A2 lolos:** P2 − D-1 = +61,4 poin [48,2; 74,1], P(Δ > 0) = 1,00. Definisi ketat (120–170 bpm, CV < 0,05) memberi hasil sama
  (P2 100%, D-1 35,7%). Georgia tanpa artefak: tidak ada window berartefak di subset ini.
- **Tafsir yang dikunci: trade-off berlaku di luar AFDB.** Kekhawatiran sebelumnya ("keunggulan P2 mungkin khas 08378") **tidak terbukti**
  untuk flutter cepat.
- **Cara membacanya di naskah:** P2 mengalarmkan 100% flutter cepat-teratur *dan* 81–100% window non-AF ≥ 120 bpm (analisis B). Jadi itu
  bukan kemampuan membedakan; dari RR saja keduanya tidak terpisah. Gerbang bentuk gelombang memisahkan sinus takikardia, tetapi
  kehilangan 61% (D-1) sampai 77–84% (D-0) flutter cepat.
- **Flutter lambat terlewat oleh semua sistem:** semua AFL Georgia (median 92 bpm) dialarmkan P2 67,1%, D-1 60,6%. Semua AFL
  Chapman–Shaoxing (median 113 bpm) dialarmkan P2 85,6%, tetapi kelas AFL hanya 24,3%. Ini menjelaskan angka "AF/AFL teratur Georgia
  0,293 vs 0,180" di v16.4: sebagian besar EKG itu flutter lambat.
- MIT-BIH (sekunder) terlalu kecil: 9 window ≥ 120 bpm dari 2 subjek.

### B. Tabel dan gambar pita detak lintas dataset (C2)

- Satu skrip memuat window non-AF dengan detak, P2 (`p31.argmax`), dan D-1 dari:
  - `v16.9_sinus_bradikardia.bradikardia.muat` (10 dataset);
  - Georgia (v16.4), CinC 2017 (v16.3), PTB-XL (v15 + v13);
  - Chapman (P2 saja).
- Pita detak < 100, 100–110, 110–120, 120–140, ≥ 140 bpm. CI dari bootstrap subjek atau rekaman.
- `assert` ke angka yang sudah tercatat: v16.2 per pita, v16.4 ≥ 120 bpm, v16.7 non-AF ≥ 120 bpm, Chapman `chapPtwo`.
- `p31` di cache v16.x sudah memuat bias paket (`v2_revisi/predictor.py`, `predict_proba_sequences` menambahkan `class_bias`), jadi argmax
  = keputusan paket.

**Hasil (29 Nov 2026).** `cache/publikasi/paper2/jurnal/b.json`. Delapan cek paritas lolos: pita 4 (P2 dan D-1, n dan alarm) sama persis
dengan ringkasan lama di LTAFDB, MIT-BIH, CPSC 2021, NSRDB, Georgia, CinC 2017; STACH PTB-XL (P2 29,72%, D-0 1,60%, n = 811) = v16.1;
ST Chapman = paper 2.

Window non-AF ≥ 120 bpm, alarm per window (CI 95% bootstrap unit):

| Data | Jenis | Window (unit) | P2 | D-1 |
|---|---|---|---|---|
| LTAFDB | Holter AF | 3.114 (26) | 96,7% [94,0; 98,3] | 21,2% [9,4; 40,7] |
| CPSC 2021 | Holter | 454 (19) | 93,8% [82,8; 98,5] | 25,1% [1,0; 59,3] |
| NSRDB | Holter sehat | 1.168 (18) | 97,2% [95,0; 98,7] | 22,3% [10,7; 38,1] |
| EDB | Holter iskemia | 1.918 (26) | 99,3% [95,8; 100] | 0,3% [0; 2,2] |
| SHDB-AF | Holter AF | 3.980 (42) | 99,2% [98,6; 99,8] | 44,4% [12,8; 64,1] |
| afpdb | Holter | 133 (8) | 98,5% [78,9; 100] | 4,5% [1,1; 41,2] |
| incartdb | Holter 12-lead | 643 (11) | 98,8% [93,9; 99,8] | 2,0% [0,9; 4,2] |
| svdb | Holter SVA (tanpa label ritme) | 710 (12) | 100% | 12,1% [1,8; 53,3] |
| MIT-BIH | Holter | 18 (4) | 100% | 11,1% |
| Icentia11k | wearable | 539 (21) | 80,9% [55,4; 95,2] | 2,6% [0,2; 8,6] |
| Georgia | EKG klinis 10 s | 454 | 98,2% [96,9; 99,3] | 7,5% [5,1; 10,1] |
| CinC 2017 | EKG genggam | 563 (134 rekaman) | 98,2% [96,5; 99,4] | 12,1% [7,0; 17,7] |
| PTB-XL | EKG klinis 10 s | 90 (87) | 96,7% [92,3; 100] | 3,3% [0; 7,8] |
| Chapman–Shaoxing + Ningbo | EKG klinis 10 s | 1.826 | 99,2% [98,8; 99,6] | – |

- **C2 terbukti di 14 data:** P2 mengalarmkan 81–100% window non-AF ≥ 120 bpm di setiap data (13 dari 14 ≥ 93%).
- **Biaya D-1 yang harus ditulis:** di Holter AF/ambulatori (SHDB-AF 44%, CPSC 25%, NSRDB 22%, LTAFDB 21%) alarmnya jauh lebih tinggi
  daripada di EKG klinis 10 s (3–12%). Gerbang bentuk gelombang memperbaiki, tetapi tidak menyelesaikan, ritme cepat di Holter.
- "Non-AF" di Holter mencakup semua ritme non-AF (ektopik, SVTA), bukan hanya sinus takikardia. Label sinus takikardia hanya ada di
  Chapman, Georgia, PTB-XL.
- PTB-XL dan Icentia11k (subset v13) ikut dalam kurva pemilihan D-1; baris Icentia di sini berasal dari segmen v16.7 (lain).

### C. Pemeriksaan klinisi

- Gambar 20 strip EKG latihan ≥ 120 bpm sudah dibuat oleh `cek_gelombang_p.py` (`cache/publikasi/paper2/gelombang_p/`).
- Minta satu klinisi (dokter jantung atau dokter umum terlatih EKG) menilai ritme tanpa melihat penilaian AI di `penilaian_gelombang_p.json`.
  Hasilnya mengubah "presumed sinus tachycardia" menjadi "verified on a random sample" (atau menemukan masalah lebih awal).
- IOP tidak mewajibkan dokter sebagai penulis. IOP memakai kriteria ICMJE: penulis harus memenuhi keempatnya (kontribusi desain atau
  analisis, merevisi naskah, menyetujui versi akhir, bertanggung jawab atas seluruh isi). Klinisi yang hanya menilai strip cukup disebut di
  *Acknowledgements* (dengan izinnya). Menambahkannya sebagai penulis hanya demi kredibilitas termasuk *guest authorship*.
- Tanpa klinisi sama sekali: pertahankan kata "presumed sinus tachycardia" dan butir batasannya. Jangan memakai penilaian AI di
  `penilaian_gelombang_p.json` sebagai bukti.

### D. Penelusuran literatur terdokumentasi

**Selesai sebagian (29 Nov 2026):** PubMed, 4 kueri, 47 hasil, tercatat di `catatan_literatur.md` §3.1 (`jurnal/pubmed_cari.py`,
`jurnal/pubmed_2026-11-29.json`). Tidak ada studi yang mengukur alarm model RR hasil latih AFDB pada sinus takikardia. Kandidat baru:
Nakano 2026 (model RR wearable, divalidasi eksternal di AFDB tanpa uji sinus takikardia), Ivanovic 2019 (RR → AF/AFL/SR). Sisa: Google
Scholar/Scopus, cek DOI kandidat baru ke CrossRef.

Rencana awal:

- Kueri PubMed dan Scopus (atau Google Scholar bila Scopus tidak bisa diakses) untuk "RR interval" × "atrial fibrillation/flutter" ×
  "sinus tachycardia/exercise/false positive" × "MIT-BIH AFDB". Catat tanggal, kueri, jumlah hasil, dan yang relevan di
  `catatan_literatur.md`.
- Tujuannya mendukung atau mengoreksi kalimat "We found no study that quantified ...". Kandidat terdekat yang sudah diketahui: Sanjana 2020,
  Genzoni 2020 (PPG).

### Tidak dikerjakan

- Training varian RR atau arsitektur baru (AGENTS.md: jalur RR sudah habis).
- Menyetel ulang ambang D-1 atau durasi aturan. Ambang baru hanya dari data perangkat.
- Rekaman perangkat SIHEDAF. Ini bukti terkuat, tetapi butuh izin etik dan rekrutmen; ditulis sebagai batasan dan langkah berikutnya.

## 6. Urutan kerja

1. Keputusan pemilik repo: paper 2 ke ICIMPACT atau jurnal; jurnal target; klinisi; daftar penulis.
2. ~~Rancangan analisis A dikunci (hash ke `logs/`), lalu A dan B dijalankan dari cache.~~ **Selesai 29 Nov 2026.** Unduh Chapman
   selektif hanya bila D-1 di Chapman diputuskan perlu.
3. Kirim strip ke klinisi (C, opsional). Penelusuran PubMed (D) selesai; sisa Google Scholar/Scopus dan cek DOI.
4. ~~Perluas angka (makro baru + `assert`), tabel dan gambar baru.~~ **Selesai 29 Nov 2026** (`jurnal/angka_jurnal.py`; Gambar 1
   desain studi diganti Tabel 1 matriks peran).
5. ~~Tulis ulang naskah.~~ **Draf pertama selesai 29 Nov 2026** (`jurnal/main.tex`, `article` 12 pt, natbib Harvard karena PMEA
   mewajibkannya; template IOP opsional).
6. ~~Review internal putaran 1.~~ **Selesai 29 Nov 2026**; perbaikan dan sisa pekerjaan dicatat di README paper 2 ("Versi jurnal: draf
   pertama dan review internal").
7. Pernyataan kode dan data: data turunan Icentia11k tidak dirilis (CC BY-NC-SA); keputusan pemilik repo soal rilis kode.
8. Pernyataan wajib IOP:
   - **Etik:** wajib untuk penelitian dengan subjek manusia. Semua data di sini publik dan terdeidentifikasi, jadi tuliskan bahwa
     persetujuan etik tidak diperlukan dan alasannya (atau lampirkan surat pembebasan dari komisi etik kampus bila kampus mensyaratkan;
     tanyakan dulu). Di jurnal double-anonymous, pernyataan ini diisi di sistem submisi, bukan di naskah.
   - **Penggunaan AI:** pernyataan terpisah wajib bila alat AI berkontribusi material pada kode, analisis, atau penulisan naskah (sebut
     alat, penggunaannya, dan cara penulis memverifikasi). Proyek ini memakai asisten AI untuk kode, analisis, dan draf, jadi pernyataan ini
     perlu. Penggunaan yang tidak diungkapkan bisa berujung penarikan artikel.

## 7. Risiko

| Risiko | Penanganan |
|---|---|
| Naskah menjadi "dua paper dalam satu" (titik buta + detektor D-1) | Klaim utama tetap titik buta dan biaya mitigasi; detail validasi D-1 per dataset ke supplementary |
| Hasil A membalik klaim trade-off | **Tidak terjadi** (29 Nov 2026): trade-off berlaku di Chapman, Georgia, PTB-XL. Risiko baru: reviewer membaca "P2 mendeteksi flutter" sebagai keunggulan; tulis bahwa itu efek samping dari mengalarmkan semua ritme cepat-teratur |
| Reviewer mempertanyakan praregistrasi internal | Tulis apa adanya: rancangan dikunci dengan hash SHA-256 di log internal, bukan registri publik |
| Label eksternal tidak sama dengan AFDB (Ningbo AFL, Georgia label per rekaman) | Laporkan per sumber; cek detak dan CV per label seperti v8/v10 |
| Waktu review lama | Preprint arXiv boleh untuk PMEA dan Elsevier; tidak bentrok dengan review |

## Pembaruan 2 Desember 2026

Paper 1 akan dikirim ke *Physiological Measurement* (lihat `../paper1/jurnal/`). Karena itu, bila HISS menolak paper 2,
cadangannya pindah ke **BSPC**, supaya kedua naskah tidak berada di PMEA bersamaan. Versi PMEA paper 2 (`jurnal/`) tetap disimpan
sebagai bahan.
