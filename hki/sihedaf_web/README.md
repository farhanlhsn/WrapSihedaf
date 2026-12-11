# HKI — hak cipta program komputer SIHEDAF-Web

Berkas untuk pencatatan hak cipta **program komputer** aplikasi web SiHEDAF (branch `web` repo ini: frontend Next.js,
layanan Node.js, layanan AI Python, gateway, Docker Compose), dengan format yang sama seperti
[`../sihedaf_v3_1/`](../sihedaf_v3_1/README.md) (SIHEDAF-MT). Diajukan lewat **MyBTP** (Unit KI dan Transfer Teknologi,
Bandung Techno Park) lalu ke DJKI. Folder ini hanya membaca kode web; tidak mengubah branch `web` maupun paket model.

Judul: **SIHEDAF-Web: Aplikasi Web Pemantauan Irama Jantung dan Deteksi Fibrilasi Atrium dari Wristband PPG**. Paket
model v3.1 di dalam web sudah tercakup di ciptaan SIHEDAF-MT; ciptaan ini mencakup aplikasinya.

| File | Isi |
|---|---|
| `sihedaf_web.pdf` | **Contoh ciptaan** (DJKI: satu PDF ≤ 20 MB berisi cover, manual penggunaan, program). Cover hanya logo + judul, seperti SIHEDAF-MT |
| `ambil_layar.py` | Menjalankan alur pengguna di stack web yang sedang berjalan (Playwright) → `aset/layar/*.png` + `layar.json` |
| `build_manual.py` | Merakit PDF: memotong tangkapan layar, menggambar penanda bernomor, daftar isi bernomor halaman; angka konfigurasi, konstanta AI, checksum, dan jumlah baris dibaca dari file monorepo web |
| `aset/layar/*.png` | Tangkapan layar utuh (1440×900 @2×, ponsel 390×844 @3×) dari akun uji fiktif *Budi Santoso* di stack lokal |
| `aset/layar/layar.json` | Per gambar: kotak potongan dan kotak elemen yang diberi penanda (piksel CSS), dicatat dari elemen halaman saat pengambilan |

Komponen desain (`komponen.py`) dan logo dipakai bersama dari `../sihedaf_v3_1/`.

## Membuat ulang (dari root repo)

Kode web dibaca dari worktree branch `web` (bawaan `../WrapSihedaf-web`, atau `--web` / env `SIHEDAF_WEB`):

```bash
git worktree add ../WrapSihedaf-web web          # sekali
python hki/sihedaf_web/build_manual.py           # cukup ini bila tangkapan layar tidak berubah
```

Tangkapan layar baru butuh stack web berjalan (`docker compose up -d` di worktree web) dan Playwright + Chromium
(`pip install playwright && playwright install chromium`, atau `--chromium <executable>` untuk browser berbasis
Chromium yang sudah terpasang). Butuh ±10 menit karena tiga rekaman simulator (normal, AF, derau):

```bash
python hki/sihedaf_web/ambil_layar.py --web ../WrapSihedaf-web
```

Jalankan pada database yang masih kosong (akun dibuat oleh skrip). Langkah `derau` sengaja terakhir: rekaman tanpa hasil
ikut terhitung "Ritme Normal" di ringkasan Riwayat (perilaku antarmuka saat ini), jadi tidak boleh ada di riwayat saat
halaman Riwayat dan laporan difoto. Tautan "buat kata sandi baru" diambil dari Mailpit (bawaan Compose) atau, bila
`SMTP_HOST` kosong, dari log auth-service (`--log-auth <file log>`). Setelah merakit, render halaman (`pypdfium2`) dan
lihat sebelum diserahkan.

Potongan dan penanda: `ambil_layar.py` mencatat kotak elemen (form, jendela hasil, kartu sinyal, tombol) ke
`layar.json`; `build_manual.py` memotong ke kotak itu (0,55 pt per piksel CSS, jadi teks UI ±1,9× lebih besar daripada
gambar layar penuh) dan menggambar bulatan nomor oranye berukuran sama di semua gambar. Jumlah penanda di gambar
diperiksa `assert` terhadap yang dirujuk teks. Bila tampilan web berubah, cukup ambil ulang; kotak ikut berubah.
Letak bulatan yang menutupi teks diatur di `ATUR_PENANDA`, dan potongan yang ikut memuat secuil latar dipersempit di
`ATUR_POTONG` (keduanya di `build_manual.py`, tanpa mengambil ulang gambar). Daftar isi dibuat dua lintasan
(`multiBuild`) sehingga nomor halamannya selalu sesuai; listing kode tidak menyisakan satu baris sendirian di halaman
baru.

Tangkapan layar 12 Desember 2026 dibuat dari web commit `5b3e93b` (isi kodenya; saat pengambilan masih perubahan lokal) yang dijalankan tanpa Docker (Postgres portabel
`pgserver`, layanan Node dan ai-service langsung, proxy Node pengganti nginx dengan aturan rute yang sama, `SMTP_HOST`
kosong), dengan Helium (Chromium 158), `prefers-reduced-motion` dan scrollbar disembunyikan. Jam di tangkapan layar
adalah jam pengambilan (malam hari).

## Yang masih harus diisi / ditanyakan

1. `IDENTITAS` di `build_manual.py`: **pencipta** dan **tanggal pertama kali diumumkan** masih `[ ]` (tidak dicetak di
   cover, tetapi dipakai di formulir MyBTP). Kode web dibuat anggota tim lain (commit monorepo 7 Desember 2026;
   frontend dari repo `SiHEDAF-FE`), jadi konfirmasi daftar pencipta ke mereka.
2. Sama seperti SIHEDAF-MT: templat surat pernyataan dan pengalihan hak dari BTP, KTP semua pencipta, PNBP.

## Catatan isi

- Bagian B mencetak 10 file inti utuh (protokol wristband, API pengukuran, penutupan sesi + pemanggilan AI, arti hasil,
  ai-service, detektor PPG, arti hasil di frontend, gateway, compose) dan tabel ukuran semua bagian (375 file, ±27.900
  baris). Seluruh 24 ribu baris frontend tidak dicetak. PDF saat ini dirakit dari web commit `5b3e93b`.
- Manual mengikuti perilaku web **setelah tiga perbaikan 12 Desember 2026** (branch `web`, commit `5b3e93b`; bila
  worktree web punya perubahan lokal, builder mencetak PERHATIAN dan bagian B menyebutnya):
  hasil "Sinyal tidak terbaca" terpisah dari "Hasil AI tidak tersedia", catatan irama cepat-teratur
  (`takikardia_teratur`) tampil di samping hasil AF/AFL, dan ringkasan Riwayat hanya menghitung hasil normal sungguhan
  sebagai Ritme Normal (AF/AFL dijumlah). Bila web berubah lagi, ambil ulang layar dan rakit ulang PDF.
- Gambar hasil AFL berasal dari simulator irama teratur ±130 bpm (mirip sinus takikardia), jadi dipakai untuk
  menunjukkan catatan irama cepat-teratur, bukan sebagai contoh flutter sungguhan; simulator tidak punya ritme flutter.
