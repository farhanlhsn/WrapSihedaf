# Rancangan v19 tahap B: D-1 + penyelamat flutter di regime cepat-teratur

Tanggal: 7 Desember 2026. Status: **dikunci sebelum skor B-ZS dihitung atau dilihat pada data tahap B mana pun dan sebelum ambang
dipilih** (sha256 dan waktu di `logs/v19_praregistrasi.log`). Bagian 2–7 tidak diubah setelah hasil keluar; penyimpangan di bagian 9.

## 1. Latar

Tahap G (RANCANGAN.md, lolos): di regime cepat-teratur (≥ 120 bpm, CV RR < 0,08), skor zero-shot ECGFounder
`zs = logit[AFL] − max(logit[NSR], logit[SR], logit[ST])` membedakan flutter dari sinus takikardia dengan AUROC 0,91–0,99 lintas
Chapman–Shaoxing, Georgia, dan PTB-XL (leave-one-dataset-out). Probe terlatih tidak lebih baik, jadi menurut aturan tahap G, expert =
skor zero-shot dengan ambang.

D-1 (`d1 > −1`) menangkap 27,2% window AFL AFDB dan 0% window 08378 (AFL 2:1), tetapi hampir tidak mengalarmkan sinus takikardia asli
(0,5%). Tahap B menguji apakah menambahkan expert flutter **hanya** di regime cepat-teratur mengembalikan flutter 2:1 tanpa
mengembalikan alarm palsu sinus takikardia, di data yang belum dipakai untuk memilih apa pun di v19.

Yang sudah pernah dilihat dari data tahap B: keputusan D-1 dan P2 di semua dataset (v13–v16.9, paper 2), dan prediksi zero-shot 3 kelas
v13 di AFDB (memakai logit AFL, tetapi tanpa router dan tanpa ambang ini). Kombinasi router R + `zs > τ` belum pernah dihitung.

## 2. Sistem (tetap)

- **Router R:** window dengan detak ≥ 120 bpm dan CV RR < 0,08 (interval RR detektor produksi pada window 50 Hz yang sama).
- **D-1 (acuan):** alarm AF bila `d1 > −1`.
- **S-F (usulan):** alarm AF bila `d1 > −1` **atau** (R **dan** `zs > τ`). S-F hanya bisa menambah alarm terhadap D-1, tidak pernah
  mengurangi. Jadi yang dipertaruhkan adalah tambahan alarm palsu, bukan sensitivitas yang hilang.
- **Versi episode:** aturan ≥ 30 s v16.5 (`episode.aturan`, langkah 5 s). S1 = D-1 + 30 s (sistem terbaik saat ini), S-F + 30 s.
- **P2 / v3.1 (konteks):** AFDB = OOF MicroTransformer + bias cross-fit (5 ulangan, seperti v16.5); data lain = paket v3.1.
- **Ablation tanpa router:** `d1 > −1` atau `zs > τ` di semua window (menguji apakah router perlu).

## 3. Ambang τ (dipilih hanya di data tahap G)

Data: window regime R berlabel sinus takikardia di Chapman–Shaoxing, Georgia, dan PTB-XL (`cache/v19/chapman.npz`, `georgia.npz`,
cache v13 PTB-XL; sama dengan tahap G primer). Untuk tiap dataset dihitung persentil ke-95 `zs` pada window ST; **τ = maksimum dari
ketiganya** (spesifisitas ST ≥ 95% di setiap dataset tahap G). Varian sekunder τ98 (persentil ke-98, maksimum) dilaporkan, bukan
penentu. Recall AFL tahap G pada τ dilaporkan sebagai angka dalam sampel.

## 4. Data uji tahap B (tetap)

| Data | Isi | Unit bootstrap | Sumber skor |
|---|---|---|---|
| AFDB | semua window detektor (`cache/dataset_v2_detector.npz`), 3 kelas → AFL/AFIB/Normal | rekaman (23) | logit `cache/v13/afdb_50hz/` |
| Latihan fisik v3.3 | window mode perangkat yang lolos cek (EPFL, Wrist, EPHNOGRAM); semuanya sinus | subjek | logit `cache/v13/latihan_ok_50hz.npz` |
| Holter (7) | NSRDB, EDB, SHDB-AF, afpdb, incartdb, svdb, Icentia11k (600 pasien v16.7, evaluasi akademik saja) | subjek/pasien seperti v16.4–v16.7 | d1 dari cache; `zs` dihitung untuk window R saja |

- Detak dan CV: AFDB dari IBI window (`X[..., 0]` dengan mask `M`; CV = simpangan baku populasi / rata-rata); latihan dari `H16.latihan()`;
  Holter dari file cache per rekaman (`hr`, `cv`), dicocokkan ke pemuat v16.4–v16.7 lewat (rekaman, start). Semua harus ketemu (assert).
- Label dan himpunan window Holter: pemuat yang sama dengan v16.9 (`bradikardia.muat`, berasal dari v16.4–v16.7).
- `zs` Holter: EKG window 50 Hz diekstrak seperti `uji_baru.proses_rekaman` (kanal 0, sinyal di-resample utuh ke 50 Hz, 500 sampel
  dari awal window). Paritas: `d1` dari logit yang dihitung ulang pada window R vs `d1` cache: keputusan `d1 > −1` sama di ≥ 99% window
  dan selisih maksimum < 0,15 (inferensi bf16 peka ukuran batch; terukur ±0,05 di tahap G).
- **Tidak dipakai:** LTAFDB, MIT-BIH, CinC 2017, CPSC 2021 (CV per window tidak tersimpan di cache; menghitung ulang berarti menjalankan
  ulang seluruh pipa), nstdb (pertanyaan derau terpisah), dan Chapman/Georgia/PTB-XL (tahap G).

## 5. Hipotesis (tetap)

- **H-B1 (flutter kembali, AFDB):** recall window AFL (alarm AF pada window AFL) S-F − D-1 ≥ 0,15 dengan batas bawah CI 95% > 0
  (bootstrap rekaman berpasangan), **dan** recall window 08378 dengan S-F ≥ 0,50.
- **H-B2 (sinus takikardia tetap aman):** alarm S-F pada window latihan fisik ≥ 120 bpm ≤ 5% (nilai titik). CI dilaporkan.
- **H-B3 (alarm palsu Holter):** episode AF palsu per jam (aturan ≥ 30 s), gabungan ketujuh Holter (jumlah episode palsu / jumlah jam):
  S-F + 30 s − S1 ≤ 0,10 per jam (nilai titik). CI bootstrap unit berpasangan (`episode.boot_palsu`) dilaporkan.

## 6. Aturan keputusan (ditetapkan sekarang)

- H-B1, H-B2, H-B3 lolos → **S-F + 30 s menggantikan S1 sebagai kandidat detektor AF 2 kelas** (uji perangkat; bahan paper lanjutan).
- H-B1 lolos, H-B2 atau H-B3 tidak → trade-off masih ada pada τ ini. Kurva τ dilaporkan deskriptif; τ tidak dipilih ulang di data tahap B.
- H-B1 tidak lolos → ambang dari EKG klinis 10 s tidak berpindah ke flutter Holter AFDB; berhenti dan laporkan.

## 7. Laporan sekunder (deskriptif)

1. AFDB: recall AFL per pasien (7 pasien AFL), recall AFIB, alarm palsu window Normal (semua dan ≥ 120 bpm), Se/Sp/Macro-F1 2 kelas,
   untuk D-1, S-F, P2; asal alarm tambahan S-F; recall AFL tanpa 04936 (protokol butir 10). Bootstrap bersarang tidak diperlukan karena τ
   tidak dipilih di AFDB.
2. Metrik episode (`episode.metrik`): AFDB dan tiap Holter, Se episode ≥ 30 s, +P, palsu per jam.
3. Latihan fisik per pita detak (< 100, 100–120, 120–140, ≥ 140) dan per sumber.
4. svdb: alarm pada window SVT (non-AF cepat-teratur) dilaporkan terpisah.
5. Ablation tanpa router dan varian τ98 untuk H-B1–H-B3.
6. Uji stres takikardia sintetis (protokol butir 9) berbasis RR, jadi tidak berlaku untuk expert bentuk gelombang. Penggantinya EKG
   latihan fisik asli (H-B2), seperti sejak v13.

Bootstrap: 2.000×, seed 2026, unit sesuai tabel bagian 4.

## 8. Batasan yang sudah diketahui

- AFDB hanya 7 pasien AFL dan 58% window AFL dari 04936; CI recall AFL lebar.
- Data latihan fisik mengandung sinus takikardia sungguhan tetapi bukan flutter; Holter berisi sedikit flutter.
- Icentia11k CC BY-NC-SA: hanya evaluasi akademik, bukan dasar produk.

## 9. Penyimpangan

1. **Ablation tanpa router hanya di AFDB dan latihan fisik** (diketahui saat menulis kode, sebelum hasil). Di Holter `zs` hanya
   dihitung untuk window R (±15 ribu window); ablation tanpa router butuh `zs` di ±2,6 juta window Holter.
2. **Butir 7.4 (svdb SVT) tidak bisa dihitung.** File `.atr` svdb tidak memuat label ritme sama sekali (semua aux kosong; v16.6 juga
   memperlakukan seluruh svdb sebagai non-AF). Ini baru diketahui saat evaluasi.
3. **Analisis setelah hasil (deskriptif, bukan pengujian).** Untuk menjelaskan kegagalan 08378: sebaran `zs` dan keanggotaan router per
   pasien AFL AFDB (dilaporkan di README, ditandai sebagai pasca-hasil).
