# HKI — hak cipta program komputer SIHEDAF v3.1

Berkas untuk pencatatan hak cipta **program komputer** SIHEDAF (paket produksi aktif v3.1), diajukan oleh
Human Centric Research Center lewat **MyBTP** (Unit KI dan Transfer Teknologi, Bandung Techno Park, SSO dosen) lalu ke
DJKI. Folder ini hanya membaca paket dan data; tidak melatih atau mengubah `model_export/` mana pun.

Judul: **SIHEDAF-MT: Program Deteksi Fibrilasi dan Flutter Atrium Berbasis MicroTransformer dari Interval RR EKG Satu
Lead** (pencipta: Muhammad Farhan Al Hasan, Satria Mandala). Satu HKI per anggota tim per model; pola judul yang disarankan untuk anggota
lain: `SIHEDAF-<kode>: Program Deteksi Fibrilasi dan Flutter Atrium Berbasis <model> dari <input> EKG Satu Lead`.
MicroTransformer dipilih karena tidak ada model 3 kelas lain (v4–v17, termasuk keenam model v11) yang lebih baik darinya
dengan protokol v3, dan hanya model ini yang sudah berupa paket siap pakai.

| File | Isi |
|---|---|
| `sihedaf_mt_v3_1.pdf` | **Contoh ciptaan** (DJKI: satu PDF ≤ 20 MB berisi cover, program, manual penggunaan). Cover hanya logo + judul (tabel identitas tidak dicetak sejak 7 Des 2026; datanya tetap di `IDENTITAS`) |
| `contoh_keluaran.py` | Menjalankan paket v3.1 apa adanya pada 3 potongan AFDB (Normal, AFIB, AFL) + latensi CPU → `_build/` |
| `build_contoh_ciptaan.py` | Merakit PDF dari metadata paket, `_build/contoh.json`, dan kode sumber `v2_revisi/` (dicetak utuh) |
| `komponen.py` | Elemen desain: diagram alur kerja, diagram arsitektur, kartu angka, kotak catatan, blok kode berwarna (pygments) |
| `aset/logo_telkom_university.png` | Logo Telkom University (dari templat proposal kampus yang sudah ada di komputer pemilik repo, dipotong & diperkecil) |
| `aset/logo_humic.png` | Logo HUMIC dari situs resmi (`humic.telkomuniversity.ac.id/wp-content/uploads/2020/06/logo-humic-512x512px.png`, dipotong ke area tidak transparan) |

## Membuat ulang (dari root repo)

```bash
python hki/sihedaf_v3_1/contoh_keluaran.py
python hki/sihedaf_v3_1/build_contoh_ciptaan.py
```

Butuh `data/afdb/` (04015, 04043, 08378), numpy, scipy, torch, matplotlib, reportlab. Skrip pertama gagal (`assert`) bila
paket atau contoh tidak cocok. Setelah merakit, render halaman (`pypdfium2`) dan lihat sebelum diserahkan.

## Yang masih harus diisi / ditanyakan

1. `IDENTITAS` di `build_contoh_ciptaan.py` sudah lengkap (pencipta Muhammad Farhan Al Hasan dan Satria Mandala; pertama kali diumumkan
   13 Oktober 2026 di Bandung = tanggal paket v3.1 selesai). MyBTP mensyaratkan pengusul dosen tetap ber-NIDN; bila dosen
   ikut sebagai pencipta, tambahkan namanya di daftar `pencipta` lalu jalankan ulang.
2. Ke BTP: templat surat pernyataan dan surat pengalihan hak terbaru, format cover/manual khusus (bila ada), siapa yang
   membayar PNBP (DJKI: Rp200.000 per permohonan, Nov 2026), dan lama proses internal.
3. Dokumen lain untuk MyBTP: KTP semua pencipta (digabung satu file), surat pernyataan, surat pengalihan hak ke Universitas
   Telkom.

## Catatan isi

- Yang didaftarkan: front-end `hrv_core.py`, arsitektur `sihedaf_models.py`, `predictor.py`, dan paket model v3.1. Tidak
  memuat data AFDB, komponen ECGFounder (v13–v16), atau model yang dilatih dengan Icentia11k (CC BY-NC-SA).
- `predictor.py` masih berdocstring "SIHEDAF v2" dan nama paket bawaan `sihedaf_v2`. Itu kode asli yang dipakai paket v3.1
  (folder v2 tidak diubah); manual menjelaskan cara memuat `name="sihedaf_v3_1"`.
- Contoh di manual adalah ilustrasi format keluaran (60 s dari tengah episode terpanjang tiap irama), bukan bukti kinerja.
  Angka kinerja diambil dari `cv_metrics` metadata paket (protokol v3).
