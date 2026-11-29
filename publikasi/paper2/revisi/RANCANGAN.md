# Rancangan analisis revisi paper 2 (HISS), dikunci 29 November 2026

Disiapkan setelah naskah dikirim ke HISS (29 Nov 2026), untuk menjawab keberatan yang sudah diantisipasi oleh review internal dan
review GPT: (R1) mitigasi batas detak, (R2) apakah RR memang tidak bisa membedakan flutter cepat-teratur dari sinus takikardia,
(R3) detektor RR independen yang sudah terbit, (R4) sensitivitas episode terhadap episode anotasi sebelum cek kualitas. (R5) bias
nested butuh training baru dan ada di folder `v18_bias_nested/` dengan rancangannya sendiri.

Dikunci **sebelum** keluaran apa pun dari R1–R4 dihitung. SHA-256 di `logs/paper2_revisi_praregistrasi.log`. Perubahan setelah kunci
ditulis di bagian 6. Semua evaluasi saja (tanpa training), dari cache atau sinyal lokal. Sistem: P2 (paket v3.1, bias paket), D-1
(ECGFounder, d1 > −1), dan untuk R3 COSEn.

## R1. Mitigasi batas detak (tanpa keputusan ritme di atas X bpm)

Aturan seperti produk komersial: window dengan detak ≥ X bpm tidak diberi keputusan ritme (bukan alarm, bukan Normal).
X ditetapkan sekarang: **100, 120, 140, 150 bpm** (100: hasil "high heart rate" produk; 120: ambang uji stres naskah; 140/150: batas
klasifikasi produk komersial).

Data: 13 data berlabel analisis B (tanpa SVDB), AFDB (OOF P2, deskriptif), dan EKG flutter cepat-teratur analisis A (primer).
Per data dan X, untuk P2:
- **manfaat:** fraksi alarm P2 pada window non-AF yang hilang (alarm non-AF dengan detak ≥ X / semua alarm non-AF);
- **biaya:** fraksi window berlabel AF/AFL yang tidak lagi diberi keputusan (detak ≥ X), dan fraksi window AF/AFL yang terdeteksi P2
  yang hilang;
- **flutter:** fraksi EKG flutter cepat-teratur (analisis A) dan window flutter 08378 dengan detak ≥ X.
CI 95% bootstrap unit (subjek/rekaman), 2.000×, seed 2026. Deskriptif, tanpa hipotesis.

## R2. Keterpisahan RR langsung: flutter cepat vs sinus takikardia

Pertanyaan: apakah fitur RR dari window 10 s bisa memisahkan AFL dari sinus takikardia pada detak yang sama? Jawaban ini membedakan
"masalahnya komposisi AFDB" dari "informasinya memang tidak ada di RR".

Data (satu window per EKG, detak ≥ 120 bpm): AFL berlabel vs sinus takikardia berlabel di Chapman–Shaoxing (AFL Ningbo dikeluarkan:
label tidak andal; ST Shaoxing dan Ningbo), Georgia, PTB-XL. Tanpa filter CV (supaya keteraturan tidak dipilih di satu kelas saja).
RR dari detektor 50 Hz pada window yang sama dengan analisis sebelumnya (Chapman: X tersimpan; Georgia, PTB-XL: dihitung ulang dengan
`hrv_core.signal_to_windows`, dengan paritas detak/CV terhadap cache).

Fitur: 16 fitur HRV `hrv_core.hrv_features` (sama dengan model XGBoost/SVM naskah).

Metrik:
- AUROC tiap fitur (AFL vs ST), per data dan gabungan;
- AUROC regresi logistik L2 (C = 1, fitur distandardisasi) dengan CV 5-fold berkelompok per pasien, (a) semua fitur, (b) detak saja,
  per data dan **lintas data** (latih dua data, uji data ketiga);
- versi detak sepadan: hanya pita 130–160 bpm.
CI 95% bootstrap pasien 2.000×.

Tafsir yang ditetapkan sekarang (model semua fitur, lintas data, pita 130–160 bpm):
- AUROC ≥ 0,90 → RR 10 s **memuat** informasi pemisah; kegagalan P2 terutama karena komposisi data latih.
- AUROC ≤ 0,70 → RR 10 s praktis **tidak** memisahkan keduanya.
- Di antaranya → informasi parsial.

## R3. Detektor RR independen yang sudah terbit: COSEn

COSEn (Lake & Moorman 2011, AJP Heart 300:H319): m = 1, toleransi r mulai 30 ms dan dinaikkan 1 ms sampai jumlah kecocokan panjang
m + 1 ≥ 5 (batas atas r = 1 s), COSEn = SampEn + ln(2r) − ln(rerata RR), RR dan r dalam detik; **AF bila COSEn > −1,4** (ambang dari
makalah). Dihitung atas semua interval RR window 10 s perangkat (window yang sama dengan P2). Detektor 2 kelas (AF/AFL vs lainnya).
Dikembangkan oleh penulisnya di AFDB, tetapi tidak oleh kami: tidak ada parameter yang kami setel.

Data yang RR-nya tersedia atau murah dihitung ulang: sapuan sintetis (4 jenis variasi, 60–170 bpm), AFDB (semua window detektor),
sinus takikardia klinis (Chapman ≥ 120 bpm, Georgia, PTB-XL STACH), EKG latihan mode perangkat (v3.3), flutter cepat-teratur analisis
A, dan AF/AFL berlabel di Georgia dan PTB-XL (sensitivitas).

Metrik: ambang sintetis (detak pertama dengan < 50% window "bukan AF"), alarm pada ST klinis ≥ 120 bpm dan latihan ≥ 120 bpm, alarm
pada flutter cepat-teratur, sensitivitas AF dan AFL, CI 95% bootstrap unit. Pembanding P2 dan D-1 pada window yang sama.

Pertanyaan (tanpa hipotesis arah): apakah detektor irregularitas yang tidak dilatih kami (a) juga mengalarmkan sinus takikardia, dan
(b) mendeteksi flutter cepat-teratur?

## R4. Sensitivitas episode terhadap episode anotasi (sebelum cek kualitas)

Data dengan anotasi ritme dan analisis episode: AFDB, LTAFDB, MIT-BIH, CPSC 2021, SHDB-AF, INCART, Icentia11k (kelompok AF v16.7).

Referensi baru: episode AF/AFL dari anotasi ritme asli (interval dari label ke label berikutnya; CPSC 2021 memakai interval resmi),
durasi ≥ 30 s, **tanpa** memandang cek kualitas.

Metrik per data:
- fraksi waktu AF anotasi yang tertutup window lolos cek kualitas;
- jumlah episode anotasi ≥ 30 s vs jumlah episode referensi setelah cek kualitas (definisi naskah);
- Se S1 dan R terhadap episode anotasi ≥ 30 s (episode terdeteksi bila tumpang tindih dengan satu episode alarm), CI bootstrap unit;
- durasi total alarm palsu per jam non-AF.
Deskriptif. Selisih Se (definisi naskah − anotasi) dilaporkan sebagai kehilangan akibat cek kualitas.

## 5. Keluaran

`publikasi/paper2/revisi/analisis_revisi.py` (R1–R4, hanya membaca cache dan sinyal lokal); hasil `cache/publikasi/paper2/revisi/`;
log `logs/paper2_revisi_*.log`.

## 6. Perubahan setelah penguncian

### A. Rincian implementasi (29 November 2026, ditulis saat implementasi, sebelum keluaran R1–R4 dilihat)

1. **R1.** AFDB: P2 = OOF MicroTransformer + bias cross-fit lima ulangan (cache v3.2 `prediksi.npz`, sama dengan naskah), alarm
   dirata-rata antar ulangan, unit = rekaman. Ditambah satu metrik deskriptif: fraksi window non-AF yang tidak diberi keputusan
   (detak ≥ X). Fraksi flutter dihitung juga untuk semua EKG AFL berlabel, karena definisi primer analisis A (≥ 120 bpm) membuat
   X = 100 dan 120 bernilai 100% secara definisi.
2. **R2.** Unit bootstrap dan fold: rekaman (Chapman dan Georgia, tanpa ID pasien) atau pasien (PTB-XL). Fold CV: unit diacak di dalam
   kelasnya (seed 2026) lalu dibagi bergiliran. Fitur dihitung dari interval RR masukan model (maksimal 30 detak). Tafsir dinilai
   per data uji lintas data (tiga uji), karena rancangan tidak menetapkan cara menggabungkannya. Data dengan < 5 EKG AFL tidak dinilai.
3. **R3.** COSEn dihitung dari interval RR masukan model (maksimal 30 detak). Window dengan COSEn tak terdefinisi (< 4 RR atau r > 1 s)
   dihitung "bukan AF", dan jumlahnya dilaporkan. Batas ≥ 120 bpm untuk ST klinis memakai detak window (cache) di ketiga data.
4. **R4.** Window = window analisis naskah (pemuat v16.5–v16.7: lolos cek kualitas dan seluruhnya di dalam satu interval ritme).
   Semua rekaman data dihitung, termasuk rekaman tanpa window yang lolos (episodenya otomatis terlewat). AFDB 00735 dan 03665 tidak
   punya sinyal, jadi tidak dihitung. Alarm palsu = menit alarm di luar AF anotasi per jam non-AF (durasi rekaman − durasi AF
   anotasi). Icentia11k: kelompok AF v16.7 (300 pasien).

### B. Tambahan post-hoc (29 November 2026, setelah hasil R4 dilihat)

Rincian deskriptif episode anotasi ≥ 30 s per pita durasi (30–60, 60–120, ≥ 120 s) dan penyebab episode terlewat (tidak ada window
analisis di dalam episode; rentang run window di dalam episode < 30 s sehingga aturan 30 s tidak bisa terpicu dari window di dalamnya;
dapat dinilai). Alasannya: Se terhadap episode anotasi turun terutama di LTAFDB, MIT-BIH dan Icentia11k, dan window yang melintasi batas
label dibuang dari analisis naskah. Fungsi `r4_rincian`, keluaran `r4_rincian.json`. Tidak dipakai untuk vonis apa pun.
