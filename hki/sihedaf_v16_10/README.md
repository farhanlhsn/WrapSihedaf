# HKI — hak cipta program komputer SIHEDAF-EF (paket v16.10)

Berkas untuk pencatatan hak cipta **program komputer** deteksi episode AF dari bentuk gelombang EKG (S1 = D-1 + episode ≥ 30 s,
paket kandidat `v16.10_paket_deteksi_af/`). Polanya sama dengan [`../sihedaf_v3_1/`](../sihedaf_v3_1/) (SIHEDAF-MT): diajukan lewat
**MyBTP** lalu ke DJKI. Folder ini hanya membaca paket dan data; tidak melatih atau mengubah `model_export/` mana pun.

Judul (usulan, mengikuti pola tim): **SIHEDAF-EF: Program Deteksi Episode Fibrilasi Atrium Berbasis Model Fondasi ECGFounder dari
Bentuk Gelombang EKG Satu Lead**. EF = ECGFounder. Judul menyebut "episode fibrilasi atrium" saja, bukan "fibrilasi dan flutter",
karena program ini tidak membedakan keduanya dan melewatkan sebagian besar flutter cepat teratur.

| File | Isi |
|---|---|
| `sihedaf_ef_v16_10.pdf` | **Contoh ciptaan** (26 halaman, 0,65 MB): cover, manual penggunaan (A.1–A.13), kode sumber (B.1–B.4) |
| `contoh_keluaran.py` | Menjalankan paket v16.10 apa adanya pada 3 potongan AFDB (Normal, AFIB, AFL) + contoh status + latensi CPU + ringkasan lapisan model → `_build/` |
| `build_contoh_ciptaan.py` | Merakit PDF dari metadata paket, `_build/contoh.json`, dan kode sumber tim (dicetak utuh) |
| `komponen_af.py` | Tiga ikon alur kerja tambahan (filter, ambang, episode). Elemen desain lain dan logo diimpor dari `../sihedaf_v3_1/` |

## Yang didaftarkan dan yang tidak

| | Pemilik | Di PDF |
|---|---|---|
| `v2_revisi/hrv_core.py`, `predictor_af.py`, `siapkan_paket.py`, `sihedaf_af_d1.json` | Tim | Dicetak utuh (bagian B) |
| `net1d.py` dan bobot ECGFounder | PKUDigitalHealth, MIT | **Tidak dicetak.** Hanya sumber, lisensi, checksum (A.12) |

`build_contoh_ciptaan.py` gagal (`assert`) bila berkas yang akan dicetak memuat `class Net1D` atau ber-checksum sama dengan
`net1d.py`. `hrv_core.py` juga dicetak di dokumen SIHEDAF-MT; tanyakan ke BTP apakah berkas yang sama boleh muncul di dua
permohonan.

## Membuat ulang (dari root repo)

```bash
python v16.10_paket_deteksi_af/siapkan_paket.py                # bobot + net1d.py ECGFounder ke model_export/
python hki/sihedaf_v16_10/contoh_keluaran.py
python hki/sihedaf_v16_10/build_contoh_ciptaan.py
```

Butuh `data/afdb/` (04015, 04043, 08378), numpy, scipy, torch, matplotlib, reportlab, pygments. Skrip pertama gagal bila keputusan
contoh berubah (Normal → tidak ada AF, AFIB → ada episode, AFL 2:1 → terlewat). Setelah merakit, render halaman (`pypdfium2`) dan
lihat sebelum diserahkan. Terakhir dibuat 21 Desember 2026 di container Linux tanpa GPU; ke-26 halaman sudah dilihat.

## Yang masih harus diisi / diputuskan

1. **Pencipta.** `IDENTITAS["pencipta"]` di `build_contoh_ciptaan.py` masih `[nama pencipta 1]`, `[nama pencipta 2]`. Nama tidak
   dicetak di cover (sama dengan SIHEDAF-MT), jadi PDF tidak berubah; isi untuk formulir MyBTP.
2. **Judul dan kode "EF".** Usulan; ganti di `IDENTITAS["judul"]` lalu rakit ulang. Baris kedua judul di cover dipotong pada kata
   " dari ".
3. **Tanggal pertama kali diumumkan.** Diisi 21 Desember 2026 (paket v16.10 dibuat). Sesuaikan bila yang dimaksud tanggal lain.
4. **Status paket.** v16.10 masih paket kandidat untuk uji perangkat dan laporan PDF versinya belum ada. Manual menulis apa adanya:
   belum diuji di rekaman perangkat.
5. Dokumen MyBTP lain sama dengan SIHEDAF-MT: KTP pencipta, surat pernyataan, surat pengalihan hak.

## Catatan isi

- Contoh ketiga di manual (AFDB 08378, flutter 2:1) sengaja memperlihatkan batasan: program melaporkan "tidak ada episode AF".
- Angka kinerja diambil dari `evaluasi` di metadata paket (disalin dari cache v16.2–v16.7), bukan diketik. Icentia11k
  (CC BY-NC-SA) hanya muncul sebagai angka evaluasi; tidak ada data atau model turunannya di berkas.
- Tata letak cover, pembatas, dan nomor halaman disalin dari `../sihedaf_v3_1/build_contoh_ciptaan.py` (di sana berupa fungsi
  bersarang, tidak bisa diimpor).
