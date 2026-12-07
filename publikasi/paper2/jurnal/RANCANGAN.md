# Rancangan analisis tambahan versi jurnal paper 2 (dikunci 29 November 2026)

Dikunci **sebelum** keluaran model (P2, D-0, D-1) pada subset di bawah dihitung. Yang sudah dilihat sebelum penguncian hanya deskripsi
data: jumlah window/EKG AFL dan sebaran detak/CV-nya (29 Nov 2026), plus hasil lama yang disebut di bagian 4. SHA-256 berkas ini dicatat
di `logs/paper2_jurnal_praregistrasi.log`. Perubahan setelah penguncian ditulis di bagian 6, tidak menimpa teks di atasnya.

Semua dari cache atau data lokal, **tanpa training dan tanpa penyetelan**. Sistem:

| Sistem | Keputusan | Sumber |
|---|---|---|
| **P2** | Paket v3.1 (`v3.1_kalibrasi_produksi/model_export`, bias paket), argmax 3 kelas; alarm = AF atau AFL | `p31` di cache v15/v16.x; Chapman dihitung ulang dari X/M `cache/v8/chapman_windows.npz` |
| D-0 | ECGFounder 1-lead zero-shot, AF bila d1 > 0 | `d1` cache v16.4; PTB-XL dari logit `cache/v13/ptbxl_50hz.npz` lewat `v16.tahap1` |
| **D-1** | Sama, AF bila d1 > −1 | idem |

## 1. Analisis A — flutter cepat dan teratur di luar AFDB

**Pertanyaan.** Di AFDB, P2 mengalarmkan 100% window flutter 2:1 rekaman 08378, sedangkan D-0 0/306 (paper 2). Apakah keunggulan P2 ini
berlaku untuk flutter cepat dan teratur di data lain, atau khas AFDB?

**Definisi primer "cepat dan teratur"** (dari fenotipe AFL AFDB: median 139 bpm, CV 0,03; `cache/v8/ringkasan.json` →
`afl_label_check`): detak window ≥ 120 bpm **dan** CV interval RR < 0,08. Detak dan CV dari interval RR detektor 50 Hz window yang sama.

**Data primer** (satu window 10 s per EKG; window yang lolos cek kualitas perangkat):

| Data | Label AFL | Unit bootstrap | Sistem |
|---|---|---|---|
| Chapman–Shaoxing (JS00001–JS10646) | `rhythm == "AFL"`, label dokter | pasien (= rekaman) | P2 saja (sinyal mentah tidak ada di lokal; D-1 tidak dihitung) |
| Georgia (Challenge 2021, lead I) | `afl` (SNOMED, tingkat rekaman) | rekaman | P2, D-0, D-1 |
| PTB-XL (lead I, 100 Hz) | `y == 2` (AFLT) | `patient_id` | P2, D-0, D-1 |

Detak/CV PTB-XL tidak ada di cache: dihitung ulang dengan `hrv_core.signal_to_windows` pada EKG AFL yang sama, dan `p31` hasil hitung ulang
di-assert sama dengan `cache/v15/ptbxl.npz`.

**Data sekunder (deskriptif, tanpa hipotesis):** Chapman–Ningbo (label AFL tidak andal, v8), MIT-BIH (rekaman 202/203/222; CV tidak
tersimpan, hanya filter detak), CPSC 2021 (2 subjek).

**Metrik** per data dan gabungan data primer:
- fraksi alarm (AF atau AFL), dan untuk P2 juga fraksi kelas AFL dan kelas Normal;
- CI 95% bootstrap unit 2.000×, seed 2026, berstrata per data untuk gabungan;
- selisih berpasangan P2 − D-1 (Georgia + PTB-XL, unit yang sama), P(Δ > 0).

**Hipotesis**
- **H-A1:** fraksi alarm P2 pada gabungan data primer ≥ 0,80 (keunggulan 08378 berlaku umum).
- **H-A2:** alarm P2 > D-1 pada Georgia + PTB-XL, P(Δ > 0) ≥ 0,95.

**Aturan tafsir** (ditetapkan sekarang):
- H-A1 dan H-A2 lolos → trade-off "gerbang bentuk gelombang kehilangan flutter 2:1" berlaku di luar AFDB.
- Alarm P2 gabungan < 0,50 → keunggulan P2 di flutter 2:1 ditulis sebagai **khas AFDB/08378**. Klaim trade-off di naskah dipersempit.
- Di antara keduanya → tidak meyakinkan; dilaporkan apa adanya.

**Sensitivitas (dilaporkan, bukan penentu):**
- definisi ketat: 120–170 bpm dan CV < 0,05;
- semua AFL tanpa filter detak/CV;
- Georgia tanpa window berartefak (`artefak`).

## 2. Analisis B — alarm per pita detak lintas dataset (deskriptif)

Tanpa hipotesis; menyeragamkan angka yang sudah tersebar di v16.2–v16.9.

- **Data:** sepuluh dataset pemuat `v16.9_sinus_bradikardia.bradikardia.muat` (LTAFDB, MIT-BIH, CPSC 2021, NSRDB, EDB, SHDB-AF, afpdb,
  incartdb, svdb, Icentia11k), plus Georgia (v16.4), CinC 2017 (v16.3), PTB-XL (v15 + v13), Chapman–Shaoxing + Ningbo (P2 saja).
- **Window:** non-AF (label 2 kelas = 0) yang lolos cek kualitas. svdb tidak punya anotasi ritme (deskriptif).
- **Pita detak:** < 100, 100–110, 110–120, 120–140, ≥ 140 bpm.
- **Metrik:** fraksi window yang dialarmkan P2 dan D-1 per pita, CI 95% bootstrap unit (subjek bila ada, selain itu rekaman), 2.000×,
  seed 2026. Tanpa aturan durasi (window), supaya bisa dibandingkan antar data.
- **Paritas (assert):** angka yang sudah tercatat harus tereproduksi: CPSC 2021 per pita (v16.2, label resmi), non-AF ≥ 120 bpm CinC 2017
  (v16.3), Georgia dan NSRDB ≥ 120 bpm (v16.4), ST Chapman ≥ 120 bpm P2 = 99,2% dari 1.743 (paper 2).
- **Catatan peran data:** PTB-XL dan Icentia11k (subset v10/v13) ikut dalam kurva yang dipakai memilih ambang D-1 (v16.1), jadi D-1 di
  kedua data itu bukan uji independen. Icentia11k di v16.7 (pemuat v16.9) memakai segmen/pasien lain.

## 3. Yang tidak dikerjakan

- Mengunduh sinyal Chapman untuk D-1 (keputusan pemilik repo; bisa ditambah sebagai amandemen).
- Mengubah ambang, aturan, atau model apa pun.
- Analisis A pada AFDB (sudah ada di paper 2: 08378 dan seluruh AFL AFDB).

## 4. Hasil lama yang sudah pernah dilihat (jadi A tidak sepenuhnya buta)

- v8: `afl_bands` Chapman–Shaoxing (fraksi kelas AFL per pita detak, termasuk paket v3.1).
- v16.1: AFL PTB-XL semua (D-0 36%, v3.1 92%).
- v16.4 (eksplorasi setelah hasil): 167 EKG AF/AFL Georgia dengan CV < 0,08 terdeteksi v3.1 0,293 dan D-1 0,180 (gabungan AF + AFL).
- v16.2: AFL CPSC 2021 (144 window, 2 subjek) dialarmkan D-1 92%, v3.1 98%.

Karena itu A dilaporkan sebagai **analisis sekunder yang dikunci**, bukan konfirmasi independen.

## 5. Keluaran

- Kode: `publikasi/paper2/jurnal/analisis.py` (fungsi `analisis_a`, `analisis_b`), hanya membaca cache/data lokal.
- Hasil: `cache/publikasi/paper2/jurnal/a.json`, `b.json`; log di `logs/paper2_jurnal_*.log`.

## 6. Perubahan setelah penguncian

**Amandemen 29 November 2026 (setelah hasil, dari review internal; bagian 1–5 tidak berubah):**

- **Penyimpangan:** data sekunder CPSC 2021 tidak dihitung di `analisis.py`. Naskah memakai angka v16.2 yang sudah ada (144 window AFL
  dari 2 subjek; alarm D-1 92%, paket v3.1 98%), tanpa filter detak/CV.
- MIT-BIH (sekunder) dilaporkan: 9 window ≥ 120 bpm dari 2 subjek (terlalu kecil untuk ditafsirkan).
- Georgia tanpa artefak: tidak ada window berartefak di subset primer, jadi hasilnya sama.
- PTB-XL (data primer H-A2) ikut dalam kurva pemilihan ambang D-1 (v16.1). Ini menguntungkan D-1, jadi H-A2 konservatif terhadap
  kesimpulan "D-1 kehilangan flutter cepat".
- Yang sudah dilihat sebelum penguncian (bagian 4) termasuk `afl_bands` v8: fraksi kelas AFL paket v3.1 per pita detak di
  Chapman–Shaoxing, yang dekat dengan luaran primer P2. Ini disebut di naskah.
- Batas bawah CI untuk sel 100% dilaporkan dengan interval eksak Clopper–Pearson (satu sisi 97,5%), karena CI bootstrap merosot.
