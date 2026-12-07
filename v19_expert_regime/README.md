# v19 — expert per regime ritme (sinus takikardia vs flutter cepat-teratur)

**Status (7 Desember 2026): tahap G lolos; tahap B tidak lolos (H-B1) → berhenti sesuai aturan yang dikunci. S1 (D-1 + 30 s) tetap
sistem terbaik.** Notebook `v19.ipynb` dijalankan penuh (7 Desember 2026, Linux lokal, RTX 5060, ±23 menit) dan laporan PDF ada di
[`laporan/laporan_v19_expert_regime.pdf`](laporan/laporan_v19_expert_regime.pdf).

## Tujuan

Paper 2 menemukan trade-off: P2 (paket v3.1, RR) menangkap flutter cepat-teratur (77%) tetapi juga mengalarmkan 81–100% non-AF
≥ 120 bpm; D-1 (ECGFounder zero-shot) hampir tidak mengalarmkan sinus takikardia (2%) tetapi hanya menangkap 38,6% flutter cepat-teratur.
v19 mengusulkan **mixture of experts dengan router aturan**: window cepat dan teratur (≥ 120 bpm, CV RR < 0,08) diputuskan oleh expert
khusus, window lain tetap D-1.

Tahap G menjawab satu pertanyaan sebelum membangun sistemnya: apakah embedding ECGFounder dari window EKG 50 Hz membedakan flutter dari
sinus takikardia di regime itu, **lintas dataset**? Rancangan dikunci sebelum embedding dihitung ([RANCANGAN.md](RANCANGAN.md), hash di
`logs/v19_praregistrasi.log`).

## File

| File | Isi |
|---|---|
| `RANCANGAN.md` | rancangan tahap G yang dikunci + penyimpangan (bagian 9) |
| `regime.py` | unduh subset Chapman, embedding Chapman/Georgia (dengan uji paritas), probe LODO, bootstrap, keputusan |
| `RANCANGAN_B.md` | rancangan tahap B yang dikunci + penyimpangan (bagian 9) |
| `tahap_b.py` | ambang τ dari data tahap G, `zs` window R di 7 Holter (paritas d1), evaluasi H-B1–H-B3, analisis pasca-hasil per pasien |
| `v19.ipynb` | menjalankan kedua tahap; sel Kesimpulan + assert |
| `laporan/build_report.py` | `--extract` (hitung ulang angka kunci dari cache + assert, grafik), lalu rakit PDF 8 halaman |
| `cache/v19/` | `chapman.npz`, `georgia.npz` (logit + fitur), `gerbang.json`, `gerbang_skor.npz`, `ambang.json`, `holter/<ds>.npz`, `tahap_b.json` |
| `data/chapman_v19/` | 2.012 rekaman Chapman–Shaoxing ST/AFL (0,24 GB, SHA256 dari mirror S3, CC BY 4.0) |

## Cara menjalankan

Dari folder ini, dengan venv proyek (±10 menit total di RTX 5060; gerbang ±6 menit CPU):

```
python regime.py unduh     # 1,4 menit
python regime.py embed     # ±1 menit GPU; paritas Chapman vs v8 dan Georgia vs v16.4 di-assert
python regime.py gerbang
python tahap_b.py ambang   # detik
python tahap_b.py holter   # ±2 menit GPU; paritas d1 vs cache v16.4–v16.7 di-assert
python tahap_b.py evaluasi # ±5 menit CPU
```

## Uji paritas

- Pembaca Chapman: detak lead II yang dihitung ulang vs `cache/v8/chapman_windows.npz` → 1.950 rekaman, selisih maksimum 4·10⁻⁵ bpm.
- Georgia: d1 dari logit yang dihitung ulang vs cache v16.4 → 1.187 window, selisih maksimum 0,0000 (setelah inferensi per rekaman,
  lihat penyimpangan 1).

## Hasil tahap G (primer: ≥ 120 bpm, CV < 0,08, AFL vs sinus takikardia, LODO)

AUROC dataset yang ditahan, CI 95% bootstrap unit 2.000×:

| Dataset ditahan | AFL / ST | Probe G (embedding) | B-ZS (zero-shot, tanpa training) | B-RR (detak + CV) |
|---|---|---|---|---|
| Chapman–Shaoxing | 91 / 270 | 0,972 [0,96; 0,99] | 0,947 [0,92; 0,97] | 0,758 [0,70; 0,81] |
| Georgia | 26 / 314 | 0,938 [0,89; 0,97] | 0,912 [0,85; 0,96] | 0,732 [0,62; 0,83] |
| PTB-XL | 31 / 70 | 0,998 [0,99; 1,00] | 0,991 [0,97; 1,00] | 0,882 [0,81; 0,95] |
| Gabungan (pooled LODO) | 148 / 654 | 0,951 [0,93; 0,97] | 0,946 [0,93; 0,96] | 0,752 [0,71; 0,79] |

- **H-G1 lolos**: probe G ≥ 0,85 di ketiga dataset yang ditahan.
- **H-G2 tidak lolos**: probe G tidak lebih baik dari B-ZS (Δ pooled +0,005, P(Δ > 0) = 0,80).
- B-ZS juga ≥ 0,85 di ketiga dataset → menurut aturan yang dikunci, **expert tahap B = skor zero-shot B-ZS dengan ambang**, tanpa
  expert terlatih. B-ZS = `logit[AFL] − max(logit[NSR], logit[SR], logit[ST])` dari head 150 label ECGFounder.
- Menambah [detak, CV] ke embedding tidak menambah apa pun (G+RR = G).

Sensitivitas (semua mendukung kesimpulan yang sama):

| Analisis | Probe G per dataset | B-ZS per dataset | B-ZS pooled |
|---|---|---|---|
| Ketat (120–170 bpm, CV < 0,05) | 0,967 / 0,934 / 0,998 | 0,946 / 0,886 / 0,991 | 0,942 |
| Longgar (≥ 100 bpm) | 0,986 / 0,964 / 0,999 | 0,980 / 0,943 / 0,996 | 0,975 |
| Negatif = semua non-AF cepat-teratur | 0,969 / 0,889 / 0,980 | 0,947 / 0,856 / 0,976 | 0,913 |
| Tanpa Georgia (LODO Chapman ↔ PTB-XL) | 0,959 / – / 0,984 | 0,947 / – / 0,991 | 0,959 |

Urutan dataset: Chapman / Georgia / PTB-XL.

## Tafsir

1. **Informasinya ada, dan sudah ada di ECGFounder tanpa dilatih ulang.** Masalah D-1 pada flutter cepat-teratur bukan kurangnya
   informasi, tetapi **skor dan ambangnya**. D-1 memakai `log((pAF + pAFL) / pN) > −1` untuk semua window. Di regime cepat-teratur,
   skor khusus AFL vs sinus memisahkan dengan AUROC 0,91–0,99 di tiga dataset.
2. **RR saja memang tidak cukup** (AUROC 0,73–0,88). Ini mendukung alasan router + expert bentuk gelombang.
3. **Skor zero-shot berskala sama antar dataset** (AUROC pooled 0,946 ≈ rata-rata per dataset). Itu pertanda baik bahwa satu ambang
   bisa berpindah antar dataset, tetapi belum dibuktikan: itu pertanyaan tahap B.

## Yang tidak bisa disimpulkan

- AUROC hanya mengukur peringkat. Berapa flutter yang tertangkap dan berapa sinus takikardia yang dialarmkan pada satu ambang tetap
  belum diketahui (tahap B, ambang dipilih di data tahap G lalu diuji di data yang belum disentuh).
- Data flutter kecil (148 window; Georgia 26, PTB-XL 31) dan semuanya EKG klinis 10 s. AFL di sini juga sudah dilihat di analisis A
  paper 2 (alarm sistem, bukan embedding).
- Georgia mungkin tumpang tindih dengan data pralatih ECGFounder (HEEDB, Emory); kesimpulan tetap sama tanpa Georgia.
- PTB-XL hampir sempurna (0,99) dengan n kecil; jangan diangkat sebagai angka utama.
- AFDB (08378, 04936), EKG latihan fisik asli, dan Holter belum disentuh: disimpan untuk tahap B.

## Hasil tahap B ([RANCANGAN_B.md](RANCANGAN_B.md))

Sistem **S-F** = D-1 **atau** (router R **dan** `zs > τ`). τ = −2,744 dipilih hanya di data tahap G (persentil ke-95 `zs` sinus
takikardia, maksimum dari tiga dataset). Dalam sampel tahap G, `zs > τ` sendiri menangkap 48–74% window flutter.

| Hipotesis | Kriteria | Hasil | Vonis |
|---|---|---|---|
| H-B1 flutter kembali (AFDB) | recall AFL S-F − D-1 ≥ 0,15, CI bawah > 0, **dan** recall 08378 ≥ 0,50 | 0,272 → 0,439 (Δ +0,168; CI Δ [0,000; 0,270]); **08378: 0,00** | **tidak lolos** |
| H-B2 sinus takikardia asli | alarm window latihan fisik ≥ 120 bpm ≤ 5% | 0,5% → 2,8% [1,2; 5,1] (P2: 98,4%) | lolos |
| H-B3 alarm palsu Holter | episode palsu/jam gabungan 7 Holter, S-F − S1 ≤ 0,10 | 0,799 → 0,801 (Δ +0,002 [−0,002; +0,005]) | lolos |

**Keputusan (aturan yang dikunci): H-B1 tidak lolos → berhenti.** S-F tidak menggantikan S1.

AFDB, rincian (window; CI bootstrap rekaman):

| | D-1 | S-F | S-F τ98 | Tanpa router | P2 (v3.1) |
|---|---|---|---|---|---|
| Recall AFL | 0,272 | 0,439 | 0,335 | 0,470 | 0,852 |
| Recall AFL tanpa 04936 | 0,134 | 0,144 | 0,136 | 0,186 | – |
| Recall 08378 (AFL 2:1) | 0,00 | 0,00 | 0,00 | 0,00 | 1,00 |
| Recall AFIB | 0,947 | 0,948 | 0,948 | 0,949 | 0,935 |
| Alarm palsu window Normal | 0,8% | 0,8% | 0,8% | 1,2% | 7,6% |
| Macro-F1 2 kelas | 0,968 | 0,969 | 0,969 | 0,968 | 0,926 |
| Episode palsu/jam (≥ 30 s) | 0,117 | 0,117 | 0,117 | 0,121 | – |

Recall AFL per pasien (D-1 → S-F): 04936 0,37 → 0,65; 04908 0,09 → 0,17; 06426 0,43 → 0,48; 07910 0,53 → 0,53; 08378, 08215, 04043
tetap 0. Hampir seluruh kenaikan berasal dari 04936. Alarm tambahan S-F di AFDB: 193 window AFL, 73 AFIB, 4 Normal.

Latihan fisik (window ≥ 120 bpm, n = 2.189): D-1 0,5%, S-F 2,8%, S-F τ98 0,9%, tanpa router 3,9%, P2 98,4%. Episode palsu/jam: 0,13 →
0,27 (S-F), 0,50 (tanpa router). **Router memang perlu:** tanpa router, alarm palsu Normal AFDB dan latihan naik tanpa menangkap 08378.

Holter (episode palsu/jam D-1 → S-F; Se episode ≥ 30 s): NSRDB 1,234 → 1,234; EDB 0,176 → 0,176; SHDB-AF 0,866 → 0,869 (Se 0,942 → 0,948);
afpdb 0,893 → 0,934; incartdb 0,773 → 0,773; svdb 2,071 → 2,045; Icentia11k 0,281 → 0,281 (Se 0,940 → 0,944).

**Analisis setelah hasil (deskriptif, bukan pengujian):** router bekerja untuk 08378 (305 dari 306 window AFL masuk regime R; detak
median 138 bpm, CV 0,008), tetapi `zs` 08378 (median −3,91, persentil 90: −3,41) berada di antara sinus takikardia klinis tahap G (median
−7,69) dan flutter klinis tahap G (−2,49), setara window Normal AFDB di regime R (−3,34; hanya 22 window), dan di bawah τ = −2,74.
04936 (median −2,13) dan 07910 (−1,87) dikenali. Bila τ diturunkan ke median 08378, separuh 08378 tertangkap, tetapi window latihan fisik
di regime R yang dialarmkan naik dari 3,4% ke 13,4% (n = 1.566) dan sinus takikardia tahap G ke 6,7%; itu juga berarti memilih ambang di
AFDB (tidak diizinkan rancangan). Kemungkinan penyebab yang tidak bisa dibedakan di sini: kanal AFDB bukan lead I (ECGFounder 1-lead dilatih di
lead I), gelombang F 08378 kecil di kanal ini, atau sifat rekaman Holter lama. svdb tidak punya label ritme, jadi alarm pada SVT tidak
bisa dihitung (penyimpangan 2).

## Tafsir keseluruhan

1. **Expert flutter murah:** biayanya kecil di semua data negatif (latihan fisik +2,3 poin, Holter +0,002/jam, AFDB Normal tetap
   0,8%), dan ia menangkap flutter yang memang dikenali ECGFounder (04936, flutter klinis Chapman/Georgia/PTB-XL).
2. **Tetapi kasus targetnya, flutter 2:1 08378, hampir tidak dibedakan ECGFounder dari window Normal AFDB**, bahkan tanpa router.
   Menurunkan τ ke level 08378 mengembalikan sebagian trade-off (alarm latihan fisik di regime R 3,4% → 13,4%).
3. Trade-off paper 2 tetap ada untuk flutter seperti 08378: hanya RR (P2) yang menangkapnya, dengan harga alarm sinus takikardia 98%.
   Apakah 08378 mewakili flutter 2:1 di perangkat SIHEDAF tidak bisa diketahui tanpa data perangkat (satu pasien).

## Yang tidak bisa disimpulkan

- 08378 adalah satu pasien. Kegagalan di sana tidak membuktikan ECGFounder gagal untuk semua flutter 2:1; tahap G justru menunjukkan
  flutter klinis cepat-teratur dikenali (AUROC 0,91–0,99).
- Hasil tahap B memakai kanal 0 AFDB (bukan lead I). Uji dengan lead yang sama dengan perangkat membutuhkan data perangkat.
- Ablation tanpa router hanya di AFDB dan latihan fisik (penyimpangan 1).

## Langkah berikutnya

- S1 (D-1 + 30 s) tetap sistem terbaik untuk deteksi AF 2 kelas. S-F bisa disimpan sebagai opsi bila data perangkat menunjukkan flutter
  2:1 perangkat dikenali ECGFounder (ambang τ sudah dikunci; tinggal diuji).
- Definition of Done terpenuhi (notebook, README, laporan PDF dengan perbandingan D-1/P2/v1 dan uji EKG latihan fisik asli sebagai pengganti
  uji stres sintetis, assert angka, render halaman diperiksa, baris di README root).

Lingkungan: CachyOS lokal, RTX 5060 8 GB, venv `sihedaf-v11` (torch 2.11, sklearn 1.9), 7 Desember 2026.
