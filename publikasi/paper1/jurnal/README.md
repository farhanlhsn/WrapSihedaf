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
| `paper1_jurnal_draft.pdf` | Hasil kompilasi terakhir (19 halaman) |
| `banding_resep.py` | Banding berpasangan resep vs resep pada model yang sama → `cache/publikasi/paper1_jurnal/banding_resep.json` (jalankan sebelum `angka_jurnal.py`) |

## Membangun ulang (dari root repo)

```bash
python publikasi/paper1/angka.py
python publikasi/paper1/jurnal/banding_resep.py   # ±10 menit CPU per pasangan yang belum ada di cache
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

## Belum

- Pemilik repo membaca naskah dari awal. Gaya bahasa belum dipoles.
- Isi pernyataan etik (lihat `pernyataan_submisi.md`).
- Keputusan rilis kode (sekarang tertulis "upon acceptance").
- Cek ulang batas abstrak dan format di halaman *author guidelines* PMEA sebelum submit.
