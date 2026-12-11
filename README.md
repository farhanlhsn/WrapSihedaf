# SiHEDAF — monorepo web

Platform pemantau irama jantung dari wristband PPG: web (Next.js), microservice backend, dan layanan AI yang
memakai paket model **WrapSihedaf v3.1** (`sihedaf_v3_1.pt`, MicroTransformer, kelas Normal / AFIB / AFL).
Semua berjalan dengan Docker Compose.

> Ini branch **`web`** repo WrapSihedaf: hanya berisi aplikasi web dan tidak berbagi riwayat dengan `main`.
> Riset dan paket model ada di branch [`main`](https://github.com/farhanlhsn/WrapSihedaf/tree/main); salinan paket
> produksinya ada di `services/ai-service/sihedaf/`.

| Bagian | Sumber |
|---|---|
| `frontend/` | [farhanlhsn/SiHEDAF-FE](https://github.com/farhanlhsn/SiHEDAF-FE) commit `579ea7c` (lihat "Perubahan pada frontend") |
| `services/ai-service/sihedaf/` | [farhanlhsn/WrapSihedaf](https://github.com/farhanlhsn/WrapSihedaf) commit `79e0a32`, paket produksi v3.1 ([SOURCE.md](services/ai-service/sihedaf/SOURCE.md)); isinya identik dengan `main` commit `ec2829a` (dicek 7 Desember 2026) |
| `services/*-service`, `gateway/`, `tools/` | dibuat di monorepo ini, mengikuti kontrak API yang dipanggil frontend |

## Arsitektur

```
                      Caddy (HTTPS, sihedaf.duckdns.org)
                      │                         │
             /api/v1/iot/*                semua path lain
                      │                         │
 wristband ──────────►│                         ▼
                      │                 frontend (Next.js :3000)
                      │                         │ route API server-side
                      ▼                         ▼
                 gateway (nginx :8000) ◄────────┘
       ┌──────────────┼──────────────────┬──────────────────────┐
  /api/v1/auth   /api/v1/measurement   /api/v1/notification
       │          /api/v1/iot                │
       ▼              ▼                       ▼
 auth-service   measurement-service ──► notification-service
   :4001          :4002   │  (internal: POST /internal/notifications)
       │              │   └──► ai-service :8001 (FastAPI + PyTorch, tidak diekspos)
       ▼              ▼                       ▼
   auth_db      measurement_db          notification_db      (satu Postgres, satu database + user per service)
```

| Service | Tanggung jawab |
|---|---|
| **frontend** | UI dan route API Next.js (`/api/v1/*`) yang menyimpan token di cookie httpOnly lalu meneruskan ke gateway |
| **gateway** | Satu pintu API. `/internal/*` dan ai-service tidak pernah diekspos |
| **auth-service** | Daftar, login (JWT access + refresh), profil, ubah kata sandi, reset kata sandi lewat email |
| **measurement-service** | Wristband (protokol polling HTTP), pengikatan perangkat, sesi rekam 3 menit, panggilan AI, riwayat, sinyal |
| **notification-service** | Notifikasi in-app (hasil AF/AFL, sinyal tidak terbaca, dst.) |
| **ai-service** | Klasifikasi ritme dari PPG/EKG/IBI dengan paket WrapSihedaf v3.1 |
| **postgres**, **mailpit** | Database; penampung email dev (reset kata sandi) |
| **device-simulator** | Wristband virtual (profile `simulator`) untuk mencoba alur tanpa perangkat |

## Menjalankan

Butuh git, Docker Engine, dan Docker Compose v2. Image ±3 GB (ai-service berisi PyTorch CPU ±1,7 GB).

```bash
git clone -b web https://github.com/farhanlhsn/WrapSihedaf.git sihedaf
cd sihedaf
./scripts/init-env.sh             # sekali: .env dengan rahasia acak
docker compose up -d --build      # build pertama ±5 menit
docker compose ps                 # tunggu semua (healthy)
```

- Web: http://localhost:3000 (port diatur `FRONTEND_PORT`)
- Gateway API: http://localhost:8000 (`/healthz`)
- Email reset kata sandi (dev): http://localhost:8025

Port hanya dibuka di `127.0.0.1` (atur `BIND_ADDRESS`). Akses dari luar lewat reverse proxy (bagian berikut).
Ubah port di `.env` bila sudah dipakai aplikasi lain, lalu jalankan `docker compose up -d` lagi.

Sehari-hari:

```bash
docker compose logs -f measurement-service   # log satu service
git pull && docker compose up -d --build     # perbarui ke commit terbaru
docker compose down                          # hentikan; data tetap di volume pgdata
```

> **`docker compose down -v` menghapus volume `pgdata`, yaitu semua akun dan rekaman.** Jangan dipakai di server
> yang berisi data pengguna. Nama project Compose tetap `sihedaf` dan image bertag `sihedaf/*:latest`, jadi satu
> host hanya menjalankan satu salinan; salinan kedua butuh `-p <nama lain>`, port lain, dan tag image lain.

### Mencoba tanpa wristband

```bash
docker compose --profile simulator up -d device-simulator      # wristband "SIMULATOR01", ritme normal
SIM_RHYTHM=af docker compose --profile simulator up -d device-simulator   # pola Atrial Fibrillation
```

Daftar → masuk → di "Hubungkan perangkat" isi `SIMULATOR01` → Dashboard → **Mulai Monitoring**. Simulator merekam
3 menit seperti wristband asli (atau tekan **Hentikan Monitoring** lebih awal), lalu hasil AI muncul di dashboard,
riwayat, dan notifikasi.

### Domain (Caddy)

Di server produksi, Caddy sistem (`/etc/caddy/Caddyfile`) melayani `https://sihedaf.duckdns.org`:

```caddyfile
sihedaf.duckdns.org {
	encode zstd gzip
	handle /api/v1/iot/* {
		reverse_proxy 127.0.0.1:8000    # wristband → gateway
	}
	handle {
		reverse_proxy 127.0.0.1:3300    # web (FRONTEND_PORT di .env server)
	}
}
```

Wristband diarahkan ke `https://sihedaf.duckdns.org/api/v1/iot/device/<MAC>/poll`. Di `.env` server:
`FRONTEND_PUBLIC_URL=https://sihedaf.duckdns.org` (tautan email reset). Route API frontend lain tidak perlu diekspos
terpisah; browser hanya bicara dengan Next.js.

## AI

`ai-service` memuat `sihedaf_v3_1.{pt,json}` lewat `ECGPredictor` asli WrapSihedaf: checksum SHA-256 bobot dan
konstanta praproses diperiksa saat start, bias kelas `[0.0, -0.5, -4.5]` diterapkan, dan uji cepat BACKEND.md
(`predict_ibi([800, 810, …])` → Normal) harus lolos. Bila tidak, service gagal start (tidak pernah jalan dengan bobot acak).

Model menerima urutan interval antar-detak (IBI). Alur per rekaman:

1. Sinyal diubah ke 50 Hz. **PPG** (bawaan, `AI_SIGNAL_TYPE=ppg`): detak dicari dari gelombang denyut
   ([`app/ppg.py`](services/ai-service/app/ppg.py): bandpass, polaritas otomatis, titik kemiringan naik maksimum).
   **EKG** (`ecg`): detektor R-peak resmi `hrv_core.detect_rpeaks`.
2. Window 10 dtk bergeser 5 dtk, aturan kualitas `hrv_core.window_quality`, sekuens 30 detak: identik dengan
   `predict_ecg` (diuji bit demi bit).
3. Khusus PPG, gerbang kualitas tambahan: energi di pita denyut dan kemiripan bentuk denyut dengan templat. Minimal
   20% window harus terbaca (`AI_MIN_VALID_FRACTION`). Tanpa ini derau acak terbaca sebagai "AF".
4. Ringkasan = rata-rata probabilitas window valid → kelas + keyakinan (probabilitas kelas terpilih).

`POST /predict` (internal) menerima `{signal | raw_ppg | ibi_ms, sampling_rate, signal_type?}` dan mengembalikan
kelas, probabilitas, detak/menit, jumlah window valid, peringatan `takikardia_teratur`, dan versi model.
Hasil disimpan measurement-service; arti untuk frontend:

| Kondisi | `resultClass` / `resultLabel` / `confidenceLevel` | Tampilan frontend |
|---|---|---|
| AI: Normal | `0` / `Normal` / p | Irama normal |
| AI: AFIB / AFL | `1` / `AFIB (Atrial Fibrillation)`, `2` / `AFL (Atrial Flutter)` / p | Terdeteksi AF / AFL + notifikasi `AF_DETECTED` |
| < 150 sampel (3 dtk) | `0` / `Not Enough Data` / 0 | Rekaman terlalu singkat |
| Sinyal tidak terbaca | `0` / `Sinyal Tidak Terbaca` / 0 | Sinyal tidak terbaca + saran memasang wristband (dibaca dari `analysis.status`) |
| ai-service gagal | `0` / `AI Tidak Tersedia` / 0 | Hasil AI tidak tersedia |

Rollback model: `AI_MODEL_NAME=sihedaf_v2`. Memperbarui paket: `./scripts/sync-model.sh`.

> **Batasan model (dari laporan WrapSihedaf):** dilatih pada EKG AFDB (23 pasien) yang disimulasikan ke 50 Hz,
> belum pada rekaman perangkat SiHEDAF berlabel dokter. Ritme cepat yang teratur (sinus takikardia, mulai ±115 bpm)
> cenderung dilaporkan AFIB/AFL; ai-service menandainya `takikardia_teratur` tanpa mengubah kelas, dan frontend
> menampilkan catatan "irama cepat dan teratur" di samping hasil AF/AFL (aturan produk
> menunggu keputusan pemilik produk). Deteksi AFL lemah (recall ±0,59). Pada PPG, IBI adalah interval denyut nadi,
> bukan RR EKG; jalur PPG divalidasi dengan sinyal sintetis, belum dengan rekaman wristband asli. Hasil bukan diagnosis.

## Protokol wristband

Sesuai handbook IoT SiHEDAF (HTTP polling, `deviceNumber` = MAC tanpa pemisah):

| Tahap | Request | Jawaban `data` |
|---|---|---|
| IDLE, tiap 5 dtk | `GET /api/v1/iot/device/<MAC>/poll` | `{ hasTask: false }` atau `{ hasTask: true, measurementId, samplingRate: 50, maxDurationSec: 180 }` |
| Merekam, tiap 2 dtk | `POST /api/v1/iot/device/<MAC>/submit` `{ "rawPpgData": [..100 sampel..] }` | `{ status: "CONTINUE" }`, atau `{ status: "STOP" }` bila dihentikan dari web |
| Selesai (3 menit) | `POST …/submit` `{ "rawPpgData": [], "isFinished": true }` | `{ status: "STOP", resultClass, resultLabel, afibDetected, totalData }` |

Wristband terdaftar otomatis saat poll pertama; pengguna lalu mengikatnya dengan Device ID yang sama. Sesi yang lewat
`MEASUREMENT_TIMEOUT_SECONDS` (wristband mati di tengah rekaman) diselesaikan server dengan data yang ada.
`IOT_DEVICE_KEY` (opsional) mewajibkan header `X-Device-Key`.

## Uji

```bash
# Unit test microservice Node (tanpa database)
docker run --rm -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD/services:/srv" -w /srv node:24-alpine \
  sh -c "npm ci && npm test"

# Unit test ai-service (model asli, sinyal sintetis: normal, AF, takikardia, derau, artefak, EKG, paritas predict_ecg)
docker build -t sihedaf-ai services/ai-service
docker run --rm -u root -v "$PWD/services/ai-service/tests:/srv/tests:ro" \
  -v "$PWD/services/ai-service/requirements-dev.txt:/srv/requirements-dev.txt:ro" -e PYTHONPATH=/srv:/srv/sihedaf \
  sihedaf-ai sh -c "pip install -q -r requirements-dev.txt && python -m pytest -q tests"

# Frontend (test, lint, build)
docker run --rm -u "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD/frontend:/app" -w /app node:24-alpine \
  sh -c "npm ci && npm test && npm run lint && npm run build"

# End-to-end pada stack yang sedang jalan (lewat route frontend, wristband simulator, email di Mailpit)
python3 scripts/e2e_test.py --frontend http://localhost:3000
```

`-u "$(id -u):$(id -g)"` membuat `node_modules/` dan `.next/` milik user sendiri, bukan root. Bila port di `.env`
diubah, beri e2e `--frontend`, `--gateway`, dan `--mailpit` yang sesuai. E2e membuat akun `e2e-…@sihedaf.test` dan
tidak menghapusnya, jadi jalankan di stack pengembangan, bukan di server berisi data pengguna.

Terakhir diuji 7 Desember 2026 dari clone bersih: 12 tes Node, 45 tes ai-service, 467 tes frontend + lint + build,
dan e2e lolos semua.

## Struktur

```
frontend/                 Next.js 16 (SiHEDAF-FE) + Dockerfile
gateway/nginx.conf        routing API
services/
  common/                 kode bersama Node: envelope respons, error, JWT, Postgres + migrasi, logger
  auth-service/           src/, migrations/, test/
  measurement-service/    src/ (routes/iot.js, routes/measurement.js, finalize.js, jobs.js), migrations/, test/
  notification-service/
  ai-service/             app/ (FastAPI, detektor PPG, inference), sihedaf/ (paket WrapSihedaf), tests/
  Dockerfile.node         satu Dockerfile untuk ketiga service Node (npm workspaces)
infra/postgres/           pembuatan database per service
tools/device-simulator/   wristband virtual
scripts/                  init-env.sh, sync-model.sh, e2e_test.py
```

## Perubahan pada frontend

Sengaja minimal; kontrak API frontend tidak diubah (backend yang menyesuaikan):

- `next.config.ts`: `output: "standalone"` untuk image Docker.
- `AuthCookies.ts`: `SIHEDAF_COOKIE_SECURE` (opsional) untuk menonaktifkan cookie `Secure` bila build production
  diakses lewat HTTP biasa; bawaan tetap `Secure` di production. Test ditambahkan.
- `Dockerfile`, `.dockerignore`, `.env.example`.
- `AGENTS.md`: bagian "Monorepo dan Docker" dan catatan backend yang sudah diperbaiki di monorepo.

## Konfigurasi

Semua variabel ada di [.env.example](.env.example). Untuk produksi: isi `SMTP_*` dengan server email asli (bawaan
Mailpit hanya menampung email), set `FRONTEND_PUBLIC_URL`, dan biarkan `ALLOW_DEVICE_TAKEOVER=false`.
