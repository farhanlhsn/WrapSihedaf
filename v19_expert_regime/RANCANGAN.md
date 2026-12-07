# Rancangan v19: expert per regime ritme, tahap G (gerbang) — sinus takikardia vs flutter cepat-teratur

Tanggal: 7 Desember 2026. Status: **dikunci sebelum embedding Chapman dan Georgia dihitung dan sebelum probe mana pun dilatih**
(sha256 dan waktu di `logs/v19_praregistrasi.log`). Bagian 2–7 tidak diubah setelah hasil keluar; penyimpangan ditulis di bagian 9.

## 1. Latar

Paper 2 (HISS, sedang ditinjau) dan analisis A versi jurnalnya menunjukkan trade-off yang belum diselesaikan sistem SIHEDAF mana pun:

| Sistem | Flutter cepat-teratur dialarmkan | Non-AF ≥ 120 bpm dialarmkan |
|---|---|---|
| P2 (paket v3.1, RR) | 77,4% (155 EKG, Chapman/Georgia/PTB-XL) | 81–100% di 14 dataset |
| D-1 (ECGFounder zero-shot, t = −1) | 38,6% | sinus takikardia Georgia 2,0% |

Interval RR tidak bisa membedakan sinus takikardia dari flutter 2:1, karena keduanya cepat dan teratur. Bedanya ada di aktivitas atrium:
gelombang P pada sinus takikardia, gelombang F (±250–350/menit, fundamental ±4–6 Hz) pada flutter. Frekuensi itu masih di bawah
Nyquist 25 Hz, jadi secara prinsip masih terekam di EKG 50 Hz.

Usulan v19: **expert per regime ritme** (mixture of experts dengan router aturan). Router dari RR window: bila window cepat dan teratur,
keputusan diambil expert khusus; selain itu tetap D-1. Router aturan dipilih, bukan router yang dipelajari, karena data flutter sedikit
dan router yang dipelajari bisa mengenali asal dataset (pelajaran v9–v10).

Dokumen ini hanya mengunci **tahap G**: apakah embedding ECGFounder dari window 50 Hz memuat informasi untuk membedakan flutter dari
sinus takikardia di regime cepat-teratur, **lintas dataset**. Tahap B (sistem lengkap) dikunci di dokumen terpisah sebelum AFDB, data
latihan fisik, dan data uji lain dinilai dengan expert (bagian 8). Tahap G sengaja tidak menyentuh data tahap B.

Yang sudah pernah dilihat dari data tahap G: jumlah window per kelas (bagian 2), serta alarm P2/D-0/D-1 pada EKG AFL ini (analisis A
paper 2). Embedding pada EKG ini belum pernah dipakai untuk apa pun.

## 2. Data dan window (tetap)

**Regime cepat-teratur (router R):** detak window ≥ 120 bpm **dan** CV interval RR < 0,08, dihitung dari interval RR detektor produksi
pada window 50 Hz yang sama (definisi primer analisis A paper 2, dari fenotipe AFL AFDB: median 139 bpm, CV 0,03).

**Kelas:** positif = flutter (AFL), negatif = sinus takikardia (ST). Window AFIB di regime ini dibuang (jarang; bukan pertanyaan G).

Window: `hrv_core.signal_to_windows(x, fs)` (resample 50 Hz, detektor R produksi, window 10 s); EKG window = sinyal 50 Hz yang sama,
500 sampel dari awal window. Hanya window yang lolos cek kualitas detektor. Lead I untuk ketiga dataset (ECGFounder 1-lead = lead I).

| Data | Positif | Negatif | Unit bootstrap | Embedding |
|---|---|---|---|---|
| Chapman–Shaoxing (JS00001–JS10646) | satu kode ritme `AFL` (pemetaan `v8.RHYTHM`) | satu kode ritme `ST` | rekaman (= pasien) | dihitung baru |
| Georgia (Challenge 2021) | `afl` cache v16.4 (AFL tanpa AFIB) | kelompok `sinus takikardia` v16.4 | rekaman | dihitung baru |
| PTB-XL 1.0.3 (100 Hz) | `y == 2` (AFLT) | `st` dan `y == 0` | `patient_id` | `cache/v13/ptbxl_50hz.npz` |

Jumlah window di regime cepat-teratur yang sudah dihitung sebelum penguncian (lead II v8 untuk Chapman; lead I akan dihitung ulang):
Chapman 98 AFL / 278 ST, Georgia 26 AFL / 314 ST (rekaman), PTB-XL 31 AFL (24 pasien) / 70 ST.

Rincian:
- **Chapman:** sinyal mentah belum ada di lokal. Unduh dari mirror S3 resmi (`ecg-arrhythmia/1.0.0`, dicek dengan `SHA256SUMS.txt`)
  **hanya** rekaman Shaoxing dengan satu kode ritme ST atau AFL menurut cache v8 (±2.012 rekaman; lisensi CC BY 4.0). Window pertama
  per rekaman (`wins[0]`, sama dengan v8). Paritas pembaca: detak lead II yang dihitung ulang harus sama dengan `cache/v8/chapman_windows.npz`
  (selisih maksimum < 1e-3 bpm pada rekaman yang lolos di keduanya). Detak, CV, router, dan embedding dari **lead I**.
- **Georgia:** rekaman berlabel `afl` atau kelompok `sinus takikardia` di cache v16.4. Window dan sinyal dengan pipa v16.4
  (`R163.baca_cinc`, window yang sama). Paritas: `d1` dari logit yang dihitung ulang harus sama dengan `d1` cache v16.4
  (selisih maksimum < 0,05; autocast bf16 di GPU). Router memakai `hr`/`cv` cache v16.4.
- **PTB-XL:** urutan `cache/v15/ptbxl.npz` = `cache/v13/ptbxl_50hz.npz`; detak/CV dari `cache/publikasi/paper2/jurnal/ptbxl_hrcv.npz`
  (sudah di-assert sejajar oleh analisis A).

**Tidak dipakai di tahap G** (disimpan untuk tahap B): AFDB, data latihan fisik v3.3, Icentia11k, CinC 2017, CPSC 2021, MIT-BIH,
LTAFDB, NSRDB, dan data Holter lain.

## 3. Model dan pembanding (tetap)

- **Probe G (yang diuji):** fitur 1.024 dimensi lapisan sebelum head ECGFounder (`ecgfounder.inferensi`, fp16 → fp32) →
  `StandardScaler` → regresi logistik L2, `class_weight="balanced"`, `max_iter=5000`. C dipilih dari {0,001; 0,01; 0,1; 1} dengan
  `GroupKFold(5)` per unit **di dalam data latih saja**, kriteria AUROC rata-rata fold.
- **B-ZS (tanpa training):** skor zero-shot `logit[AFL] − max(logit[NSR], logit[SR], logit[ST])` dari head 150 label ECGFounder.
- **B-RR:** prosedur yang sama dengan probe G, fitur [detak, CV].
- **G+RR (dilaporkan, bukan penentu):** fitur ECGFounder + [detak, CV].

## 4. Validasi (tetap)

Leave-one-dataset-out (LODO): latih di dua dataset, uji di dataset ketiga, untuk ketiga kombinasi. Skor dataset yang ditahan juga
digabung (pooled LODO).

Metrik: AUROC per dataset yang ditahan dan pooled; CI 95% bootstrap unit 2.000×, seed 2026, resample unit di dalam tiap kelas (pooled:
juga di dalam tiap dataset). Perbandingan probe G vs B-ZS dan vs B-RR berpasangan dengan sampel bootstrap yang sama, P(Δ > 0).

## 5. Hipotesis

- **H-G1 (gerbang):** AUROC probe G ≥ 0,85 (nilai titik) di **ketiga** dataset yang ditahan.
- **H-G2:** probe G > B-ZS pada pooled LODO, P(Δ > 0) ≥ 0,95.

## 6. Aturan keputusan (ditetapkan sekarang)

- H-G1 lolos dan H-G2 lolos → tahap B memakai probe G sebagai expert.
- H-G1 lolos, H-G2 tidak lolos, dan B-ZS juga ≥ 0,85 di ketiga dataset → tahap B memakai B-ZS dengan ambang (tanpa expert terlatih;
  lebih sederhana).
- H-G1 lolos hanya di satu atau dua dataset → **tidak meyakinkan**: berhenti, laporkan, tanpa menyetel ulang.
- AUROC probe G < 0,75 di ketiga dataset → informasinya tidak terbaca dari embedding ECGFounder 50 Hz: berhenti; hasil nol dilaporkan.
- Georgia: ECGFounder dipralatih di HEEDB (Harvard–Emory), dan Georgia berasal dari Emory, jadi sebagian EKG Georgia mungkin pernah
  dilihat saat pralatih. Bila hanya Georgia yang lolos, itu tidak dihitung sebagai bukti.

## 7. Sensitivitas (dilaporkan, bukan penentu)

1. Definisi ketat: 120–170 bpm dan CV < 0,05.
2. Regime longgar: ≥ 100 bpm dan CV < 0,08.
3. Negatif = semua non-AF cepat-teratur (Georgia `sinus takikardia` + `sinus normal` + `lainnya`; PTB-XL `y == 0`), Chapman tetap ST.
4. Tanpa Georgia (karena kemungkinan tumpang tindih dengan data pralatih): LODO dua dataset Chapman ↔ PTB-XL.

## 8. Garis besar tahap B (dikunci terpisah sebelum dijalankan)

Router R → expert (dari tahap G) untuk window cepat-teratur, D-1 untuk window lain. Ambang expert dipilih di data tahap G saja (target
spesifisitas ST), lalu dinilai di data yang belum disentuh: AFDB (08378, 04936, 2 kelas; recall AFL per pasien), EKG latihan fisik
asli v3.3 (alarm per pita detak), dan metrik episode ≥ 30 s di Holter. Pembanding: D-1, P2, dan router yang dipelajari (ablation).
Uji stres takikardia sintetis protokol butir 9 berbasis RR, jadi tidak berlaku langsung untuk expert bentuk gelombang; penggantinya
EKG latihan fisik asli (sudah dipakai sejak v13).

## 9. Penyimpangan

1. **Teknis, tanpa mengubah kriteria (7 Desember 2026, sebelum probe dilatih).** Run embedding Georgia pertama gagal paritas
   (selisih d1 maksimum 0,066 > 0,05) karena inferensi dijalankan per 4.096 window, sedangkan v16.4 per rekaman: autocast bf16 di GPU
   peka ukuran batch (diuji: batch 1 → selisih 0,0; batch 4–151 → ±0,04–0,05). Inferensi Georgia diubah menjadi per rekaman; paritas
   lalu tepat (selisih 0,0000). Batas 0,05 tidak diubah. Chapman tetap per 4.096 window (tidak ada logit pembanding).
2. **Catatan setelah hasil (bukan perubahan analisis).** C terpilih untuk probe G berada di batas bawah grid (0,001) di sebagian besar
   fold. Itu berarti regularisasi lebih kuat mungkin sedikit lebih baik; keputusan tidak terpengaruh karena B-ZS (tanpa C) sudah lolos.
   Chapman lead I menghasilkan 91 window AFL cepat-teratur (lead II v8: 98).
