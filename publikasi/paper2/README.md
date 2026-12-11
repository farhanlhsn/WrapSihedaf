# Paper 2: uji stres sinus takikardia (draf; dialihkan ke jurnal)

> **29 November 2026:** paper 2 **tidak** dikirim ke ICIMPACT. Versi jurnal disiapkan (target pertama Physiological Measurement, jalur
> langganan tanpa biaya); rencana, analisis tambahan A/B, dan hasilnya di [rencana_jurnal.md](rencana_jurnal.md). Draf 6 halaman di
> bawah tetap sebagai dasar. Keterangan venue ICIMPACT di bawah adalah riwayat.

*Sinus Tachycardia Is a Blind Spot of RR-Interval Atrial Fibrillation and Flutter Classifiers* (judul dipersingkat 16 November
2026; sebelumnya ditambah "Trained on the MIT-BIH AFDB: A Stress Test with Synthetic, Clinical and Exercise ECG"). Isi: C4 dari [../kerangka_paper_evaluasi.md](../kerangka_paper_evaluasi.md); aturan
anti tumpang tindih dengan paper 1 ada di [../rencana_dua_paper.md](../rencana_dua_paper.md). Venue: **ICIMPACT 2027**, sama dengan paper 1 (dipilih 6 November 2026 setelah EMBC dibatalkan
karena biaya). Tenggat EDAS **30 November 2026**. Aturannya: template IEEE, maks. 6 halaman termasuk referensi, review blind.

| Berkas | Isi |
|---|---|
| `main.tex` | Naskah (IEEEtran conference, A4, bahasa Inggris). Semua angka lewat makro dari `angka.tex`. `\blindtrue` = versi anonim untuk submisi |
| `angka.py` | Menghitung semua angka dari cache v3.2, v3.3, v7, v8, v11 dengan `assert` terhadap ringkasan tiap versi, lalu menulis `angka.tex` (makro + baris Tabel I), `angka.json`, dan `gambar/*.pdf|png` |
| `tambahan.py` | Analisis tambahan dari cache (tanpa training): sebaran prediksi di flutter 08378 untuk 16 konfigurasi dan cakupan conformal P2 → `cache/publikasi/paper2/tambahan.json` (±10 menit CPU, bisa dilanjutkan) |
| `latihan_v11.py` | EKG latihan fisik untuk enam konfigurasi v11 yang tidak dijalankan v3.3 (inferensi model fold tersimpan + bias fold, dengan uji paritas) → `cache/publikasi/paper2/latihan_v11.json` |
| `cek_gelombang_p.py` | Sampel acak 20 strip EKG latihan ≥ 120 bpm (seed 2026, satu per subjek) untuk cek visual gelombang P; gambar ke `cache/publikasi/paper2/gelombang_p/` |
| `penilaian_gelombang_p.json` | Arsip penilaian visual awal untuk pemeriksaan eksploratif |
| `refs.bib` | Referensi yang dipakai naskah: `refs_kandidat.bib` + `domazetoski2022` (paper 1) + `anon_paper1` |
| `refs_kandidat.bib`, `catatan_literatur.md` | 48 entri terverifikasi (Crossref/PubMed/arXiv/FDA/IFU) dan catatan apa yang tiap sumber dukung, termasuk koreksi klaim lama |
| `IEEEtran.cls`, `IEEEtran.bst` | Dari CTAN (V1.8b), sama dengan paper 1 |
| `rencana_jurnal.md` | Rencana versi jurnal (29 Nov 2026, bila paper 2 tidak ke ICIMPACT): jurnal target, klaim, kerangka, peta angka ke cache v16.x, analisis baru A–D dan hasilnya |
| `jurnal/RANCANGAN.md`, `jurnal/analisis.py` | Analisis A (flutter cepat-teratur di luar AFDB, dikunci; hash di `logs/paper2_jurnal_praregistrasi.log`) dan B (alarm per pita detak, 14 data, paritas ke ringkasan lama). `python publikasi/paper2/jurnal/analisis.py` (±3 menit CPU) → `cache/publikasi/paper2/jurnal/{a,b}.json` |
| `jurnal/pubmed_cari.py`, `jurnal/pubmed_2026-11-29.json` | Penelusuran PubMed terdokumentasi (4 kueri, 47 hasil); ringkasan di `catatan_literatur.md` §3.1 |
| `jurnal/main.tex`, `jurnal/paper2_jurnal_draft.pdf` | **Naskah versi jurnal** (target Physiological Measurement): `article` 12 pt, sitasi Harvard (natbib/plainnat, wajib di PMEA), anonim (review double-anonymous). Memakai `../angka.tex` + `jurnal/angka_jurnal.tex` |
| `jurnal/angka_jurnal.py` | Makro, 4 tabel (dataset & peran, flutter luar AFDB, episode S1 vs R, pita detak) dan gambar `jurnal/gambar/pita_lintas.pdf`, dari `a.json`/`b.json` dan ringkasan v16.2–v16.9 dengan assert |
| `jurnal/refs_tambahan.bib`, `jurnal/latexmkrc` | 13 referensi baru (DOI dicek lewat doi.org) + dua entri dari `paper1/refs.bib`; latexmkrc menambahkan folder ini dan `..` ke BIBINPUTS |
| `jurnal/pernyataan_submisi.md` | Draf pernyataan etik, penggunaan AI, cover letter, dan daftar periksa sebelum submit |

Membangun ulang versi jurnal (dari root repo):

```bash
python publikasi/paper2/jurnal/analisis.py
python publikasi/paper2/jurnal/angka_jurnal.py
cd publikasi/paper2/jurnal && latexmk -pdf -outdir=_build main.tex && cp _build/main.pdf paper2_jurnal_draft.pdf
```

## Membangun ulang (dari root repo)

```bash
python publikasi/paper2/tambahan.py   # sekali saja; hasilnya dibaca angka.py
# sekali saja: tahap bias, fitur, prediksi <kunci>, ringkas (lihat docstring latihan_v11.py; MiniRocket butuh venv aeon)
python publikasi/paper2/angka.py
cd publikasi/paper2 && latexmk -pdf -outdir=_build main.tex && cp _build/main.pdf paper2_draft.pdf
```

Butuh cache `v3_2`, `v3_3` (termasuk `jendela.npz`, `prediksi.npz`), `v7`, `v8`, `v11`, `v13`, `v16.1`, `v16.5`,
`oof_robust` (termasuk OOF v7), `v8/oof`, OOF per fold `v11`, `publikasi/paper2/tambahan.json`, `dataset_v2_detector.npz`, dan
`v3_evaluasi_robust/laporan/_build/tables.json`.

## Revisi setelah review eksternal (16 November 2026)

Review eksternal (model lain) dicocokkan dengan naskah, kode, dan cache sebelum naskah diubah. Yang dikerjakan:

- **Recall AFL vs alarm AF/AFL di 08378** (`tambahan.py`; recall di-assert sama dengan ringkasan tiap versi). Tabel I mendapat kolom
  alarm, dan Gambar 3 kini memakai alarm, bukan recall. Untuk varian training:

  | Konfigurasi | Normal | AF | AFL (= recall) | Alarm |
  |---|---|---|---|---|
  | P2 | 0% | 4% | 96% | 100% |
  | + sintetis 100–130 | 26% | 3% | 71% | 74% |
  | + sintetis 100–160 | 47% | 0% | 53% | 53% |
  | + Chapman | 43% | 57% | 0% | 57% |
  | + Chapman tanpa label AFL | 49% | 0% | 51% | 51% |

  Kesimpulan trade-off tetap, tetapi kalimat lama yang membandingkan recall AFL varian dengan alarm gerbang diganti: varian masih
  mengalarmkan 51–74% window flutter, gerbang 0%. Kolom alarm juga membedakan model lain (mis. TCN bobot lunak: recall 0,01,
  alarm 79%; XGBoost 0,05 vs 84%; P1 0,64 vs 100%).
- **Conformal**: cakupan empiris di fold uji AFDB 89,7% (target 90%; AFL 54%). Semua ambang per fold < 0,5 (0,19–0,498), jadi
  himpunan prediksi hanya singleton (95,2%) atau kosong (4,8%). Varian "himpunan memuat Normal dan kelas lain" karenanya tidak
  pernah bisa menyala; naskah lama menulis "0,0% uncertain" seolah itu temuan. Hasil dan Diskusi ditulis ulang, Metode menjelaskan
  skor, kalibrasi per fold, dan ambang paket (pendekatan).
- **Gerbang ECGFounder**: Metode menulis rumus keputusan (softmax atas tiga logit: AF, AFL, sinus terkuat), bahwa itu aturan kita
  di atas model multilabel, tanpa ambang yang disetel, skornya bukan probabilitas terkalibrasi, dan gerbang dinilai sebagai
  detektor mandiri. "default threshold" di Batasan dihapus.
- **Metode lebih mandiri**: jumlah window tambahan per fold (6.000 sintetis = 4,5%; ±33.100 Chapman, ±6.100 berlabel AFL), fold
  pasien Chapman, cara bias paket P2 dipilih (OOF pooled), konfigurasi yang diuji di latihan fisik, dan subset Icentia11k
  (115.722 window, 2.420 pasien).
- **Episode**: "presumed false alarms", window yang ditolak quality gate memutus run (Metode + Batasan), dan dasar aturan 30 s
  diperhalus ("conventionally required"; berlaku untuk AF + AFL sebagai pilihan operasional).
- **Lain-lain**: CI selisih berpasangan (−34,5 [−41,0; −28,2] dan −38,1 [−45,4; −30,9] poin), "deployed" diganti "packaged for
  the device", batas generalisasi ke konfigurasi yang diuji, ambang sintetis dibaca bersama kurva, abstrak diringkas, kolom
  referensi halaman akhir diseimbangkan (`flushend`).
- Angka lama di `angka.tex` tidak berubah (dibandingkan dengan versi sebelum revisi); hanya makro baru dan kolom Tabel I.
- Kompilasi: 6 halaman A4 (batas panitia), tanpa warning; keenam halaman dirender dan dilihat.

## Tabel I dilengkapi: enam konfigurasi lagi di EKG latihan fisik (16 November 2026)

Reviewer bertanya kenapa hanya 6 dari 12 konfigurasi AFDB-only yang diuji di latihan fisik. v3.3 memang hanya menjalankan BiGRU
(dua bobot) dan TCN bobot penuh; alasan pemilihannya tidak tercatat. Atas keputusan pemilik repo, enam sisanya dijalankan
(`latihan_v11.py`, tanpa training, folder v3.3 tidak diubah):

| Konfigurasi | Alarm ≥ 120 bpm, perangkat [CI 95%] | R-peak referensi | Δ vs P2 |
|---|---|---|---|
| TCN, bobot lunak | 81,7% [76,8; 86,4] | 77,1% | −16,7 poin |
| InceptionTime, bobot lunak | 77,1% [72,1; 82,6] | 77,0% | −21,3 |
| InceptionTime, bobot penuh | 80,7% [75,7; 85,4] | 82,4% | −17,7 |
| MiniRocket + regresi logistik | 73,8% [70,4; 77,2] | 77,3% | −24,6 |
| XGBoost (fitur HRV) | 85,0% [81,2; 88,9] | 87,2% | −13,4 |
| SVM RBF (fitur HRV) | 82,9% [77,8; 87,1] | 80,3% | −15,5 |

Rentang 12 konfigurasi AFDB-only kini 73,8–99,9% (sebelumnya 88,9–99,9% untuk 6 konfigurasi); keempat varian dengan contoh
sinus takikardia (60,3–70,9%) tetap yang terendah. Pembuktian sebelum hasil dipakai:

- **Alur**: TCN bobot penuh dijalankan lewat skrip yang sama dan menghasilkan prediksi per window yang 100% sama dengan
  `cache/v3_3/prediksi.npz` (88,9% [85,0; 92,5]).
- **Model**: tiap model fold dicocokkan dengan keluaran tersimpannya (2.000 window OOF AFDB + 4.600 window uji stres). XGBoost dan
  MiniRocket persis 0; InceptionTime ≤ 3e-4; SVM ≤ 6e-4 (dilatih dengan scikit-learn 1.6.1, argmax sama ≥ 99,9%).
- **Perangkat**: TCN bobot lunak hanya tereproduksi di CPU (selisih 3e-6; di GPU sampai 7e-3), TCN bobot penuh sebaliknya. Skrip
  memilih perangkat yang mereproduksi keluaran tersimpan fold (0, 0).
- **Fitur HRV**: dihitung dari IBI float64 dengan mengulang ekstraksi v3.3 (X, M, dan metadata 12.740 window di-assert identik
  dengan `jendela.npz`), karena X hanya menyimpan 30 detak pertama (75 window punya lebih dari 30 detak).

Di naskah: kalimat "run for a subset" dan butir Batasan "Exercise results cover 6 configurations" dihapus, Gambar 3 memuat 16
konfigurasi. Tetap 6 halaman, tanpa warning; keenam halaman dirender dan dilihat.

## Review eksternal putaran 2 (16 November 2026)

Reviewer menaikkan penilaian (7,5 → 8,3, "condong weak accept"). Sisa catatannya dicek ke kode lalu dikerjakan:

- **Conformal bukan split conformal baku.** Di `takikardia_asli.abstain_afdb`, ambang fold uji k dihitung dari skor OOF empat fold
  lain, dan skor itu dihasilkan model fold *lain* (bukan model yang menilai fold k); window satu pasien juga saling bergantung.
  Jadi jaminan split conformal tidak berlaku ketat. Metode kini menyebutnya varian out-of-fold dan hanya melaporkan cakupan
  empiris; kata "Split" dan klaim "calibration and test data are exchangeable" di Diskusi dihapus.
- **Cakupan keseluruhan vs AFL.** Diskusi kini menyebut 89,7% keseluruhan bersama 54% untuk AFL (jaminan marginal tidak
  melindungi tiap kelas), dan menutup bahwa temuan ini berlaku untuk prosedur yang diuji, bukan conformal secara umum.
- **Abstrak.** "stopped calling synthetic regular rhythms Normal" diganti dengan definisi ambang yang sebenarnya (denyut pertama
  dengan < 50% window ditebak Normal).
- **Reproduksibilitas.** Nama berkas checkpoint ECGFounder ditambahkan di Metode. Pernyataan kode sengaja **tidak** diperluas
  (keputusan pemilik repo, 16 November 2026).
- Putaran 3 (penyempurnaan): "did not help" → "provided limited benefit" untuk conformal, dengan angka 12,9% ditandai dan
  86% tetap alarm. Pernyataan kode tetap tidak diperluas.
- Kompilasi: 6 halaman A4, tanpa warning; keenam halaman dirender dan dilihat.

## Revisi 8 November 2026

- Hasil utama adalah 99,2% alarm P2 pada 1.743 EKG sinus takikardia klinis berlabel dokter. Hasil latihan dilaporkan
  sebagai alarm pada EKG latihan ≥ 120 bpm karena label ritmenya tidak tersedia.
- `angka.py` memasangkan window EPFL dan Wrist berdasarkan dataset, subjek, rekaman, dan waktu mulai. Di kedua mode,
  P2 mengalarmkan seluruh 192 window berpasangan dari 24 subjek yang lolos penyaringan dan mencapai ≥ 120 bpm.
- Klaim tentang data latih ditulis sebagai interpretasi hasil. Trade-off recall flutter 2:1 dibatasi pada rekaman 08378.
- Penilaian awal gelombang P dipindahkan dari naskah ke catatan eksploratif di bawah.

## Cek visual gelombang P (penilaian awal, 6 November 2026)

Asisten AI melakukan penilaian awal ini. Hasilnya memerlukan pemeriksaan klinisi sebelum dapat dipakai sebagai bukti.
Untuk membuat ulang gambar strip, jalankan `python publikasi/paper2/cek_gelombang_p.py` dengan data di `data/epfl_hi`,
`data/wrist`, dan `data/ephnogram`.

| Kategori | Strip |
|---|---|
| Gelombang P jelas di depan setiap QRS | #4, #9, #10, #13, #18 |
| Kemungkinan ada P (kecil atau menyatu dengan T) | #1, #7, #14, #15, #19 |
| Tidak bisa dinilai | #2, #3, #6, #11, #12, #17 (noise gerak/baseline); #5, #8, #16, #20 (fusi P–T pada detak tinggi) |
| Gelombang flutter atau RR tidak teratur | tidak ada |

Pada 6 dari 8 strip EPHNOGRAM, penilaian awal menandai dugaan posisi R-peak pada gelombang T atau di awal QRS.

## Status (6 November 2026)

- Draf sesuai aturan ICIMPACT: 5 halaman A4 termasuk 26 referensi (batas 6), anonim, 3 gambar, 1 tabel. Kompilasi tanpa warning;
  setiap halaman sudah dirender dan diperiksa.
- Tumpang tindih dengan paper 1 dikurangi:
  - kolom Macro-F1 AFDB per model dibuang dari Tabel I;
  - paper 1 dan paper 2 saling mensitasi secara anonim (`anon_paper1` / `anon_paper2`).
- Data tambahan: sinus takikardia klinis berlabel dokter dari Chapman–Shaoxing dan Ningbo (1.743 EKG ≥ 120 bpm).

*(Butir terakhir di atas terpotong pada berkas lama dan direkonstruksi dari naskah pada 13 November 2026.)*

## Pemeriksaan pra-submisi (13 November 2026)

- `angka.py` dijalankan ulang dari cache. Kolom "AFDB Normal" di Tabel I pada `angka.tex` lama masih berisi Macro-F1 mentah
  (mis. 0.9953945943432708), padahal headernya "% alarm ≥ 120 bpm". Kodenya sudah dibetulkan 8 November, tetapi `angka.tex` belum
  dibuat ulang. Sekarang kolom itu benar (P2: 95%) dan sesuai dengan teks bagian III-A.
- Semua sitasi yang dikutip dicek otomatis: DOI lewat CrossRef/DataCite; dokumen FDA dan IFU Kardia bisa dibuka (HTTP 200). Hasilnya
  tidak ada referensi palsu. Tahun Jarchi (2017 di bib, 2016 di CrossRef) sesuai sitasi resmi MDPI *Data* 2017, 2, 1.
- Penilaian gelombang P tidak ada di naskah lagi (lihat catatan eksploratif di atas), jadi tidak menghambat submisi.
- Kompilasi: **4 halaman** A4 termasuk 26 referensi (batas 6), anonim, log tanpa warning. Semua halaman dirender dan dilihat.
- Sisa (keputusan pemilik repo): daftar penulis dan afiliasi, pernyataan kode, review pembimbing, apakah sisa 2 halaman dipakai,
  unggah ke EDAS dengan paper 1 disebut sebagai submisi terkait.

## Tambahan mitigasi eksploratif (14 November 2026)

Atas keputusan pemilik repo (13 Nov), sisa halaman dipakai untuk bagian **Exploratory mitigation** (Metode II-D, Hasil III-E,
Tabel II, satu paragraf diskusi, batasan, abstrak, dan kesimpulan). Naskah jadi **5 halaman** dengan 30 referensi.

- **Sistem:** P2 dibandingkan dengan gerbang ECGFounder 1-lead zero-shot **D-0** (v16.1: AF bila pAF + pAFL > pSinus, ambang bawaan,
  tanpa parameter yang disetel), plus aturan episode AF ≥ 30 s (v16.5). D-1 (t = −1) sengaja tidak dipakai: ambangnya dipilih setelah
  melihat kurva yang memuat data latihan fisik yang sama (v16.1).
- **Angka** dihitung `kumpulkan_fondasi()` di `angka.py` dari cache v16.1/v16.5/v13. Assert yang dipasang:
  - alarm P2 latihan sama dengan Tabel I;
  - metrik episode D-1 dan v3.1 yang dihitung ulang lewat `v16.5_episode_30s/episode.py` sama dengan cache v16.5 (latihan dan AFDB);
  - alarm palsu per jam D-0 tanpa aturan sama dengan v16.1.
- **Angka baru** (belum ada di cache mana pun): D-0 + 30 s memberi 0,0 alarm palsu/jam pada 30 jam latihan (52 subjek; P2 + 30 s: 8,8),
  dan di AFDB Se episode ≥ 30 s 0,866 (P2 0,947), alarm palsu 0,08/jam (P2 1,59).
- **Biaya yang ditulis jujur:**
  - Se window AFDB 0,893 vs 0,934 (Δ −0,040 [−0,086; −0,002]);
  - 34% window AFL 2:1 di 08378 disebut sinus;
  - Se Icentia11k 0,767 vs 0,871.
- **Pembanding klinis gerbang:** PTB-XL STACH (811 rekaman), bukan Chapman. EKG Chapman tidak tersimpan dalam bentuk gelombang 50 Hz,
  jadi ECGFounder belum pernah dijalankan di sana.
- **Referensi baru** (DOI/arXiv dicek di CrossRef dan API arXiv):
  - Li 2025 (ECGFounder, NEJM AI);
  - Wagner 2020 (PTB-XL);
  - Van Gelder 2024 (pedoman ESC, definisi AF ≥ 30 s);
  - Tan 2019 (Icentia11k).
- **Catatan:** temuan ECGFounder dan aturan 30 s kini "terpakai" di paper 2. Paper lanjutan tentang D-1/S1 harus mensitasi paper ini
  dan menonjolkan hasil v16.2–v16.7 (data yang tidak dipakai di sini).

## Pemeriksaan ulang (14 November 2026, sore)

- **Koreksi angka 08378 di bagian mitigasi.** Baris Tabel II "08378 (2:1 flutter): windows alarmed" (P2 0,93, gerbang 0,66) dan
  kalimat "missed 34% of 2:1 flutter windows" memakai `per_pasien[...]["08378"]["se"]` v16.1, yang dihitung atas **semua**
  window AF + AFL rekaman 08378 (1.532 AF + 306 AFL), bukan flutter 2:1 saja. Pada 306 window AFL 08378, gerbang D-0 mengalarmkan
  **0/306** (P2: 1,00); pada seluruh 1.152 window AFL AFDB, gerbang 15% vs P2 85%. `angka.py` kini menghitungnya per kelas dari
  `cache/dataset_v2_detector.npz` + keputusan D-0/P2 v16.5, dengan assert paritas terhadap angka AF + AFL v16.1. Abstrak, hasil
  III-E, diskusi, dan kesimpulan disesuaikan (temuan ini sejalan dengan v16: ECGFounder 50 Hz menyebut 85% window AFL sinus).
- Sitasi dicek ulang: 29 entri yang dikutip (tanpa `anon_paper1`) cocok dengan CrossRef/DataCite (judul, penulis pertama, tahun,
  volume, halaman) atau API arXiv; dokumen FDA/IFU sudah dicek sebelumnya. Rujukan Abbasi 2026 kini ditulis sesuai isinya
  (deteksi AF AI-ECG di bawah pergeseran antar-negara), bukan "ECG rhythm classifiers" umum.
- Gaya bahasa dirapikan (abstrak berakhir dengan rekomendasi konkret, kalimat "Its cost was sensitivity." dan "point to where the
  missing information lies" diganti). 99.000 window Normal AFDB memang tepat 99.000 (89.566 + 8.766 + 568 + 100).
- Kompilasi: 5 halaman A4, tanpa warning; halaman 1 dan 4 dirender dan dilihat.

## Companion study (16 November 2026)

Kedua naskah kini menyebut paper lainnya sebagai *companion study* (Pendahuluan, dan Batasan di paper 1); entri anonim di `refs.bib`
menjadi "Companion submission, under review". Teks deklarasi untuk EDAS ada di [../submisi_edas.md](../submisi_edas.md). Masih 5 halaman, tanpa warning.

## Keterbacaan untuk reviewer umum (16 November 2026)

Istilah internal dijelaskan di tempat pertama dipakai: bias keputusan dan cross-fit, out-of-fold, *package* (satu model dilatih di semua
rekaman AFDB), P (fraksi resample dengan selisih positif), CV, conformal prediction, macro-F1, ST (di keterangan Tabel I), alasan 08378
(flutter cepat dan teratur 2:1). Abstrak tidak lagi diawali "the reference". Sitasi model ditambahkan (TCN, InceptionTime, MiniRocket,
XGBoost; DOI/arXiv dicek): kini 34 referensi. Tetap 5 halaman tanpa warning.
- Ditambahkan juga: BiGRU (Schuster & Paliwal 1997; Cho et al. 2014) dan SVM (Cortes & Vapnik 1995), DOI dicek di CrossRef. Kini 37
  referensi, tetap 5 halaman tanpa warning.

## Review ulang menyeluruh (16 November 2026)

`angka.py` dijalankan ulang (identik, lalu baris AFL Tabel II diubah ke persen). Dua reviewer independen membaca dari awal. Perbaikan:
abstrak tidak lagi "cannot reveal" (metrik agregat menyembunyikan); data latihan disebut "presumed sinus tachycardia" (status sehat hanya
terverifikasi untuk EPHNOGRAM, lihat catatan_literatur §10); aturan durasi "mengurangi tetapi tidak menghilangkan"; klaim bentuk gelombang
dilunakkan (perbandingan tidak terkontrol); varian RR 0,00–0,71 vs gerbang 0/306; PTB-XL tanpa batas 120 bpm (P2: 6% di 100–110, 55% di
110–120 bpm Chapman); gerbang kualitas mode referensi dan definisi episode/himpunan kosong conformal; P(Δ>0) dibedakan dari P0–P2; keterangan
Gambar 1–2 dan Tabel II. Tanggal PDF dihapus. Kini **6 halaman** (batas 6).

## Versi jurnal: draf pertama dan review internal (29 November 2026)

Naskah `jurnal/main.tex` (23 halaman, abstrak 300 kata, sekitar 5.400 kata isi). Dikompilasi tanpa warning, dan setiap halaman
dirender lalu dilihat. Dua reviewer independen (subagent) membaca naskah. Satu menelusuri setiap makro sampai ke cache: semua angka
cocok, tetapi ada 6 masalah besar pada cara klaim ditulis. Satu lagi membaca sebagai reviewer PMEA, dengan vonis *major revision*.

**Sudah diperbaiki:**
- judul dan klaim dipersempit ke "AFDB-trained" dan ke P2 untuk hasil lintas data;
- rentang Holter D-1 untuk 9 database (0,3–44%), bukan hanya 4;
- penyebut alarm palsu disebut: per jam rekaman, termasuk waktu AF, ditambah rentang per jam non-AF;
- arah klaim flutter lambat dibetulkan (D-1 justru lebih sering alarm pada semua AFL);
- NSRDB (orang sehat) 22,3% disebut, jadi manfaat gerbang di Holter tidak diklaim;
- semua angka gerbang dilaporkan untuk D-1, dengan D-0 dalam kurung;
- target terkunci yang gagal disebut: NSRDB 1,23/jam, sensitivitas Georgia, derau;
- derau disebut sebagai kelemahan kedua sistem;
- CI eksak untuk sel 100%, P > 0,999, peran SHDB-AF/AFPDB/INCART sebagai analisis sekunder, SVDB deskriptif, NSTDB di Tabel 1;
- biaya komputasi gerbang (30,8 juta parameter, ±29 ms/window CPU), mitigasi batas detak disebut belum diuji, keterbatasan baru;
- penyimpangan rancangan A dicatat di `jurnal/RANCANGAN.md` §6 (hash amandemen di log).

**Belum dikerjakan (perlu keputusan pemilik repo):**
- analisis tambahan dari reviewer: (1) mitigasi batas detak (dari cache); (2) uji keterpisahan langsung fitur RR antara flutter
  cepat-teratur dan sinus takikardia sepadan detak; (3) detektor RR independen yang sudah terbit (mis. COSEn) lewat uji stres;
  (4) pemecahan window cepat non-AF Holter per ritme anotasi;
- CI bootstrap untuk Tabel 4 (episode);
- label Gambar 4 yang bertumpuk (gambar versi konferensi);
- conformal: varian per kelas, atau dipindah ke lampiran;
- deposit rancangan dengan cap waktu publik (OSF/Zenodo);
- lampirkan paper 1 anonim sebagai materi pendukung;
- pernyataan AI, etik, penulis, rilis kode (`jurnal/pernyataan_submisi.md`).

**Review GPT atas PDF sebelum revisi (29 November 2026, ditempel pemilik repo).** Dua temuannya dicek ke data dan dikerjakan:
- **Icentia11k tidak sepenuhnya independen.** Ke-300 pasien AF di konfirmasi v16.7 juga ada di subset 2.420 pasien kurva pemilihan
  ambang D-1 (segmen berbeda, 0 segmen sama); 300 pasien non-AF tidak ada di subset itu. Naskah kini menulis: estimasi alarm palsu
  independen, sensitivitas hanya independen di tingkat segmen (Metode, Tabel 1 catatan d, Gambar 3, Tabel 4, Batasan).
- **Independensi dari pralatih.** Georgia berasal dari Emory University Hospital, yang juga menyumbang sebagian HEEDB (data pralatih
  ECGFounder). Apakah EKG Georgia ikut dipralatih tidak bisa diverifikasi; ini disebut di Batasan.

## Versi HISS (29 November 2026)

Pemilik repo memilih koleksi *Toward Trustworthy and Generalizable AI in Healthcare* di Health Information Science and Systems
(Springer, hybrid; tenggat 29 Nov 2026). Naskah, pengemas, cover letter, dan langkah submit ada di [hiss/README.md](hiss/README.md).
Isi ilmiahnya sama dengan versi PMEA; formatnya mengikuti aturan HISS. Versi PMEA (`jurnal/`) disimpan sebagai cadangan; keduanya
tidak boleh dikirim bersamaan.

## Versi BSPC (10 Desember 2026)

HISS menolak naskah tanpa review (desk reject, 10 Des 2026). Naskah dialihkan ke *Biomedical Signal Processing and Control*
(Elsevier, jalur langganan tanpa biaya). Versi ini memasukkan analisis revisi R1–R5 dan memperlunak klaim episode S1 ≥ R. Naskah,
pembuat angka revisi, pengemas, highlights, cover letter, dan langkah submit ada di [bspc/README.md](bspc/README.md).
