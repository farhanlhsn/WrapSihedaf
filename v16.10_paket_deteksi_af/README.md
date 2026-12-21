# v16.10 — paket deteksi AF 2 kelas untuk backend (S1 = D-1 + episode ≥ 30 s)

> **Status: selesai (21 Desember 2026).** Paket dibuat dan terbukti sama dengan kode riset. Ini paket **kandidat untuk uji
> perangkat**, bukan pengganti v3.1. Paket produksi aktif tetap `v3.1_kalibrasi_produksi/model_export/`.
> Laporan: [laporan/laporan_v16_10_paket_deteksi_af.pdf](laporan/laporan_v16_10_paket_deteksi_af.pdf).

Versi minor: **tanpa training, tanpa ambang baru, tanpa evaluasi baru**. S1 sudah dievaluasi di v16.1–v16.9; folder ini hanya
mengemasnya supaya bisa dipasang di backend dan membuktikan paketnya sama dengan kode yang dievaluasi.

| Bagian | Isi | Asal |
|---|---|---|
| Model | ECGFounder 1-lead (Net1D, 30,8 juta parameter), beku, zero-shot. Pihak ketiga, MIT | v13 |
| Skor per window | `d1 = log((pAF + pAFL) / pN)`; AF bila `d1 > −1` (D-1) | v16, ambang dikunci di v16.2 |
| Aturan episode | Alarm bila run window AF membentang ≥ 30 s | v16.5, terkonfirmasi v16.6 dan v16.7 |

## Berkas

| Berkas | Isi |
|---|---|
| `predictor_af.py` | **`AFPredictor`**: berkas mandiri untuk server (numpy, scipy, torch + `hrv_core.py` v2). EKG mentah → window → `d1` → episode → ringkasan. Tanpa fallback diam-diam |
| `siapkan_paket.py` | Mengunduh bobot, `net1d.py`, dan lisensi ECGFounder ke `model_export/` dengan SHA256 dari metadata |
| `model_export/sihedaf_af_d1.json` | Metadata paket: sumber + checksum, konfigurasi Net1D, indeks label, konstanta praproses, ambang, aturan, hasil paritas, ringkasan evaluasi v16.2–v16.9, batasan |
| `paket.py` | Logika notebook: metadata, uji paritas, uji cepat, demo, latensi |
| `paket_af.ipynb` | Notebook utama; **menulis ulang** `model_export/sihedaf_af_d1.json` dan `../cache/v16.10/ringkasan.json` |
| `BACKEND.md` | Panduan pemasangan, format keluaran, status, checklist, batasan, lisensi |
| `laporan/build_report.py`, `laporan/laporan_v16_10_paket_deteksi_af.pdf` | Laporan dua tahap (7 halaman) |

Bobot (370 MB), `net1d.py`, dan `LICENSE_ECGFounder` **tidak di-commit** (`model_export/.gitignore`): bobot melebihi batas berkas
GitHub dan keduanya milik pihak ketiga.

## Mengapa predictor-nya berkas terpisah

Kode riset (`v13 ecgfounder.py`, `v16.1 deteksi_af.DetektorAF`) mengimpor modul evaluasi, LightGBM, dan cache, jadi tidak bisa
disalin ke server. `predictor_af.py` memuat **salinan** praproses, skor, dan aturan episode. Sesuai AGENTS.md, salinan itu dibuktikan
identik di notebook, dan konstantanya dibaca dari metadata, bukan ditulis ulang.

## Hasil

**Paritas** (notebook bagian 1–3 dan 6):

| Uji | Hasil |
|---|---|
| Praproses vs v13, 1.579 window AFDB (08378 dan 04936) | sama bit demi bit |
| Logit dan `d1` vs v16.1 `DetektorAF` + v16 `tahap1`, CPU | selisih 0,0 |
| Aturan episode vs v16.5 `episode.aturan`, 300 urutan acak | sama semua |
| `d1` paket (CPU float32) vs cache v13 (GPU bfloat16), ambang −1 | keputusan sama 1.572/1.579 (99,56%); selisih `d1` maksimum 0,50 |
| Alur penuh `predict_ecg` vs dataset v2 + cache v13 | 08378: 99,95% dari 5.676 window; 04936: 99,82% dari 1.140 window |

Tujuh window yang keputusannya berbeda antara CPU dan cache GPU: enam berjarak ≤ 0,05 dari ambang, satu 0,24.

**Demo rekaman AFDB utuh** (bukan evaluasi; angka resmi di tabel berikutnya):

| Rekaman | Label AF | Se durasi | Episode label ≥ 30 s terdeteksi | Alarm di luar label AF | Catatan |
|---|---|---|---|---|---|
| 04936 (AFIB + AFL) | 499,2 menit | 0,876 | 30 dari 30 | 3,0 menit dari 10,2 jam | segmen AFL terakhir (56,5 menit) teralarm 16% |
| 08378 (AFL 2:1) | 154,2 menit | 0,641 | 3 dari 7 | 0,1 menit dari 10,2 jam | **ketiga segmen AFL teralarm 0%**; AFIB panjang 74–98% |

**Evaluasi yang dibawa paket** (disalin dari `cache/v16.x/ringkasan.json`, tidak dihitung ulang). S1 vs R = v3.1 + aturan 30 s:

| Data | Jam | Alarm palsu/jam S1 / R | Se episode ≥ 30 s S1 / R | Versi |
|---|---|---|---|---|
| AFDB | 231 | 0,12 / 1,59 | 0,927 / 0,947 | v16.5 |
| LTAFDB | 1.767 | 0,46 / 0,94 | 0,941 / 0,922 | v16.5 |
| MIT-BIH | 20 | 0,20 / 3,71 | 0,977 / 0,886 | v16.5 |
| CPSC 2021 | 447 | 0,81 / 2,98 | 0,911 / 0,892 | v16.5 |
| NSRDB (orang sehat) | 409 | 1,23 / 3,57 | – | v16.5 |
| Latihan fisik | 30 | 0,13 / 8,82 | – | v16.5 |
| SHDB-AF | 2.305 | 0,87 / 1,80 | 0,942 / 0,865 | v16.6 |
| Icentia11k, pasien AF | 245 | 0,03 / 0,40 | 0,940 / 0,899 | v16.7 |
| Icentia11k, tanpa AF | 289 | 0,50 / 2,33 | – | v16.7 |

Butir 9 protokol (sinus takikardia): model ini membaca bentuk gelombang, jadi uji stres RR sintetis v3.2 tidak bisa dipakai. Gantinya
EKG latihan fisik asli (baris "Latihan fisik") dan pita ≥ 120 bpm Icentia11k (S1 0,7% vs v3.1 + 30 s 52%, v16.7).

**Biaya pemasangan** (CPU 4 thread, mesin cloud tanpa GPU): muat model ±2 detik, RAM puncak 815 MB, 31,6 ms per window (batch 1),
15,3 ms per window (batch 64). Rekaman 10 jam (7.356 window) diproses ±96 detik.

## Batasan

- Hanya 2 kelas. AFIB vs AFL tetap dari v3.1.
- AFL 2:1 cepat teratur sebagian besar terlewat (lihat demo 08378).
- Alarm palsu naik pada sinus bradikardia / detak < 50 bpm (v16.9) dan derau SNR ≤ 6 dB (v16.7, v16.8).
- Sensitivitas per window lebih rendah dari v3.1 di EKG pendek sesaat (CinC 2017, Georgia).
- Belum pernah diuji di rekaman perangkat SIHEDAF. Ambang dan aturan tidak boleh disetel ulang di data publik.
- Rekaman < 30 s tidak bisa diputuskan.

## Cara menjalankan (dari root repo)

```bash
python tools/unduh_berkas.py https://huggingface.co/PKUDigitalHealth/ECGFounder/resolve/main/1_lead_ECGFounder.pth \
    --ke ecgfounder --sha256 f863a38897fb49a27fec7e44008ea3c7bdbd29c77fa4a02ecbb8c56df4f37603
# kode resmi ke data/ecgfounder/kode/: net1d.py, tasks.txt, LICENSE (sama dengan v13)
python tools/run_notebook.py v16.10_paket_deteksi_af/paket_af.ipynb      # menulis ulang model_export/sihedaf_af_d1.json
python v16.10_paket_deteksi_af/laporan/build_report.py --extract         # ±1 menit: menghitung ulang d1 paket (assert)
python v16.10_paket_deteksi_af/laporan/build_report.py
```

Prasyarat notebook: `data/afdb/{08378,04936}.{dat,hea,atr}`, `cache/dataset_v2_detector.npz` (Release `v11-data`),
`cache/v13/afdb_50hz/{08378,04936}.npz` dan `cache/v16.{2,4,5,6,7,9}/ringkasan.json` (Release `cache-v12-v17`); laporan juga
membaca `cache/v16.1/ringkasan.json` (pembanding v1). Pemakaian di server:
[BACKEND.md](BACKEND.md).

## Lingkungan hasil

Dijalankan 21 Desember 2026 di container cloud Linux **tanpa GPU** (4 core, 15 GB RAM), Python 3.13.18, torch 2.16.0+cpu, numpy 2.5.3, scipy 1.18.1. Notebook 4,4 menit.
Cache dan data diunduh dari GitHub Release dan mirror S3 PhysioNet (SHA256 cocok).

## Definition of Done

| Butir | Status |
|---|---|
| 1. Notebook ter-eksekusi penuh, sel Kesimpulan | ✔ |
| 2. README versi | ✔ |
| 3. Laporan PDF + `build_report.py` dua tahap | ✔ |
| 4. Perbandingan dengan versi sebelumnya dan v1, uji stres takikardia | ✔ vs v3.1 (episode dan window); vs v1 hanya per window (v1 + aturan 30 s tidak pernah dihitung di v16.5–v16.7); butir 9 lewat sinus takikardia asli |
| 5. Angka diverifikasi (`assert`) dan tiap halaman dilihat | ✔ |
| 6. Baris di README root | ✔ |
