# v18 — pemilihan bias P2 yang nested sepenuhnya

Rancangan dikunci sebelum training: [RANCANGAN.md](RANCANGAN.md) (SHA-256 di `logs/v18_praregistrasi.log`). Disiapkan untuk revisi
paper 2 (HISS), keberatan R5.

## Tujuan

Bias kelas P2 (MicroTransformer + bias cross-fit, `sihedaf_cv.crossfit_bias`) untuk fold uji k dipilih dari OOF fold lain. Model
fold-fold itu dilatih dengan pasien fold k, jadi pemilihan bias tidak nested sepenuhnya. v18 melatih 50 model tambahan supaya bias
fold k dipilih hanya dari prediksi model yang **tidak pernah** melihat pasien fold k. Setelah itu angka AFDB P2 versi lama dan versi
nested dibandingkan.

## Cara kerja

- Untuk setiap ulangan r (5) dan pasangan fold {j, k} (10): model resep v3 dilatih pada tiga fold lainnya, lalu memprediksi fold j dan
  k. Seed `2026 + 100·r + 10·j + k`.
- Bias nested fold k = `fit_class_bias` (grid −7…+3) pada prediksi fold j ≠ k dari model pasangan {j, k}. Bias itu diterapkan ke OOF
  standar v3 fold k. Prediksi model standar tidak berubah; yang berubah hanya cara memilih bias.
- Data, fold, resep, pemilihan bias, dan metrik diimpor dari v3 (`sihedaf_cv`), tidak disalin.

## File

| File | Isi |
|---|---|
| `bias_nested.py` | `paritas` (uji paritas training), `latih` (50 model pasangan, bisa dilanjutkan), `evaluasi` |
| `bias_nested.ipynb` | Menjalankan ketiga tahap; model pasangan yang ada di cache dilewati, jadi tanpa training ulang ±2,5 menit. Sel **Kesimpulan** di-`assert` terhadap hasil |
| `laporan/build_report.py` | Laporan PDF dua tahap (`--extract` menghitung ulang prediksi dan bias dari cache dengan `assert`, lalu merakit PDF) |
| `laporan/laporan_v18_bias_nested.pdf` | Laporan 3 halaman: ringkasan, lama vs nested vs v1, bias per fold, metode dan batasan |
| `cache/v18/notebook.json` | lingkungan dan durasi eksekusi notebook |
| `cache/v18/paritas.json` | hasil uji paritas |
| `cache/v18/pasangan/r{r}_j{j}_k{k}.npz` | indeks dan probabilitas fold j dan k dari model pasangan |
| `cache/v18/ringkasan.json` | metrik lama vs nested, bias per fold, angka naskah, tafsir |
| `logs/v18_{paritas,latih,evaluasi}.log` | log |

## Cara menjalankan (dari root repo)

```bash
python tools/run_notebook.py v18_bias_nested/bias_nested.ipynb   # ketiga tahap sekaligus (cwd = folder versi)
python v18_bias_nested/laporan/build_report.py --extract
python v18_bias_nested/laporan/build_report.py
```

Atau tahap demi tahap:

```bash
python v18_bias_nested/bias_nested.py paritas
python v18_bias_nested/bias_nested.py latih      # ±25 s per model di GPU; berkas yang sudah ada dilewati
python v18_bias_nested/bias_nested.py evaluasi
```

Dijalankan 29 November 2026 di Linux lokal dengan GPU NVIDIA RTX 5060 (venv `sihedaf-v11`): uji paritas 48 s, 50 model ±22 menit
(22–29 s per model), evaluasi ±2 menit.

## Hasil

**Uji paritas:** melatih ulang model standar ulangan 0, fold 0 menghasilkan prediksi identik dengan OOF tersimpan (kesamaan argmax
100%, rata-rata |Δp| = 0). Versi "lama" di evaluasi sama persis dengan referensi v3 `MicroTransformer +bias` (di-`assert`).

AFDB, pooled OOF rata-rata lima ulangan, CI 95% bootstrap pasien 2.000× (resample yang sama dengan v3):

| Metrik | Lama (cross-fit v3) | Nested | Nested − lama | P(Δ > 0) |
|---|---|---|---|---|
| Macro-F1 | 0,832 (0,672–0,920) | 0,830 (0,678–0,920) | −0,002 (−0,007 s.d. 0,011) | 0,39 |
| Recall Normal | 0,924 (0,845–0,967) | 0,929 (0,860–0,968) | +0,006 (0,001 s.d. 0,015) | 1,00 |
| Recall AFIB | 0,932 (0,903–0,960) | 0,928 (0,899–0,955) | −0,004 (−0,011 s.d. 0,003) | 0,11 |
| Recall AFL | 0,592 (0,133–0,909) | 0,572 (0,154–0,915) | −0,020 (−0,035 s.d. 0,027) | 0,27 |
| Presisi AFL | 0,715 (0,260–0,946) | 0,732 (0,263–0,943) | +0,017 (−0,008 s.d. 0,041) | 0,94 |

Hasil yang dipakai naskah (rata-rata lima ulangan):

| | Lama | Nested |
|---|---|---|
| Alarm pada window Normal ≥ 120 bpm (100 window, 7 pasien) | 95,2% | 93,6% |
| Alarm pada window flutter 08378 (306 window) | 100% | 100% |
| Recall AFL 08378 | 95,8% | 95,7% |

**Bias per fold.** Lama: AFIB −1,0…+0,25, AFL −5,5…−4,0, tidak ada yang di batas grid. Nested: AFIB −1,5…+0,5, AFL −7,0…−2,25;
2 dari 25 bias AFL (ulangan 1 fold 3, ulangan 4 fold 1) menempel di batas bawah grid (−7). Bias nested lebih bervariasi karena
dipilih dari model yang dilatih dengan tiga fold, bukan empat.

**Tafsir yang dikunci:** |Δ Macro-F1| < 0,02 dan kedua hasil naskah berubah < 5 poin persentase → **kebocoran pemilihan bias tidak
memengaruhi kesimpulan**. Angka AFDB di naskah tidak perlu diganti. Dalam jawaban reviewer, angka nested dilaporkan sebagai
analisis sensitivitas.

## Batasan dan status Definition of Done

- Versi ini hanya mengganti cara memilih bias. Pemilihan bias di dalam setiap sampel bootstrap (bootstrap bersarang v3.2) tidak
  diulang.
- Model pasangan dilatih dengan 3/5 data, sedangkan model standar dengan 4/5. Bias dari model yang lebih lemah bisa sedikit berbeda
  dari bias "ideal" model standar. Inilah harga desain nested tanpa melatih ulang model standar.
- Definition of Done: notebook ter-eksekusi penuh (2 Desember 2026, Linux lokal, RTX 5060, ±2,5 menit dari cache) dan laporan PDF
  (angka diverifikasi `assert`, ketiga halaman dirender dan dilihat) sudah ada. Uji stres takikardia (butir 9) tidak dijalankan ulang
  karena bobot model standar tidak berubah; ini analisis untuk jawaban reviewer, bukan kandidat produksi.
