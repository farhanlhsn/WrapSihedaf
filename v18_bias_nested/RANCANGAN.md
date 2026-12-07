# v18 — pemilihan bias P2 yang nested sepenuhnya (dikunci 29 November 2026)

Tujuan: menjawab keberatan bahwa bias P2 (MicroTransformer + bias cross-fit, `sihedaf_cv.crossfit_bias`) dipilih dari OOF fold lain
yang modelnya pernah dilatih dengan pasien fold uji. Versi ini melatih model tambahan supaya bias untuk fold uji k dipilih dari
prediksi yang **tidak pernah** melihat pasien fold k, lalu membandingkan hasil AFDB P2 versi lama dan versi nested.

Dikunci sebelum training dimulai; SHA-256 di `logs/v18_praregistrasi.log`. Perubahan setelah kunci ditulis di bagian 6.

## 1. Desain

- Data, fold, resep: sama dengan v3 (`cache/dataset_v2_detector.npz`, `cache/oof_robust/detector_e30_r5_s2026/folds.npz`,
  MicroTransformer `d_model=32, nhead=2, dim_ff=64, dropout=0.1`, 30 epoch, batch 256, lr 1e-3, weight decay 1e-4, bobot kelas
  `sihedaf_cv.train_dl`).
- Untuk setiap ulangan r (5) dan pasangan fold {j, k} (10 pasangan): satu model dilatih pada fold di luar {j, k} dan memprediksi fold j
  dan k. Total 50 model. Seed `2026 + 100·r + 10·j + k` (j < k), berbeda dari seed model standar (`2026 + 100·r + k`).
- Bias nested untuk fold uji k: `fit_class_bias` (grid −7…+3, langkah 0,25, bias Normal 0) pada prediksi fold j ≠ k dari model
  pasangan {j, k}. Bias itu diterapkan ke OOF standar fold k (model dilatih pada semua fold ≠ k, sudah ada di cache v3).
- Prediksi model standar tidak diubah; yang berubah hanya cara memilih bias.

## 2. Uji paritas (sebelum 50 model dilatih)

Melatih ulang model standar ulangan 0, fold 0 dengan fungsi training yang sama, lalu membandingkannya dengan OOF tersimpan. Lolos bila
kesamaan argmax ≥ 99% dan rata-rata |Δp| < 0,01 (GPU tidak deterministik, jadi kesamaan persis tidak disyaratkan). Kalau gagal,
berhenti dan catat.

## 3. Metrik (deskriptif, berpasangan dengan P2 lama)

- Bias per fold (lama vs nested) dan apakah ada yang menyentuh batas grid.
- AFDB pooled OOF rata-rata ulangan: macro-F1 dan recall per kelas, CI 95% bootstrap pasien 2.000× (resample yang sama dengan v3),
  selisih berpasangan nested − lama dan P(Δ > 0).
- Hasil yang dipakai naskah: alarm pada window Normal ≥ 120 bpm di AFDB dan alarm/recall AFL pada flutter 08378.

Tafsir yang ditetapkan sekarang: bila |Δ macro-F1| < 0,02 dan kedua hasil naskah berubah < 5 poin persentase, kebocoran pemilihan bias
tidak memengaruhi kesimpulan; selain itu, angka AFDB di naskah diganti dengan versi nested.

## 4. Lingkungan dan waktu

GPU (±70 s per model; ±1 jam untuk 50 model). Job berjalan di background, satu berkas per (ulangan, pasangan) di
`cache/v18/pasangan/`, bisa dilanjutkan.

## 5. Keluaran

`v18_bias_nested/bias_nested.py`, `cache/v18/ringkasan.json`, README dengan tabel hasil.

## 6. Perubahan setelah penguncian

(belum ada)
