# Paper 2 untuk Biomedical Signal Processing and Control (BSPC, Elsevier)

Disiapkan 10 Desember 2026 setelah naskah ditolak *Health Information Science and Systems* tanpa review (desk reject, 10 Des 2026;
alasan editor: data AF PhysioNet dianggap tidak cukup, kurang bukti klinis). BSPC adalah cadangan yang sudah disepakati (paper 1 →
Physiological Measurement). Jalur **langganan** (subscription) tanpa biaya publikasi; jangan pilih open access (ber-APC).

Naskah ini turunan dari versi HISS (`../hiss/main.tex`). Yang berubah:

| | HISS | BSPC |
|---|---|---|
| Abstrak | terstruktur, ±241 kata | tidak terstruktur, 240 kata (batas < 250) |
| Kata kunci | 6, dipisah `·` | 7, dipisah `;` (batas 1–7) |
| Highlights | – | wajib, berkas terpisah: 5 butir ≤ 85 karakter (`kirim/Highlights.docx`, angka dari makro) |
| Isi baru | – | analisis revisi R1–R4 (rancangan dikunci, `../revisi/`) dan R5 (bias nested, `v18_bias_nested/`): §2.6, §3.1, §3.7, §3.8, Tabel 4 (COSEn), Tabel 6 (episode anotasi), Tabel A.2 (batas detak) |
| Klaim yang diperlunak | "S1 ≥ R di semua data terkunci" | hanya terhadap episode yang lolos cek kualitas; terhadap episode anotasi S1 sedikit di bawah R di AFDB dan SHDB-AF |
| Batasan yang dihapus karena sudah dijawab | detektor independen, batas detak, keterpisahan RR, bias tidak nested, episode yang hilang karena cek kualitas | – |
| Pembingkaian | – | Pendahuluan dan Diskusi menegaskan: data publik bukan pengganti validasi klinis; tujuannya uji yang wajib dilakukan sebelum validasi itu (menjawab kritik editor HISS) |
| Deklarasi | "Statements and Declarations" | CRediT, Declaration of competing interest, Funding (kalimat baku Elsevier), Ethics, Data availability, **Declaration of generative AI and AI-assisted technologies in the manuscript preparation process** (judul wajib Elsevier, sebelum daftar pustaka), Acknowledgements tepat sebelum daftar pustaka |
| Lain-lain | Online Resource 1 | Supplementary Table S1 (PDF + CSV); nomor baris untuk reviewer; gambar sebagai berkas terpisah `Figure_1–4.pdf`; alamat pos lengkap afiliasi |

Panduan penulis BSPC dibaca 10 Des 2026: full paper "normally about 5,000 words", review *single anonymized*, referensi bebas gaya
asal konsisten (angka dalam kurung siku), data riset Option C (simpan di repositori atau beri alasan), pernyataan AI wajib.

## Berkas

| Berkas | Isi |
|---|---|
| `main.tex` | Naskah BSPC. Angka dari `../angka.tex`, `../jurnal/angka_jurnal.tex`, `angka_revisi.tex` |
| `angka_revisi.py` | Makro `\Rv…`, `\Ra…`, `\Rb…`, `\Rc…`, `\Rd…` dan tiga tabel dari `cache/publikasi/paper2/revisi/r1–r4.json`, `r4_rincian.json`, `cache/v18/ringkasan.json`, `cache/v16.5/ringkasan.json`. Assert: hash rancangan revisi = log praregistrasi, tafsir R2, versi "lama" v18 = angka naskah, ambang sintetis P2, angka NSRDB = tabel episode |
| `kemas.py` | Folder datar `kirim/` (makro disatukan ke `main.tex`, tanpa komentar internal), kompilasi ulang di folder itu, Highlights, Supplementary Table S1, `submisi_bspc.zip` |
| `gambar.py` | Enam gambar baru di `gambar/` dari cache (venv proyek): sebaran detak dan CV RR (AFDB vs sinus takikardia berlabel), contoh EKG PTB-XL (dipilih dengan aturan: flutter cepat-teratur dengan detak median, lalu STACH ±3 bpm dengan CV RR terdekat; `contoh_ekg.json`), tiga detektor (COSEn/P2/D-1), keterpisahan RR, batas detak, episode anotasi |
| `cover_letter.md` | Draf cover letter (bahasa Inggris) |
| `latexmkrc` | BIBINPUTS ke `..` dan `../jurnal` |

## Cara membuat ulang (dari root repo)

```bash
~/.venvs/sihedaf-v11/bin/python publikasi/paper2/bspc/angka_revisi.py
~/.venvs/sihedaf-v11/bin/python publikasi/paper2/bspc/gambar.py
cd publikasi/paper2/bspc && latexmk -pdf -outdir=_build main.tex && cd -
python publikasi/paper2/bspc/kemas.py
```

Hasil 10 Des 2026: 27 halaman (12 pt, spasi 1,5, bernomor baris), tanpa peringatan LaTeX, teks PDF paket identik dengan PDF kerja.
Setiap halaman dirender ke PNG dan diperiksa. Panjang setelah dipangkas atas permintaan pemilik repo: isi utama (Pendahuluan s.d.
Kesimpulan) ±5.000 kata, total dengan abstrak dan deklarasi ±5.600 (texcount; versi pertama ±7.000). Yang dipangkas hanya
pengulangan dan rincian; semua angka, rujukan, dan batasan inti tetap ada (Metode pembanding nested, catatan independensi D-1,
peringatan "tidak semua klasifikator RR pasti gagal"). Konformal, detail per mode latihan, dan alasan aturan episode diringkas.

## Langkah sebelum klik "Submit" (dilakukan pemilik repo)

1. Baca naskah, terutama bagian baru (§2.6, §3.1 kalimat nested, §3.7, §3.8, paragraf episode anotasi di §3.9, Diskusi, Batasan).
2. Status paper 1: kalau sudah dikirim ke Physiological Measurement, ganti "separate manuscript in preparation" di Pendahuluan dan
   cover letter menjadi "under review".
3. Di Editorial Manager BSPC: article type *Full Length Article* (Research Paper); unggah `main.tex` + `main.bbl` + `refs*.bib`
   (LaTeX source), `Figure_1–4.pdf`, `Highlights.docx`, `Supplementary_Table_S1.pdf` (+ `.csv` bila diterima), cover letter.
   `main.pdf` hanya untuk dicek.
4. Isi **declarations tool** Elsevier (competing interests: "I have nothing to declare") dan unggah dokumen Word yang dihasilkannya.
5. Research data (Option C): sistem meminta tautan repositori atau alasan. Data semuanya publik (tautan di Tabel 1); kode "available
   on request" sesuai naskah. Kalau ingin, kode bisa dideposit dulu (mis. Zenodo) lalu tautannya ditulis di Data availability.
6. Pilih **tidak** memasang preprint SSRN bila tidak ingin publik sebelum review (opsional, tidak memengaruhi keputusan).
7. Setelah diterima: pilih **subscription** (bukan open access).

## Status

- 10 Desember 2026: paket siap, **belum dikirim** (dikemas ulang setelah revisi alur dan batasan).

## Revisi gaya (10 Desember 2026, permintaan pemilik repo)

- Lebih banyak gambar: 10 gambar (sebelumnya 4). Baru: Gbr. 1 contoh EKG sinus takikardia vs flutter dengan RR hampir sama, Gbr. 2
  sebaran detak dan CV RR (menggantikan diagram desain studi yang terlihat generik), Gbr. 6 tiga detektor, Gbr. 7 keterpisahan RR, Gbr. 9 batas detak, Gbr. 10 episode anotasi. Tabel COSEn, episode
  anotasi, dan batas detak pindah ke Lampiran (A.2–A.4) sebagai nilai di balik gambar.
- Teks ditulis ulang sebagai research paper: Materials and methods (desain studi, data, klasifikator, uji stres, mitigasi,
  keterpisahan, evaluasi) dan Results per pertanyaan (AFDB tidak bisa menunjukkan; klasifikator AFDB menganggap ritme cepat-teratur
  aritmia; deteksi flutter vs sinus takikardia bertentangan; mitigasi RR menggeser titik kerja; gerbang bentuk gelombang). Istilah
  audit ("analysis i–v", "locked", "deviation") dikumpulkan di satu paragraf Evaluation and statistics; kolom Tabel 1 kini
  Training/Threshold/Held-out/Stress test.
- Hasil: 28 halaman, abstrak 246 kata, isi utama ±4.100 kata + caption gambar, tanpa peringatan LaTeX; daftar sitasi sama dengan
  versi sebelumnya; semua angka tetap makro dari cache. Rincian yang dilepas dari teks (tetap di tabel/gambar): definisi ketat
  flutter, hasil Ningbo, SVDB, P(Δ>0) flutter, detail paket per mode latihan.

## Sitasi tambahan (10 Desember 2026)

Atas pertanyaan pemilik repo, dua karya Satria Mandala (Telkom University) ditambahkan di `refs_bspc.bib`, hanya yang teks lengkapnya
bisa dibaca (akses terbuka MDPI):
- Husain et al., *Electronics* 10(2):105, 2021 (survei sensor EKG, termasuk perangkat wearable nirkabel): kalimat pertama Pendahuluan.
- Mandala et al., *Applied Sciences* 13(5):3036, 2023 (deteksi AF dari 23 rekaman AF AFDB + 18 rekaman NSRDB, SVM, 5-fold CV):
  Pendahuluan ¶2, sebagai contoh pengembangan detektor AF di AFDB.

- Chieng et al., *Biomedical Signal Processing and Control* 110:108173, 2025 (PDF dari pemilik repo, dibaca penuh): dari 30 fitur HRV
  ultra-short-term (window 2 menit, VFDB vs NSRDB), hanya 9 yang lolos uji validitas dan reliabilitas terhadap fitur 5 menit.
  Dipakai di Batasan: fitur HRV dari window 10 s jauh lebih pendek dari standar 5 menit.

Tidak ditambahkan karena hanya abstrak yang terbaca: Wirananta et al. (ICoDSA 2023, PPG smartphone), Lestari et al. (ICoDSA 2024,
fitur gelombang f).

## Revisi alur dan batasan (10 Desember 2026, setelah telaah ulang)

Atas telaah ulang (kesan audit, alur, batasan), tanpa angka baru:
- **Batasan** ditulis ulang menjadi empat paragraf per jenis ancaman (data perangkat dan data uji stres, cakupan detektor,
  independensi gerbang, ukuran AFDB/episode pendek), masing-masing dengan arah dampaknya. Kutipan Chieng 2025 dipertahankan.
- **Jumlah mitigasi diseragamkan menjadi lima** (contoh sinus takikardia saat latih, aturan detak-keteraturan, abstain konformal, batas
  detak, gerbang bentuk gelombang + aturan episode). COSEn kini subbab sendiri (§2.5 Independent RR detector) sebagai pembanding
  independen, bukan mitigasi. Abstrak: "Every mitigation traded one for the other" → "Avoiding these alarms cost flutter detection"
  (abstrak tetap ±246 kata). Cover letter disesuaikan.
- **Sisa istilah audit:** kolom Role Tabel 4 (episode) kini training/threshold/held-out seperti Tabel 1, lewat makro baru
  `\tabelEpisodeBspc` di `angka_revisi.py` (tabel jurnal yang sama, hanya label peran diganti; dicek 11 baris). Catatan kaki aturan
  45 s kini menjelaskan bahwa analisis primer 45 s meleset dari target sensitivitas dan 30 s adalah pembanding sekunder yang ditetapkan
  sebelumnya. "Pre-specified targets for S1" → "practical reference values".
- **Bias nested** dipindah dari paragraf satu kalimat di §3.1 dan akhir Metode ke §2.3 (satu kalimat) dan akhir paragraf pertama §3.1.
- Satu kalimat alasan pemilihan keluarga model (§2.3); rujukan silang D-1 di §3.3 ke §2.6/§3.5; kalimat pembuka §3.5 yang menjelaskan
  kenapa performa AF umum dan alarm pada ritme lain adalah biaya gerbang.
- Hasil: 29 halaman, tanpa peringatan LaTeX; halaman yang berubah dirender dan dilihat.

Belum dikerjakan (keputusan/aksi pemilik repo): deposit kode + rencana analisis ber-hash ke Zenodo/OSF (akan menghapus batasan
"hashed in our own logs" dan "available on request").

## Bukti praktik "hanya AFDB" di Pendahuluan (10 Desember 2026)

Satu kalimat di akhir paragraf AFDB (Pendahuluan ¶2) dengan tiga rujukan baru di `refs_bspc.bib`. Teks lengkap ketiganya (akses terbuka)
dibaca, dan seluruh teks dicari kata tachycardia/exercise/activity/flutter/bpm/heart rate:
- Patel et al., *Sensors* 23(7):3700, 2023: hanya AFDB, leave-one-person-out, AFL digabung ke non-AF, motivasi wearable (Apple Watch);
  tidak ada uji sinus takikardia, latihan fisik, atau hasil per detak.
- Cinotti et al., *Sensors* 25(23):7244, 2025: CNN 1D di mikrokontroler, hanya AFDB (5-fold per subjek), hanya ritme sinus dan AF yang
  dipertahankan; tidak ada uji sinus takikardia, latihan, flutter, atau hasil per detak.
- Duan et al., *PLOS ONE* 17(8):e0271596, 2022: SVM densitas RR, latih AFDB (AF) + NSRDB, uji LTAFDB; motivasi wearable; tidak ada uji
  sinus takikardia atau hasil per detak.

Tidak dipakai: Lei et al. (LSTM di MCU, AFDB + LTAFDB) karena PDF repositori diblokir proteksi bot sehingga tidak terbaca; Kraft & Rumm
(*Sensors* 2025) karena berbasis bentuk gelombang, bukan RR; pracetak arXiv (Smith & Wang 2023, Markov 2023).

## Jawaban "sudah diketahui" dan pengurangan akronim (10 Desember 2026)

- Pendahuluan ¶3: kalimat penutup kini mengakui bahwa fisiologi sudah memprediksi RR saja tidak bisa memisahkan sinus takikardia dari
  flutter berkonduksi tetap (Littmann 2023), lalu menyebut yang belum diukur (besar kegagalan, apakah evaluasi AFDB bisa menunjukkannya,
  biaya tiap mitigasi), dan akibatnya: detektor baru masih dilaporkan dengan metrik agregat di database AF saja (rujukan ¶2).
- S1 dan R diganti nama deskriptif di seluruh teks, tabel, dan Gbr. 10: **waveform system** (D-1 + aturan 30 s) dan **RR system**
  (P2 + aturan 30 s). Legenda Gbr. 10 dipindah ke atas panel (`gambar.py`; lima gambar lain identik bit demi bit setelah dijalankan
  ulang). Nama makro internal (`\JexFaSone` dsb.) tidak diubah.
- D-0 tidak lagi disebut di Metode; didefinisikan hanya di caption Tabel 3 (flutter eksternal, satu-satunya tempat kolomnya muncul).
- P0 dan P1 tetap: keduanya dipakai di Tabel 2 dan Gbr. 8, yang dibuat oleh `../angka.py` dan dipakai bersama naskah HISS/jurnal.
- Hasil: 30 halaman (referensi terakhir pindah ke halaman sendiri sebelum lampiran), tanpa peringatan LaTeX; halaman yang berubah
  dirender dan dilihat.

## Sitasi jaringan dikurangi (10 Desember 2026, permintaan pemilik repo)

Untuk menghindari kesan *citation padding* di naskah penulis tunggal, dari tiga karya terkait Satria Mandala hanya satu yang
dipertahankan:
- **Husain 2021 dihapus.** Kalimat pertama Pendahuluan kini langsung: "Single-lead wearable electrocardiography (ECG) makes it possible
  to screen for AF and AFL during daily life." Sitasinya sebelumnya hanya dekoratif (survei sensor EKG).
- **Chieng 2025 dihapus.** Kalimat Batasan tentang window HRV kini tanpa rujukan: window 10 s jauh lebih pendek dari rekaman 5 menit yang
  lazim untuk analisis HRV, jadi fiturnya tidak harus berperilaku seperti versi standarnya.
- **Mandala 2023 tetap** (Pendahuluan ¶2): contoh nyata pengembangan detektor AF di AFDB + NSRDB, sejalan dengan argumen paper.

Entri husain2021 dan chieng2025 dihapus dari `refs_bspc.bib`. Hasil: 29 halaman, tanpa peringatan LaTeX, 57 rujukan.
