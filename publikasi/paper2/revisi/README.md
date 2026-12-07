# Analisis revisi paper 2 (HISS)

Analisis tambahan untuk menjawab keberatan reviewer yang sudah diantisipasi (review internal dan GPT). Disiapkan setelah naskah
dikirim ke HISS (29 November 2026); **naskah belum diubah**. Rancangan dikunci sebelum keluaran dihitung:
[RANCANGAN.md](RANCANGAN.md) (SHA-256 di `logs/paper2_revisi_praregistrasi.log`). Rincian implementasi dan satu tambahan post-hoc
ada di bagian 6 rancangan. R5 (bias nested, butuh training) ada di [`v18_bias_nested/`](../../../v18_bias_nested/README.md).

Sistem: **P2** = MicroTransformer + bias (paket v3.1; AFDB: OOF + bias cross-fit), **D-1** = gerbang ECGFounder (d1 > −1),
**S1** = D-1 + aturan episode 30 s, **R** = P2 + aturan 30 s, **COSEn** = Lake & Moorman 2011 (AF bila > −1,4).
Angka dalam persen dengan CI 95% bootstrap unit (subjek/rekaman/pasien) 2.000×, seed 2026, kecuali disebut lain.

## Cara menjalankan (dari root repo, ±8 menit CPU; bisa dilanjutkan)

```bash
python publikasi/paper2/revisi/analisis_revisi.py               # r1 r2 r3 r4
python publikasi/paper2/revisi/analisis_revisi.py r4_rincian    # tambahan post-hoc R4
```

Keluaran di `cache/publikasi/paper2/revisi/` (`r1.json` … `r4.json`, `r4_rincian.json`, serta cache antara `georgia_xm.npz` dan
`ptbxl_xm.npz`), log di `logs/paper2_revisi_*.log`. Pemuat data diimpor dari analisis jurnal paper 2 (→ v16.3–v16.9, v16, v13, v8) dan
v3.2. Paritas yang di-`assert`:
- R1: jumlah window dan alarm P2 non-AF ≥ 120 bpm sama dengan analisis B di 13 data; AFDB sama dengan v3.2.
- Georgia dan PTB-XL: awal window, detak, dan CV yang dihitung ulang sama dengan cache.
- R4: Se episode definisi naskah sama dengan `episode.metrik` v16.5.

Dijalankan 29 November 2026 (Linux lokal).

## Ringkasan

| | Pertanyaan | Jawaban |
|---|---|---|
| R1 | Apakah batas detak ("tanpa keputusan di atas X bpm") menyelesaikan masalah? | **Sebagian.** Di tujuh data Holter/wearable (AFDB, LTAFDB, MIT-BIH, CPSC 2021, NSRDB, SHDB-AF, Icentia11k), batas 120 bpm hanya menghapus 1–6% alarm non-AF P2, karena sebagian besar alarm palsu P2 terjadi di bawah 120 bpm (EDB 26%, INCART 12%). Di Georgia dan Chapman (EKG klinis 10 s) batas ini menghapus 38–42%. Biayanya: 0–20% window AF yang terdeteksi kehilangan keputusan, dan **semua** flutter cepat-teratur ikut tanpa keputusan (57% pada 140 bpm, 30% pada 150 bpm) |
| R2 | Apakah RR 10 s memang tidak bisa membedakan flutter cepat dari sinus takikardia? | **Informasi parsial** (tafsir yang dikunci): AUROC lintas data 0,75–0,79 pada pita 130–160 bpm. Bukan "informasi tidak ada", juga bukan "hanya soal komposisi data AFDB" |
| R3 | Apakah detektor RR yang sudah terbit dan tidak kami latih juga gagal? | COSEn hampir tidak mengalarmkan sinus takikardia (6–11% vs P2 98–99%), sensitivitas AFIB setara P2, tetapi **hampir tidak mendeteksi flutter cepat-teratur** (3–8% vs P2 100%). Trade-off yang sama muncul pada detektor independen |
| R4 | Berapa sensitivitas episode terhadap episode anotasi, tanpa cek kualitas? | S1: 0,86–0,95 (definisi naskah 0,91–0,98). Episode yang terlewat terutama berdurasi 30–60 s. S1 ≥ R di LTAFDB, MIT-BIH, CPSC 2021, Icentia11k, tetapi **di bawah R di AFDB dan SHDB-AF** (−4,2 dan −2,3 poin) |
| R5 | Apakah kebocoran pemilihan bias mengubah angka AFDB? | **Tidak.** ΔMacro-F1 −0,002 (−0,007 s.d. 0,011); alarm Normal ≥ 120 bpm 95,2% → 93,6%; 08378 tetap 100% |

## R1. Batas detak

Manfaat = alarm P2 pada window non-AF yang hilang (detak ≥ X) dibagi semua alarm non-AF. Biaya = window AF/AFL yang terdeteksi P2 dan
kehilangan keputusan (detak ≥ X). "Alarm non-AF" = fraksi window non-AF yang dialarmkan P2 tanpa batas.

| Data | Alarm non-AF | Manfaat 120 | Biaya AF 120 | Manfaat 140 | Biaya AF 140 | Manfaat 150 | Biaya AF 150 |
|---|---|---|---|---|---|---|---|
| AFDB (OOF) | 7,6 (3,1–14,9) | 1,3 (0,5–2,8) | 7,9 (3,4–13,2) | 0,0 (0,0–0,1) | 1,6 (0,5–3,5) | 0,0 (0,0–0,1) | 0,5 (0,1–1,3) |
| LTAFDB | 8,5 (5,5–12,2) | 6,3 (3,3–10,3) | 8,4 (5,1–12,6) | 0,3 (0,1–0,8) | 2,1 (0,8–3,9) | 0,2 (0,0–0,6) | 0,8 (0,2–1,7) |
| MIT-BIH | 14,3 (8,6–21,0) | 1,0 (0,1–2,7) | 1,2 (0,0–3,4) | 0,4 (0,0–1,6) | 0,0 (0,0–0,0) | 0,4 (0,0–1,6) | 0,0 (0,0–0,0) |
| CPSC 2021 | 14,7 (10,4–19,9) | 1,4 (0,3–2,7) | 2,4 (0,9–4,9) | 0,3 (0,0–0,9) | 0,3 (0,1–0,8) | 0,3 (0,0–0,9) | 0,1 (0,0–0,3) |
| NSRDB | 15,0 (10,9–20,0) | 2,6 (1,6–4,1) | – | 0,1 (0,0–0,3) | – | 0,0 (0,0–0,0) | – |
| EDB | 5,8 (3,9–8,4) | 26,0 (8,4–44,4) | 99,2ᵃ | 1,9 (0,3–3,5) | 19,0ᵃ | 0,4 (0,0–1,0) | 2,8ᵃ |
| SHDB-AF | 7,7 (5,1–10,5) | 3,9 (1,8–6,7) | 13,8 (8,3–21,3) | 0,7 (0,0–1,9) | 5,4 (1,9–11,1) | 0,4 (0,0–1,2) | 2,8 (0,6–7,1) |
| AFPDB | 7,1 (4,9–9,7) | 5,2 (0,3–13,6) | – | 0,0 (0,0–0,1) | – | 0,0 (0,0–0,1) | – |
| INCART | 21,3 (14,6–28,3) | 12,2 (2,7–21,2) | 0,0 (0,0–0,0) | 1,6 (0,1–4,0) | 0,0 (0,0–0,0) | 0,7 (0,0–1,9) | 0,0 (0,0–0,0) |
| Icentia11k | 7,9 (6,3–9,6) | 2,4 (0,7–4,9) | 3,9 (2,4–5,8) | 0,1 (0,0–0,2) | 0,5 (0,3–0,9) | 0,0 (0,0–0,1) | 0,1 (0,0–0,2) |
| Georgia | 12,3 (11,6–12,9) | 38,2 (35,3–40,8) | 12,9 (10,2–15,6) | 9,6 (8,0–11,3) | 4,5 (2,9–6,3) | 5,2 (4,1–6,5) | 2,0 (0,9–3,2) |
| CinC 2017 | 11,4 (10,8–12,0) | 12,2 (10,1–14,6) | 15,7 (13,0–18,7) | 5,3 (3,7–6,9) | 3,7 (2,5–5,2) | 3,2 (2,0–4,5) | 1,2 (0,6–1,8) |
| PTB-XL | 6,5 (6,1–6,8) | 7,1 (5,7–8,6) | 13,4 (11,5–15,5) | 0,2 (0,0–0,4) | 5,1 (3,9–6,4) | 0,1 (0,0–0,2) | 2,2 (1,3–3,2) |
| Chapman | 13,5 (13,1–13,9) | 41,9 (40,4–43,4) | 19,8 (18,9–20,6) | 11,7 (10,8–12,7) | 7,9 (7,3–8,4) | 6,8 (6,0–7,5) | 3,6 (3,2–4,0) |

ᵃ EDB: 247 window AF dari satu subjek (CI tidak bisa dihitung). Hasil X = 100 bpm ada di `r1.json`.

Flutter yang kehilangan keputusan (% EKG, gabungan Chapman–Shaoxing, Georgia, PTB-XL):

| | n EKG | X = 100 | 120 | 140 | 150 |
|---|---|---|---|---|---|
| Flutter cepat-teratur (definisi primer analisis A: ≥ 120 bpm, CV < 0,08) | 155 | 100 | 100 | 56,8 (48,4–65,2) | 29,7 (22,6–37,3) |
| Semua EKG flutter berlabel | 636 | 57,7 (53,9–61,5) | 39,0 (35,5–42,9) | 20,0 (17,0–23,1) | 9,9 (7,7–12,2) |
| Window flutter 08378 (AFDB, 306 window) | | 100 | 100 | 16,0 | 0 |

Catatan: nilai 100% pada X ≤ 120 untuk flutter cepat-teratur terjadi karena definisinya (≥ 120 bpm), bukan temuan.

## R2. Keterpisahan RR: flutter berlabel vs sinus takikardia berlabel

Satu window per EKG, detak ≥ 120 bpm. Model: regresi logistik L2 (C = 1), 16 fitur HRV terstandardisasi, atau detak saja. AUROC (CI 95%
bootstrap unit). "Dalam data" = CV 5-fold berkelompok per unit; "lintas data" = dilatih di dua data lain.

Pita 130–160 bpm (dasar tafsir yang dikunci):

| Data uji | AFL / ST | Detak median AFL / ST | Dalam data, semua fitur | Dalam data, detak | Lintas data, semua fitur | Lintas data, detak |
|---|---|---|---|---|---|---|
| Chapman–Shaoxing | 109 / 770 | 142 / 137 | 0,73 (0,67–0,79) | 0,65 (0,59–0,70) | **0,75 (0,70–0,80)** | 0,65 (0,60–0,70) |
| Georgia | 23 / 164 | 143 / 136 | 0,70 (0,58–0,82) | 0,66 (0,55–0,77) | **0,77 (0,67–0,87)** | 0,67 (0,57–0,78) |
| PTB-XL | 26 / 16 | 142 / 134 | 0,73 (0,56–0,89) | 0,81 (0,65–0,94) | **0,79 (0,63–0,93)** | 0,83 (0,68–0,96) |

Semua ≥ 120 bpm:

| Data uji | AFL / ST | Detak median AFL / ST | Dalam data, semua fitur | Dalam data, detak | Lintas data, semua fitur | Lintas data, detak |
|---|---|---|---|---|---|---|
| Chapman–Shaoxing | 170 / 1.743 | 141 / 131 | 0,77 (0,73–0,81) | 0,65 (0,61–0,69) | 0,76 (0,72–0,80) | 0,65 (0,61–0,69) |
| Georgia | 42 / 360 | 137 / 130 | 0,77 (0,68–0,84) | 0,64 (0,54–0,73) | 0,81 (0,73–0,88) | 0,65 (0,56–0,74) |
| PTB-XL | 36 / 83 | 140 / 125 | 0,89 (0,82–0,96) | 0,90 (0,82–0,97) | 0,88 (0,79–0,96) | 0,90 (0,84–0,97) |

Fitur tunggal terkuat (gabungan tiga data, 130–160 bpm): COSEn 0,70 (0,66–0,75; AFL lebih tinggi), median IBI 0,30, SD1/RMSSD 0,68.
**Tafsir yang dikunci:** ketiga uji lintas data di antara 0,70 dan 0,90 → RR 10 s memuat **informasi parsial**. Di Chapman dan Georgia,
fitur RR menambah informasi di atas detak (0,75–0,77 vs 0,65–0,67). Di PTB-XL, detak saja sudah setara, tetapi sampelnya kecil (16 ST
pada pita ini). Label "AFL" di data klinis mencakup blok bervariasi, jadi sebagian keterpisahan berasal dari flutter yang tidak teratur.
Flutter 2:1 yang benar-benar teratur tetap tidak terpisahkan dari ST oleh RR (lihat R3).

## R3. COSEn sebagai detektor RR independen

Uji sintetis (generator dan seed v3.2): COSEn **tidak pernah** menyebut ritme teratur 60–170 bpm sebagai AF pada keempat jenis variasi.
Ambang P2: 115 bpm. Fraksi bukan-AF terendah 54%, pada Gauss sd 20 ms dan 170 bpm.

| Kelompok (window / unit) | COSEn | P2 | D-1 |
|---|---|---|---|
| AFDB Normal (99.000 / 21) | 10,3 (4,7–17,7) | 7,6 (3,1–14,9) | 0,8 (0,4–1,2) |
| AFDB Normal ≥ 120 bpm (100 / 7) | 62,0 (34,1–92,3) | 95,2 (85,2–99,0) | 47,0 (17,0–75,6) |
| AFDB AFIB (65.826 / 23) | 94,0 (88,3–97,7) | 93,5 (90,9–96,3) | 94,7 (90,7–98,0) |
| AFDB AFL (1.152 / 7) | 7,2 (0,9–10,0) | 85,2 (62,9–99,2) | 27,2 (1,9–42,4) |
| AFDB AFL 08378 (306 / 1) | 0,0 | 100,0 | 0,0 |
| ST klinis ≥ 120 bpm: Chapman (1.743) | 7,5 (6,2–8,7) | 99,2 (98,8–99,6) | – |
| ST klinis ≥ 120 bpm: Georgia (360) | 7,2 (4,7–10,0) | 99,2 (98,1–100,0) | 2,5 (1,1–4,2) |
| ST klinis ≥ 120 bpm: PTB-XL (83 / 80) | 6,0 (1,2–11,2) | 97,6 (93,9–100,0) | 3,6 (0,0–8,3) |
| Latihan fisik ≥ 120 bpm, mode perangkat (2.189 / 41) | 10,6 (5,7–16,9) | 98,4 (96,5–99,6) | 0,5 (0,1–0,9) |
| Flutter cepat-teratur: Chapman (98) | 3,1 (0,0–7,1) | 100,0 | – |
| Flutter cepat-teratur: Georgia (26) | 7,7 (0,0–19,2) | 100,0 | 38,5 (19,2–57,7) |
| Flutter cepat-teratur: PTB-XL (31 / 24) | 6,5 (0,0–17,9) | 100,0 | 38,7 (21,4–57,1) |
| AFIB berlabel: Georgia (555) | 73,3 (69,7–76,9) | 80,0 (76,8–83,2) | 73,7 (70,1–77,5) |
| AFIB berlabel: PTB-XL (1.443 / 1.185) | 92,6 (91,1–94,1) | 91,7 (90,1–93,1) | 92,6 (91,1–94,0) |
| AFL berlabel: Georgia (170) | 42,9 (35,9–50,6) | 67,1 (60,0–73,5) | 60,6 (52,9–67,6) |
| AFL berlabel: PTB-XL (50 / 39) | 12,0 (3,8–22,0) | 92,0 (83,3–98,2) | 50,0 (34,0–65,3) |

COSEn tak terdefinisi pada 440 window AFDB dan ≤ 6 EKG eksternal (dihitung "bukan AF"). Selisih berpasangan ada di `r3.json`.
Pelajarannya: detektor ketidakteraturan yang terbit dan tidak kami setel menghindari alarm sinus takikardia karena tidak mendeteksi
flutter teratur. P2 mendeteksi flutter teratur karena mengalarmkan ritme cepat-teratur. Trade-off naskah tidak khas model kami.

## R4. Sensitivitas episode terhadap episode anotasi

Episode anotasi = interval AF/AFL dari label ritme asli (CPSC 2021: konvensi resmi), digabung bila bersambung, durasi ≥ 30 s, tanpa
memandang cek kualitas. Terdeteksi bila tumpang tindih dengan satu episode alarm (window analisis naskah). Alarm palsu = menit alarm di
luar AF anotasi per jam non-AF.

| Data | Episode naskah / anotasi | Waktu AF tertutup window | Se S1 naskah | Se S1 anotasi | Se R naskah | Se R anotasi | Palsu S1 (menit/jam) | Palsu R (menit/jam) |
|---|---|---|---|---|---|---|---|---|
| AFDB | 633 / 222 | 99,0 (98,3–99,5) | 92,7 (89,3–96,3) | 91,4 (80,3–95,9) | 94,7 (91,6–98,0) | 95,7 (88,4–98,5) | 0,16 (0,06–0,29) | 2,41 (0,61–5,68) |
| LTAFDB | 4.347 / 2.654 | 96,4 (95,2–97,4) | 94,1 (91,1–96,7) | 86,6 (81,3–89,6) | 92,2 (88,7–95,7) | 86,3 (82,5–89,4) | 0,84 (0,17–1,79) | 1,52 (0,72–2,48) |
| MIT-BIH | 44 / 45 | 90,8 (79,7–95,9) | 97,7 (92,0–100,0) | 88,9 (80,9–97,7) | 88,6 (78,7–100,0) | 80,0 (67,2–97,4) | 0,10 (0,00–0,24) | 3,08 (0,98–5,74) |
| CPSC 2021 | 1.828 / 649 | 96,4 (94,4–98,0) | 91,1 (86,8–95,6) | 95,1 (92,1–97,6) | 89,2 (85,8–93,6) | 94,5 (91,5–97,1) | 1,27 (0,17–3,06) | 3,98 (2,14–6,32) |
| SHDB-AF | 1.648 / 482 | 97,9 (95,7–99,3) | 94,2 (89,6–97,7) | 90,7 (86,8–95,6) | 86,5 (71,3–98,1) | 92,9 (89,3–96,9) | 1,38 (0,56–2,37) | 2,42 (1,39–3,61) |
| INCART | 4 / 3 | 99,4 (90,6–99,7) | 100 | 100 | 100 | 100 | 0,47 (0,04–1,21) | 5,71 (2,85–9,19) |
| Icentia11k (kelompok AF) | 3.975 / 3.839 | 91,2 (89,6–92,5) | 94,0 (91,7–96,0) | 85,8 (83,1–88,1) | 89,9 (87,1–92,4) | 82,9 (79,8–85,7) | 0,05 (0,00–0,14) | 0,72 (0,32–1,22) |

Selisih berpasangan S1 − R terhadap episode anotasi:

| Data | Poin | CI 95% | P(Δ > 0) |
|---|---|---|---|
| AFDB | −4,2 | −10,3 s.d. −0,8 | 0,01 |
| LTAFDB | +0,3 | −3,3 s.d. +3,2 | 0,54 |
| MIT-BIH | +8,9 | 0,0 s.d. +15,3 | 0,91 |
| CPSC 2021 | +0,6 | −0,3 s.d. +1,5 | 0,87 |
| SHDB-AF | −2,3 | −5,0 s.d. 0,0 | 0,02 |
| Icentia11k | +2,9 | +1,3 s.d. +4,5 | 1,00 |

Durasi alarm palsu per jam non-AF S1 lebih rendah dari R di semua data (P(Δ > 0) ≤ 0,04).

**Rincian post-hoc** (`r4_rincian.json`; Se S1 / R, persen):

| Data | Episode 30–60 s | Episode ≥ 120 s | Tanpa window analisis | Rentang window < 30 s | Dapat dinilai: Se S1 / R |
|---|---|---|---|---|---|
| AFDB | 38: 79 / 88 | 123: 95 / 97 | 0 | 7 | 215: 94,4 / 98,0 |
| LTAFDB | 910: 72 / 70 | 1.121: 97 / 97 | 14 | 205 | 2.435: 94,4 / 94,0 |
| MIT-BIH | 16: 75 / 50 | 22: 100 / 100 | 0 | 5 | 40: 100 / 90,0 |
| CPSC 2021 | 93: 82 / 76 | 471: 99 / 99 | 0 | 20 | 629: 98,1 / 97,5 |
| SHDB-AF | 118: 76 / 77 | 274: 96 / 99 | 4 | 21 | 457: 95,6 / 98,0 |
| Icentia11k | 1.447: 72 / 67 | 1.387: 96 / 94 | 28 | 345 | 3.466: 95,0 / 91,8 |

Bacaan:
1. Cek kualitas jarang menghapus episode seluruhnya (≤ 28 episode per data, ≤ 0,8%). Ia lebih sering memecah satu episode panjang menjadi
   beberapa episode referensi. Karena itu definisi naskah menghitung episode lebih banyak (mis. AFDB 633 vs 222).
2. Penurunan Se terhadap episode anotasi berasal dari episode pendek (30–60 s). Sebagian (3–11% episode anotasi) tidak punya rentang window analisis
   ≥ 30 s di dalamnya, karena window yang melintasi batas label dibuang dari analisis naskah dan karena cek kualitas. Untuk episode
   ≥ 120 s, Se 94–100%.
3. Klaim naskah "S1 ≥ R di semua data terkunci dengan lebih dari beberapa episode" hanya berlaku untuk definisi naskah. Terhadap episode
   anotasi, S1 sedikit di bawah R di SHDB-AF (data terkunci) dan AFDB. Bila reviewer bertanya, naskah perlu menyebut ini.

## Usulan untuk jawaban reviewer (bila diminta)

- R1: tambahkan batas detak sebagai mitigasi pembanding di bagian trade-off. Batas detak murah, tetapi di sebagian besar data
  Holter/wearable hanya menghapus sedikit alarm palsu, dan ia membuang flutter cepat-teratur, kelas yang membuat P2 unggul.
- R2 dan R3: tambahkan sebagai analisis pendukung bahwa masalahnya bukan arsitektur saja. Informasi RR 10 s parsial, dan detektor
  ketidakteraturan independen menunjukkan trade-off yang sama dari sisi sebaliknya.
- R4: laporkan Se terhadap episode anotasi di samping definisi naskah dan perlunak kalimat S1 ≥ R.
- R5: laporkan sebagai analisis sensitivitas; angka AFDB tidak berubah.
