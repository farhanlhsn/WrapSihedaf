# Panduan backend — paket deteksi AF 2 kelas (S1, v16.10)

> **Status: paket kandidat untuk uji perangkat, bukan pengganti v3.1.** Paket produksi aktif tetap
> `v3.1_kalibrasi_produksi/model_export/` ([BACKEND.md v3.1](../v3.1_kalibrasi_produksi/BACKEND.md)). Paket ini menjawab satu
> pertanyaan saja: **ada episode AF atau tidak**. Ia tidak membedakan AFIB dari AFL.

S1 = D-1 + aturan episode. D-1 membaca **bentuk gelombang EKG** (bukan interval RR) dengan model pralatih ECGFounder 1-lead yang
dibekukan, lalu menyebut sebuah window 10 s sebagai AF bila skor `d1 > −1`. Alarm baru muncul bila window AF berurutan membentang
≥ 30 detik.

## 1. File yang disalin ke server

```
hrv_core.py            ← v2_revisi/hrv_core.py                    (resample 50 Hz, deteksi R-peak, cek kualitas window)
predictor_af.py        ← v16.10_paket_deteksi_af/predictor_af.py  (AFPredictor)
siapkan_paket.py       ← v16.10_paket_deteksi_af/siapkan_paket.py (mengunduh komponen ECGFounder)
model_export/
  sihedaf_af_d1.json   ← v16.10_paket_deteksi_af/model_export/    (metadata: sumber, checksum, konstanta, ambang, aturan)
```

Lalu jalankan sekali di server:

```bash
python siapkan_paket.py model_export
```

Skrip itu mengunduh tiga berkas pihak ketiga ke `model_export/` dan mencocokkan SHA256-nya dengan metadata:

| Berkas | Sumber | Ukuran |
|---|---|---|
| `1_lead_ECGFounder.pth` | Hugging Face `PKUDigitalHealth/ECGFounder` | 370 MB |
| `net1d.py` | GitHub `PKUDigitalHealth/ECGFounder` (cabang master) | 13 kB |
| `LICENSE_ECGFounder` | GitHub, berkas `LICENSE` | 1 kB |

Ketiganya **tidak ada di repo** (bobot melebihi batas berkas GitHub, dan kodenya milik pihak lain). Bila server tidak punya akses
internet, jalankan `siapkan_paket.py` di mesin lain lalu salin isi `model_export/`.

Dependensi: `numpy`, `scipy`, `torch`, dan `matplotlib` (`net1d.py` mengimpornya; tidak dipakai saat inferensi). CPU cukup. RAM
±0,8 GB (terukur 815 MB puncak; checkpoint 370 MB, model 30,8 juta parameter).

## 2. Pemakaian

```python
from predictor_af import AFPredictor

P = AFPredictor("model_export", name="sihedaf_af_d1")   # muat sekali saat server start (±2 detik)
P.uji_cepat()                                           # gagal (ValueError) bila angka tidak tereproduksi

hasil = P.predict_ecg(sinyal_ekg, fs=50)    # sinyal mentah 1-D satu lead, fs = sampling rate ASLI perangkat
```

`predict_ecg` me-resample ke 50 Hz, memotong window 10 detik (geser 5 detik), membuang window yang gagal cek kualitas, menghitung
`d1` tiap window, lalu menerapkan aturan episode. Contoh nyata (60 detik AFIB dari AFDB 04936, kanal 0):

```json
{
  "summary": {"status": "ok", "af_detected": true, "class_id": 1, "class_name": "AF (AFIB atau AFL)",
              "n_episodes": 1, "af_duration_sec": 60.0, "duration_sec": 60.0, "n_rpeaks": 73, "heart_rate_bpm": 73.5,
              "n_windows": 11, "n_windows_valid": 11, "n_windows_af": 11, "n_windows_alarm": 11,
              "longest_readable_sec": 60.0},
  "episodes": [{"start_sec": 0.0, "end_sec": 60.0, "duration_sec": 60.0, "n_windows": 11, "d1_median": 2.40}],
  "windows": [{"status": "ok", "start_sec": 0.0, "d1": 2.52, "p_af": 0.925, "af": true, "alarm": true, "heart_rate_bpm": 77.2},
              {"status": "tidak_terbaca", "start_sec": 5.0, "reason": "2 IBI di luar 300–2000 ms"}]
}
```

Baris `tidak_terbaca` pada contoh hanya menunjukkan bentuknya; di rekaman itu semua window terbaca.

| Field | Arti |
|---|---|
| `summary.af_detected` | `true` bila ada minimal satu episode alarm (≥ 30 s). **Ini keputusan paket.** |
| `episodes[]` | Tiap episode alarm: awal, akhir (detik dari awal sinyal), durasi, jumlah window |
| `windows[].d1` | Skor log-odds AF window itu. `af` = `d1 > −1` |
| `windows[].p_af` | `1 / (1 + exp(−d1))`. Ambang −1 setara `p_af > 0,27`. Bukan probabilitas terkalibrasi |
| `windows[].alarm` | Window AF yang masuk episode ≥ 30 s. Window AF tunggal (`af: true, alarm: false`) **bukan** alarm |

Status yang harus ditangani:

| Kondisi | Hasil |
|---|---|
| Ada ≥ 30 s sinyal terbaca berturut-turut | `summary.status: "ok"` + `af_detected` |
| Rekaman lebih pendek dari 30 s | `summary.status: "terlalu_pendek"`, tanpa `af_detected`. Jangan ditampilkan sebagai "Normal" |
| Tidak ada window valid, atau tidak ada rentang terbaca ≥ 30 s | `summary.status: "tidak_terbaca"` + `reason`. Tampilkan "sinyal tidak terbaca" |
| Window gagal cek kualitas | `windows[].status: "tidak_terbaca"`; window itu **memutus** run episode |
| File hilang / checksum bobot atau `net1d.py` salah / konstanta `hrv_core` beda | Exception saat `AFPredictor(...)`. Server harus gagal start |
| Angka tidak tereproduksi | `P.uji_cepat()` melempar `ValueError` |

Untuk window yang sudah dipotong sendiri (array `(N, 500)`, 10 s pada 50 Hz): `d1, af = P.predict_windows(win50)`. Fungsi ini
tanpa cek kualitas dan tanpa aturan episode.

## 3. Perbedaan dengan paket v3.1

| | v3.1 (aktif) | S1 (paket ini) |
|---|---|---|
| Pertanyaan | Normal / AFIB / AFL per window | Ada episode AF ≥ 30 s atau tidak |
| Masukan model | Interval RR (ms) | Bentuk gelombang EKG 10 s |
| Bisa dari IBI saja? | Ya (`predict_ibi`) | **Tidak.** Butuh sinyal EKG |
| Model | MicroTransformer, 47 kB, dilatih tim di AFDB | ECGFounder Net1D, 370 MB, pihak ketiga (MIT), beku |
| Latensi CPU per window | ±0,3 ms | ±32 ms (batch 1), ±15 ms (batch 64), 4 thread |
| Rekaman minimum | 10 s | 30 s |
| Sinus takikardia (olahraga) | hampir selalu dialarmkan (8,8 alarm palsu/jam dengan aturan 30 s) | 0,13 alarm palsu/jam |
| AFL 2:1 cepat teratur | terdeteksi | **sebagian besar terlewat** |

Kedua paket bisa dipasang berdampingan (kode dan berkasnya tidak bertabrakan). Cara menggabungkan keluarannya adalah keputusan
produk yang **belum** dievaluasi sebagai sistem: "keduanya setuju" menurunkan sensitivitas (v16.5, S2), "salah satu" menaikkan
alarm palsu (v16.7, S3).

## 4. Checklist pemasangan

- [ ] `python siapkan_paket.py model_export` berhasil (tiga berkas, checksum cocok).
- [ ] `P.uji_cepat()` lolos di server (CPU: toleransi 0,02; GPU bfloat16: 0,6).
- [ ] Kirim sinyal mentah beserta `fs` aslinya. Jangan di-resample atau difilter sendiri.
- [ ] Kirim **satu lead**. Paket dievaluasi pada lead I / kanal pertama Holter dan patch satu lead.
- [ ] Tangani `terlalu_pendek` dan `tidak_terbaca` di UI; keduanya bukan "Normal".
- [ ] Log `P.meta["version"]` (= `"16.10"`) dan `P.meta["model"]["weights_sha256"]`.
- [ ] Simpan sinyal mentah dan keluaran paket untuk rekaman uji perangkat (ini data yang dibutuhkan versi berikutnya).

## 5. Batasan yang perlu diketahui tim backend

> **⚠ Belum pernah diuji pada rekaman perangkat SIHEDAF.** Semua angka berasal dari data publik (Holter, patch wearable). Ambang
> −1 dan aturan 30 s tidak boleh diubah berdasarkan data publik lagi; titik kerja berikutnya hanya dari data perangkat berlabel.

- **AFL 2:1 terlewat.** Pada demo AFDB 08378 (notebook bagian 6), ketiga segmen AFL teralarm 0%. ECGFounder 1-lead 50 Hz menyebut
  flutter cepat teratur sebagai sinus. Paket v3.1 mendeteksinya.
- **Detak lambat.** Sinus bradikardia di LTAFDB: 8,89 alarm palsu per jam (v3.1 + 30 s: 0,48), 90% dari 3 dari 25 subjek. Uji
  perangkat wajib memuat rekaman tidur atau detak istirahat rendah.
- **Derau.** SNR ≤ 6 dB: 5–8 alarm palsu per jam (nstdb). Cek kualitas `hrv_core` tidak menyaring derau otot.
- **EKG pendek sesaat.** Sensitivitas per window 3–5 poin di bawah v3.1 di EKG genggam/klinis 10–30 s (CinC 2017, Georgia).
- **CPU vs GPU.** Evaluasi dihitung di GPU bfloat16; di CPU float32, 99,6% keputusan window sama (1.572 dari 1.579). Yang
  berbeda berada di dekat ambang. Di GPU, `d1` juga bergeser dengan ukuran batch.
- **Bukan alat diagnosis.** Tampilkan sebagai "indikasi AF, perlu konfirmasi".

## 6. Lisensi komponen pihak ketiga

ECGFounder (kode `net1d.py` dan bobot) milik PKUDigitalHealth, lisensi MIT, "Copyright (c) 2025 PKUDigitalHealth". Lisensi MIT
mewajibkan pemberitahuan hak cipta dan teks izinnya ikut dalam setiap salinan; `siapkan_paket.py` menaruhnya di
`model_export/LICENSE_ECGFounder`. Penulisnya meminta karya mereka disitasi (bibtex di README resmi: NEJM AI 2025;
arXiv:2410.04133). Kode tim (`predictor_af.py`, `hrv_core.py`, aturan episode, metadata) terpisah
dari komponen itu.
