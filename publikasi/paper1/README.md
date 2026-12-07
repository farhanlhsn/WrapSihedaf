# Paper 1: ICIMPACT 2027 (draf)

*Where Did the F1 Go? A Fixed-Model Decomposition of Performance Inflation in RR-Interval Atrial Fibrillation and Flutter
Classification.* Isi: C1–C3 + C5 dari [../kerangka_paper_evaluasi.md](../kerangka_paper_evaluasi.md); rencana dan aturan anti tumpang
tindih ada di [../rencana_dua_paper.md](../rencana_dua_paper.md). Tenggat EDAS: **30 November 2026**.

> **2 Desember 2026: tidak jadi dikirim ke ICIMPACT** (tidak ada dana). Versi jurnal untuk *Physiological Measurement* (penulis
> tunggal, jalur langganan) ada di [jurnal/](jurnal/README.md). Draf konferensi di bawah disimpan sebagai sumber.

| Berkas | Isi |
|---|---|
| `main.tex` | Naskah (IEEEtran conference, A4, bahasa Inggris). Semua angka lewat makro dari `angka.tex`. `\blindtrue` = versi anonim untuk submisi, `\blindfalse` = versi bernama |
| `angka.py` | Menghitung semua angka dari cache dengan `assert` terhadap ringkasan tiap versi, lalu menulis `angka.tex` (makro + baris Tabel I), `angka.json`, dan `gambar/*.pdf|png` |
| `refs.bib` | 24 referensi, metadata diverifikasi lewat Crossref/PubMed/arXiv. Lebih dari enam penulis dicetak "et al." (entri `IEEEtranBSTCTL`) |
| `IEEEtran.cls`, `IEEEtran.bst` | Dari CTAN (V1.8b, LPPL). Panitia meminta template konferensi IEEE standar, jadi ini sudah sesuai |
| `paper1_draft.pdf` | Hasil kompilasi terakhir |

## Membangun ulang (dari root repo)

```bash
python publikasi/paper1/angka.py
cd publikasi/paper1 && latexmk -pdf -outdir=_build main.tex && cp _build/main.pdf paper1_draft.pdf
```

Butuh cache `publikasi/dekomposisi_v1`, `oof_robust`, `v3_2`, `v11`, serta `v3_evaluasi_robust/laporan/_build/tables.json` (dari
`build_report.py --extract` v3). `_build/` jangan di-commit.

## Paper 2 dialihkan ke jurnal (29 November 2026)

Paper 2 tidak dikirim ke ICIMPACT (keputusan pemilik repo; rencana di [../paper2/rencana_jurnal.md](../paper2/rencana_jurnal.md)).
Penyesuaian di paper 1:

- Pendahuluan dan Batasan: "A companion study" → "A separate study in preparation" (masih [7], anonim).
- `refs.bib` → `anon_paper2`: "Companion submission, under review" → "Manuscript in preparation".
- Teks deklarasi EDAS diperbarui di [../submisi_edas.md](../submisi_edas.md) (opsional, hanya menjelaskan rujukan [7]).
- Kompilasi: 6 halaman A4, tanpa LaTeX warning; satu underfull hbox di abstrak (teks abstrak tidak diubah). Halaman 1, 2, 5, 6 (yang
  berubah tata letaknya) dirender dan dilihat. Metadata PDF kosong.

## Review eksternal putaran 2 (16 November 2026)

Empat butir lanjutan, semuanya dicek dulu ke naskah dan kode:

- **Diskusi vs Hasil**: "no RR-only model separated from the reference" bertentangan dengan 6 konfigurasi yang lebih buruk. Kini:
  tidak ada yang mengungguli referensi; 6 lebih buruk, 6 tidak terbedakan. Perbandingan arsitektur disebut bukti pendukung.
- **Klaim front-end dilunakkan**: "were not caused by" → "persisted on matched windows", dan cek ini "limits, but does not
  exclude" pengaruh seleksi window. `cocok.json` kini memuat jumlah pasien: subset ≤ 2 s punya 979 window AFL dari 6 dari 7 pasien
  AFL; subset waktu mulai sama persis hanya 256 window AFL dari **2** pasien AFL, jadi tidak mewakili (dan selisih 0,435-nya
  jangan dibaca sebagai estimasi yang lebih baik). Pasangan satu-ke-satu (di-assert di `pasangkan`) kini disebut di Metode E.
- **Stride**: "uniform 5-s stride" → satu aturan stride untuk semua kelas (maju 5 s setelah window diterima, 1 s setelah
  ditolak; front-end lama memakai kisi 5 s tetap). Butir 2 checklist Tabel III diselaraskan.
- **Batas klaim bias cross-fit**: Batasan menyebut 0,832 bukan estimasi generalisasi seluruh prosedur. Nested CV penuh tetap
  tidak dijalankan; hanya perlu bila keunggulan P2 mau dijadikan klaim utama.
- Pernyataan kode sempat diperluas (konfigurasi model, definisi fitur HRV), lalu dikembalikan ke teks semula atas keputusan
  pemilik repo (16 November 2026); hal yang sama berlaku untuk paper 2.
- Abstrak diringkas (190 → 175 kata) atas persetujuan pemilik repo: skor latih ulang 0,828, CI referensi, selisih 0,325, dan
  dua nilai P dikeluarkan; temuan utama dan angkanya tetap.
- Kompilasi: tetap 6 halaman A4, tanpa warning; keenam halaman dirender dan dilihat.

## Review eksternal putaran 3 (16 November 2026)

Reviewer menilai naskah "minor revision"; dua penyelarasan redaksi dikerjakan:

- Diskusi dan abstrak tidak lagi menyebut "the 50 Hz detector itself": kini "the 50 Hz detector pipeline with its quality gate
  scored only 0.016 below annotated beats", karena pencocokan window belum sepenuhnya mengisolasi efek detektor.
- Abstrak memuat "conditional on the trained fold models" pada kalimat perbandingan konfigurasi (kini ±180 kata).
- Kolom referensi di halaman terakhir diseimbangkan dengan paket `flushend` (hanya tata letak; entri [30] terbelah antar kolom).
- Kompilasi: 6 halaman A4, tanpa warning; keenam halaman dirender dan dilihat.

## Revisi setelah review eksternal (16 November 2026)

Review eksternal (model lain, 7 butir) dicocokkan dengan kode sebelum naskah diubah. Yang dikerjakan:

- **AUROC**: klaim "insensitive to class proportions" dihapus. AUROC one-vs-rest tidak invarian terhadap proporsi kelas secara
  umum; naskah kini hanya menyatakan bahwa di eksperimen ini nilainya tidak berubah.
- **Front-end pada window yang sama** (analisis baru, tanpa training): `python publikasi/dekomposisi_v1.py cocok` →
  `cache/publikasi/dekomposisi_v1/cocok.json` (butuh `.hea`/`.atr` di `data/afdb`; log di `logs/paper1_cocok.log`). Ekstraktor v2
  maju 1 s setelah window yang ditolak, jadi hanya 40% window detektor punya waktu mulai yang persis sama dengan window anotasi.
  Waktu mulai window front-end lama tidak disimpan di cache dan direkonstruksi dari aturan ekstraksinya (jumlah dan urutan label
  per rekaman di-assert sama). Pada window yang ada di ketiga set:

  | Pasangan | Window detektor | Detektor − anotasi | Front-end lama − detektor |
  |---|---|---|---|
  | Set masing-masing (Tabel I) | 100% | −0,016 [−0,028; −0,006] | −0,325 [−0,427; −0,200] |
  | Selisih waktu mulai ≤ 2 s | 97,6% | −0,015 [−0,027; −0,005] | −0,327 [−0,431; −0,200] |
  | Waktu mulai sama persis | 13,8% | −0,016 [−0,034; −0,003] | −0,435 [−0,571; −0,156] |

  Jadi kedua penurunan bukan akibat perbedaan window yang diloloskan. Naskah melaporkannya di Hasil A, Metode E, dan Batasan.
- **Bias cross-fit**: Metode C kini menyebut bias Normal dikunci 0, langkah grid 0,25, dan bahwa bias fold uji dipilih dari OOF
  empat fold lain (modelnya pernah dilatih dengan fold uji), jadi bukan nested CV penuh. Ini juga masuk Batasan.
- **Bootstrap bersarang**: Metode E menjelaskan di mana bias dipilih dan dinilai (pasien fold lain → pasien fold uji, bukan
  out-of-bag seperti BBC-CV), pasien sebagai satu unit, dan model tidak dilatih ulang. Di Hasil C dan Kesimpulan hasilnya kini
  disebut pemeriksaan robustness (vonis tidak berubah), bukan temuan utama.
- **04936**: disebut analisis sensitivitas evaluasi (model tidak dilatih ulang); Hasil C menulis bahwa estimasi titik naik tetapi
  CI melebar.
- **Pembanding**: naskah menyebut semua 12 konfigurasi memakai bias cross-fit yang sama dan vonis tidak dikoreksi multiplicity.
  Detektor P1 dijelaskan (gaya Pan–Tompkins, sitasi baru dicek di CrossRef) dan isi 16 fitur HRV diringkas.
- **Penyajian**: "single partition" → "one five-fold patient partition", caption Tabel I mencatat Δ dihitung sebelum pembulatan,
  dan "P0/P1 windows" dibedakan dari pipeline P0/P1/P2.
- **Tidak dikerjakan**: abstrak tidak dipangkas, set window tidak diganti nama, ukuran huruf gambar tetap (7 pt), dan nested CV
  penuh untuk bias (±100 training tambahan) tidak dijalankan.
- Kompilasi: **6 halaman A4 (tepat di batas panitia)**, 36 referensi, tanpa warning; keenam halaman dirender dan dilihat.

## Revisi 8 November 2026

- Abstrak dan kesimpulan membedakan reproduksi partisi tunggal (A–B) dari dekomposisi dengan 25 model fold tetap (C–I).
  Rujukan langkah di teks sudah sesuai dengan Tabel I.
- Teks membedakan efek memilih ulang bias pada bootstrap P2 vs P1 dari perubahan vonis P2 vs P0 saat rekaman 04936
  dikeluarkan dari evaluasi dan pemilihan bias.
- Metode menjelaskan sumber anotasi detak. Batasan mencatat bahwa urutan dekomposisi dan jendela yang diloloskan setiap
  front-end ikut menentukan selisih.

## Status (6 November 2026)

- Draf lengkap: 4 halaman isi + referensi (5 halaman; batas panitia 6 halaman **termasuk** referensi), 2 gambar, 3 tabel.
  Kompilasi tanpa warning. Setiap halaman sudah dirender dan diperiksa.
- Review internal pertama sudah dikerjakan. Perbaikannya:
  - huruf langkah dibuat berurutan A–I (cache tidak punya langkah C);
  - klaim "model tetap" dibatasi ke langkah C–I (A adalah skor yang dilaporkan dan B memakai lima model latih ulang);
  - P0/P1/P2 didefinisikan sebagai pipeline pada window uji detektor yang sama (P1 = bias tetap v2 0/+2/−3);
  - jumlah window per kelas ditambahkan;
  - forest plot ditulis "12 konfigurasi dari 9 model";
  - P disebut probabilitas bootstrap (fraksi resample dengan Δ > 0), bukan p-value.

*(Butir terakhir di atas terpotong pada berkas lama dan direkonstruksi dari naskah pada 13 November 2026.)*

## Pemeriksaan pra-submisi (13 November 2026)

- `angka.py` dijalankan ulang dari cache: `angka.tex` identik dengan versi 8 November.
- Label P di Gambar 2 kini "P < 0.01" bila P < 0,005 (sebelumnya tercetak "P = 0.00").
- Referensi [24] diperbaiki: judul dan penulis sesuai issue asli (Pau Folch, scikit-learn #32478); perbaikan PR #32540 dipastikan
  masuk changelog scikit-learn 1.8.0, jadi klaim "versi sebelum 1.8" di naskah benar.
- Semua sitasi yang dikutip dicek otomatis: DOI lewat CrossRef/DataCite (judul, tahun, penulis pertama, volume), arXiv lewat API
  arXiv. Hasilnya tidak ada referensi palsu atau metadata salah.
- Anonimitas: tidak ada nama, afiliasi, atau tautan repo di PDF; metadata PDF kosong. Issue scikit-learn dibuat orang lain.
- Kompilasi: 5 halaman A4 (batas 6), log tanpa warning. Semua halaman dirender dan dilihat.
- Sisa (keputusan pemilik repo): daftar penulis dan afiliasi, pernyataan kode untuk versi bernama, review pembimbing, unggah ke
  EDAS dengan paper 2 disebut sebagai submisi terkait.

## Pemeriksaan ulang (14 November 2026)

- Sitasi dicek ulang: 24 entri yang dikutip (tanpa `anon_paper2`) cocok dengan CrossRef/DataCite atau API arXiv; entri tanpa DOI
  (Moody 1983, Cawley 2010 JMLR, issue scikit-learn) sesuai sumbernya.
- Pendahuluan kini menyebut "twelve configurations of nine RR-interval models", sama dengan bagian hasil dan Gambar 2
  (sebelumnya "ten models from nine families", yang menghitung referensi).
- Gaya bahasa dirapikan di tiga kalimat (pitfall scikit-learn, batas grid bias, paragraf front-end di diskusi). Angka tidak berubah.
- Kompilasi: 5 halaman A4, tanpa warning; halaman 4 dirender dan dilihat.

## Companion study (16 November 2026)

Kedua naskah kini menyebut paper lainnya sebagai *companion study* (Pendahuluan, dan Batasan di paper 1); entri anonim di `refs.bib`
menjadi "Companion submission, under review". Teks deklarasi untuk EDAS ada di [../submisi_edas.md](../submisi_edas.md). Masih 5 halaman, tanpa warning.

## Keterbacaan untuk reviewer umum (16 November 2026)

HRV, out-of-fold, dan BBC-CV dijelaskan; sitasi model ditambahkan (LightGBM, TCN, InceptionTime, MiniRocket, XGBoost; DOI/arXiv dicek):
kini 30 referensi (BSTcontrol tidak dihitung). Tetap 5 halaman tanpa warning.
- Ditambahkan juga: ResNet (He et al. 2016), BiGRU (Schuster & Paliwal 1997; Cho et al. 2014), SVM (Cortes & Vapnik 1995), Nyström
  (Williams & Seeger 2001, NIPS 13, tanpa DOI). DOI dicek di CrossRef. Kini 35 referensi, tetap 5 halaman tanpa warning.

## Review ulang menyeluruh (16 November 2026)

`angka.py` dijalankan ulang (identik). Dua reviewer independen (subagent) membaca naskah dari awal. Perbaikan: keterangan Tabel I
(A–B partisi asli, C model baru, D–I model tetap); kalimat TCN tanpa klaim "improved" yang tidak diuji berpasangan; 0,816 dijelaskan sebagai
bias cross-fit di grid lama; run screening (LightGBM, ResNet1D, BiGRU pertama, bobot penuh) didefinisikan; "library setting" (bukan default)
dan sitasi issue sebagai bug sebelum perbaikan; CI langkah F memuat nol; definisi Holter, OOF, RBF, GRU; butir 2 daftar periksa; kalimat
"0,826 → 0,418 pada kondisi deploy asli" di diskusi; tanggal PDF dihapus (`\pdfinfoomitdate`, zona WIB). Tetap 5 halaman.
Belum: deskripsi algoritma detektor 50 Hz, recall AFL ketujuh pasien, ejaan tetap British (konsisten).

## AUROC per kelas (16 November 2026)

`python publikasi/dekomposisi_v1.py auroc` (±10 menit CPU) menulis `cache/publikasi/dekomposisi_v1/auroc.json`: AUROC one-vs-rest per kelas untuk
langkah D–I (huruf cache E–J), rata-rata 5 ulangan, CI dari resample pasien yang sama dengan Tabel I, paritas titik dengan sklearn di-assert.
Tabel I kini punya kolom AUROC dan Δ AUROC. Temuan: penjarangan stride AFL tidak mengubah macro AUROC (0,972 → 0,972; Δ CI [−0,001; 0,001])
meski macro-F1 turun 0,087, sedangkan front-end lama menurunkan AUROC 0,956 → 0,709. Tetap 5 halaman.
