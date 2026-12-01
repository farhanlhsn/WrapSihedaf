# Paper 1, versi jurnal: Physiological Measurement (IOP)

Keputusan pemilik repo (2 Desember 2026): paper 1 **tidak** dikirim ke ICIMPACT karena tidak ada dana. Paper ini akan dikirim
sendiri sebagai penulis tunggal ke jurnal hybrid lewat jalur langganan (tanpa biaya). Target: *Physiological Measurement* (IOP).
Draf konferensi (`../main.tex`, 6 halaman IEEE) tetap disimpan sebagai sumber dan tidak pernah dikirim ke mana pun.

| Berkas | Isi |
|---|---|
| `main.tex` | Naskah (article 12 pt, A4, spasi 1,5; abstrak terstruktur Objective/Approach/Main results/Significance; sitasi Harvard lewat natbib/plainnat; anonim untuk review double-anonymous IOP) |
| `angka_jurnal.py` | Angka tambahan dari cache (makro berawalan `J`), memakai `../angka.py` untuk semua angka versi konferensi |
| `angka_jurnal.tex`, `angka_jurnal.json` | Keluaran `angka_jurnal.py`. Jangan diedit manual |
| `gambar/forest_jurnal.pdf` | Gambar 2: 17 konfigurasi vs referensi P2 (selebar halaman) |
| `refs_tambahan.bib` | `anon_paper2j` (paper 2, under review) dan rujukan baru versi jurnal (DOI dicek di CrossRef) |
| `latexmkrc` | Bib dicari di folder ini dan di `..` (`refs.bib`) |
| `pernyataan_submisi.md` | Teks etik, AI, cover letter, dan daftar periksa untuk sistem submisi IOP |
| `paper1_jurnal_draft.pdf` | Hasil kompilasi terakhir (22 halaman) |
| `deteksi_detak.py` | Metrik deteksi detak gaya EC57 kedua front-end → `cache/publikasi/paper1_jurnal/deteksi_detak.json` |
| `analisis_cepat.py` | Urutan pooling, Se/Sp per kelas langkah stride, leave-one-AFL-patient-out → `analisis_cepat.json` |
| `banding_resep.py` | Banding berpasangan resep vs resep pada model yang sama → `cache/publikasi/paper1_jurnal/banding_resep.json` (jalankan sebelum `angka_jurnal.py`) |

## Membangun ulang (dari root repo)

```bash
python publikasi/paper1/angka.py
python publikasi/paper1/jurnal/banding_resep.py   # ±10 menit CPU per pasangan yang belum ada di cache
python publikasi/paper1/jurnal/deteksi_detak.py   # ±5 menit, butuh sinyal data/afdb
python publikasi/paper1/jurnal/analisis_cepat.py  # ±15 menit CPU
python publikasi/paper1/jurnal/angka_jurnal.py
cd publikasi/paper1/jurnal && latexmk -pdf -outdir=_build main.tex && cp _build/main.pdf paper1_jurnal_draft.pdf
```

Butuh cache yang sama dengan versi konferensi, ditambah `cache/v11/{bigru/under,bigru/over,xgboost/under,xgboost/smote,xgboost/bobot_penuh}` dan
`cache/v18/ringkasan.json`.

## Yang berubah dari versi konferensi (2 Desember 2026)

Tanpa training atau eksperimen baru. Semua tambahan diambil dari cache yang sudah ada, dan `angka_jurnal.py` meng-`assert` kecocokannya
dengan angka versi konferensi.

- **Konfigurasi 12 → 16.** Ditambah XGBoost bobot penuh dan tiga konfigurasi resampling di dalam fold latih (v11: BiGRU undersampling dan
  oversampling acak, XGBoost SMOTE). Ketiganya **lebih buruk** dari referensi. Totalnya: 10 lebih buruk, 6 tidak terbedakan, tidak ada
  yang lebih baik.
- **Bias nested sepenuhnya (v18).** Macro-F1 referensi 0,832 → 0,830 (Δ −0,002 [−0,007; 0,011]). Batasan "bukan nested CV penuh" di versi
  konferensi kini dijawab di Hasil 4.5; batasan yang tersisa: hanya bias yang dipilih ulang, dan model referensi tidak dilatih ulang
  di loop luar.
- **Recall AFL per pasien (Tabel 4) dan asal AFL palsu.** Ini butir yang di README versi konferensi tercatat "belum". P0 punya recall
  lebih tinggi di semua pasien AFL, tetapi AFL palsunya 8× lebih banyak (2.240 vs 274 per ulangan; 47% vs 9% di pasien tanpa AFL).
- **Tabel baru.** Tabel 1 (set window), Tabel 3 (front-end pada window berpasangan, yang di versi konferensi hanya ada di teks), dan
  Tabel 7 (daftar periksa) kini punya kolom "kegagalan yang teramati".
- Bagian Background dipisah dari Pendahuluan. Diskusi diperluas: efek stride sebagai bias sampling, implikasi front-end untuk wearable,
  dan resep vs arsitektur.
- Paper 2 dirujuk sebagai "Anonymous (2026), manuscript under review" (HISS).

Kompilasi: 17 halaman A4, tanpa warning LaTeX/BibTeX. Abstrak ±290 kata. Halaman 1, 5, 7, 8 dan 10–15 sudah dirender dan dilihat.

## Review internal (2 Desember 2026)

Dua reviewer independen (subagent): satu sebagai reviewer PMEA, satu mencocokkan setiap angka dengan cache dan kode. Temuan yang
dicek lalu diperbaiki:

- **Konfigurasi yang terlewat:** XGBoost undersampling (`cache/v11/xgboost/under`, run penuh) tidak ikut dilaporkan. Kini ada 17
  konfigurasi: 11 lebih buruk, 6 tidak terbedakan.
- **Klaim resampling salah untuk model fitur.** Dibandingkan berpasangan dengan model yang sama berbobot lunak, untuk XGBoost semua
  bentuk penyeimbangan (bobot penuh, SMOTE, undersampling) justru lebih baik. Untuk BiGRU-2 resampling lebih buruk; bobot penuh
  memperbaiki TCN (P = 0,98). Tabel 4 baru memuat 8 banding berpasangan dari `banding_resep.py`: 5 dibaca dari cache v11, 3 dihitung
  baru dari OOF v11 tanpa training, ±10 menit CPU per pasangan.
- **Bukan hanya front-end yang menurunkan AUROC.** Langkah detektor juga sedikit menurunkannya (0,969 → 0,956). Abstrak dan Diskusi
  diperbaiki.
- **"100% alarm 08378" diganti** dengan recall AFL 0,96 → 0,96, supaya tidak bertentangan dengan Tabel 5.
- **Aturan vonis P vs CI 95%** dijelaskan; langkah F kini menyebut P = 0,033.
- **Kesimpulan 04936 dan bagian *Significance* dilunakkan.**
- **Rincian metode yang ditambahkan:** resep referensi (bobot kelas penuh), strata bootstrap, F1 per fold, resampling 50 Hz
  (polyphase), batas 150 bpm front-end lama, dua rekaman `.qrsc` (05091, 07859), dan non-konvergensi MiniRocket (11/25 fold).
- **Penamaan:** BiGRU-1 dan BiGRU-2 kini dibedakan.
- **Rujukan baru:** Tateno & Glass, Varoquaux, dan Saito & Rehmsmeier (DOI dicek di CrossRef), serta Lake & Moorman dan Petrėnas
  (disalin dari `paper2/refs.bib`, yang sudah diverifikasi di sana).

Saran reviewer yang **tidak** dikerjakan karena butuh analisis atau keputusan baru:

- metrik deteksi detak (EC57) untuk kedua front-end;
- urutan dekomposisi alternatif;
- jackknife/BCa;
- notasi P0/P1/P2 yang diganti total;
- daftar periksa TRIPOD+AI;
- repositori kode anonim untuk reviewer.

Sebagian sudah dicatat di Batasan.

Kompilasi: 19 halaman, abstrak 297 kata, tanpa warning. Halaman 1, 5, 6, 8–12, dan 14 dirender dan dilihat.

## Analisis tambahan dari saran reviewer (2 Desember 2026)

Semua evaluasi saja, tanpa training baru.

- **Metrik deteksi detak gaya EC57** (`deteksi_detak.py` → `cache/publikasi/paper1_jurnal/deteksi_detak.json`, ±5 menit, 6 proses).
  Paritas di-assert: detektor yang dijalankan ulang menghasilkan window `dataset_v2_detector` yang identik, dan front-end lama
  menghasilkan semua urutan RR `old_frontend.npz`.
  - **Detektor 50 Hz:** Se 0,954, +P 0,953 (AFL 0,99/0,89), jitter SD 19 ms. Median Se per rekaman 0,98; satu rekaman jauh di bawah
    (07162, Se 0,31).
  - **Front-end lama:** Se 0,692, +P 0,551. Di 6 rekaman (termasuk 08378) puncaknya rata-rata 108–224 ms setelah R, artinya yang
    terkunci gelombang lain. Setelah pergeseran itu dibuang: Se 0,911, +P 0,725. Detak dengan RR < 400 ms hanya terdeteksi
    0,60 (detektor 0,93), sesuai batas jarak puncak 0,4 s. Ini 26% detak AFL.
  - Masuk ke naskah sebagai Tabel 4. Batasan "metrik deteksi detak belum dihitung" dihapus.
- **Analisis cepat** (`analisis_cepat.py` → `analisis_cepat.json`):
  - **Urutan:** efek pooling diukur ulang di window detektor. Hasilnya +0,028 untuk P0 dan +0,067 untuk P2, padahal di window P0
    +0,070. Jadi besar efek bergantung pada urutan.
  - **Se/Sp per kelas** untuk langkah stride berubah paling banyak 0,004, sementara macro-F1 turun 0,087. Ini memastikan efek stride
    murni efek prevalensi.
  - **Leave-one-AFL-patient-out** (Tabel 8): P2 vs P0 menjadi tidak terbedakan bila 04908, 04936, **atau** 08378 dikeluarkan
    (P = 0,94); P2 vs P1 tetap lebih baik untuk setiap pasien. Hasil tanpa 04936 sama dengan cache v3.2 (di-assert). Abstrak,
    Hasil, Diskusi, daftar periksa butir 6, dan Kesimpulan diperbarui: kerapuhan P2 vs P0 tidak hanya karena 04936.

Kompilasi: 21 halaman, abstrak ±300 kata, tanpa warning. Halaman 1, 7, 9, 10, dan 13 dirender dan dilihat.

**Notasi (2 Desember 2026, permintaan pemilik repo; hanya versi jurnal).**
- Set window kini $W_\mathrm{dense}$ (stride per kelas), $W_\mathrm{ann}$ dan $W_\mathrm{det}$ (stride seragam; R-peak anotasi
  atau detektor 50 Hz), dan $W_\mathrm{dep}$ (front-end lama). P0/P1/P2 hanya dipakai untuk pipeline, sama dengan paper 2.
- Tabel 1 kini memuat kelima set beserta jumlahnya. Tabel 2 dan Gambar 1 (`gambar/dekomposisi_jurnal.pdf`, dibuat
  `angka_jurnal.py`) memakai notasi baru.
- `../main.tex`, `../angka.tex`, `../angka.py`, `../gambar/`, dan paper 2 tidak diubah.
- Kompilasi: 20 halaman, tanpa warning. Halaman 4, 5, 8, dan 9 dirender dan dilihat.

**Butir kecil (2 Desember 2026).**
- **Lampiran A (Tabel A1): ukuran semua model.** Jumlah parameter model DL dihitung dari arsitektur v2 dan di-`assert` sama dengan
  cache. ResNet1D berukuran 107.011 parameter.
- **BiGRU-1 dan BiGRU-2 ternyata arsitektur yang sama** (`BiGRUAttention` v2, 7.172 parameter). v11 mengimpornya, tidak menulis
  ulang. Kalimat "a second BiGRU implementation" diganti: BiGRU-2 adalah arsitektur yang sama yang dilatih ulang di kerangka v11.
  Begitu pula "nine models" → "eight model types".
- **Kalimat daya uji:** setengah lebar CI berpasangan 0,012–0,135 (median 0,059), jadi selisih macro-F1 di bawah ±0,06 biasanya
  tidak terbedakan.
- **Rujukan reviewer:**
  - Faust 2018 dan Andersen 2019 (DOI dicek di CrossRef);
  - Demšar 2006 dan Benavoli 2017 (dicek di halaman JMLR);
  - Bouthillier 2021 (dicek di API arXiv);
  - standar ANSI/AAMI EC57:2012.
- **Pedoman PMEA:** abstrak terstruktur **maks. 250 kata** (sebelumnya ±300, kini ±240); *research paper* normalnya ≤ 8.000 kata
  (isi Pendahuluan s.d. Kesimpulan ±6.700 kata); sitasi Harvard. Akronim tak terdefinisi (AUROC) dibuang dari abstrak.

Kompilasi: 22 halaman, tanpa warning. Halaman 1, 5, 15, dan 22 dirender dan dilihat.

Masih belum dikerjakan:

- daftar periksa TRIPOD+AI (opsional, sebagai lampiran);
- repositori kode anonim (keputusan pemilik repo);

## Belum

- Pemilik repo membaca naskah dari awal. Gaya bahasa belum dipoles.
- Isi pernyataan etik (lihat `pernyataan_submisi.md`).
- Keputusan rilis kode (sekarang tertulis "upon acceptance").
- Cek terakhir *author guidelines* PMEA tepat sebelum submit (batas abstrak 250 kata dan ≤ 8.000 kata sudah dicek 2 Desember 2026).
