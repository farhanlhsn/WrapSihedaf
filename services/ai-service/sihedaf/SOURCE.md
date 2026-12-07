# Asal paket model

Disalin apa adanya dari [farhanlhsn/WrapSihedaf](https://github.com/farhanlhsn/WrapSihedaf)
commit `79e0a327073cb3fafbf2e4754cebccfb942692fb`, sesuai panduan
`v3.1_kalibrasi_produksi/BACKEND.md` ("Backend menyalin v2_revisi/{hrv_core.py, sihedaf_models.py, predictor.py}
dan v3.1_kalibrasi_produksi/model_export/").

| File | Sumber | SHA-256 |
|---|---|---|
| `hrv_core.py` | `v2_revisi/hrv_core.py` | `d24c493a3965a32d…` |
| `sihedaf_models.py` | `v2_revisi/sihedaf_models.py` | `bec1da1881bed16f…` |
| `predictor.py` | `v2_revisi/predictor.py` | `75ce2c007063e894…` |
| `model_export/sihedaf_v3_1.pt` | `v3.1_kalibrasi_produksi/model_export/sihedaf_v3_1.pt` | `1a602bb07767afea…` |
| `model_export/sihedaf_v3_1.json` | `v3.1_kalibrasi_produksi/model_export/sihedaf_v3_1.json` | `ee993ebdbabe934c…` |
| `model_export/sihedaf_v2.pt` (rollback) | `v2_revisi/model_export/sihedaf_v2.pt` | `1a602bb07767afea…` |
| `model_export/sihedaf_v2.json` (rollback) | `v2_revisi/model_export/sihedaf_v2.json` | `27c5ffe786d64c7c…` |

**Jangan ubah file di folder ini secara manual.** Perbarui dengan `scripts/sync-model.sh` dari WrapSihedaf
(paket aktif ditentukan pemilik repo WrapSihedaf). `ECGPredictor` memeriksa checksum bobot terhadap JSON dan
konstanta praproses `hrv_core` terhadap metadata, jadi file yang tertukar membuat ai-service gagal start.
