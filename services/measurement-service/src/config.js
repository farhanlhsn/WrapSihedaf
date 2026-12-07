import { env } from "@sihedaf/common";

const num = (name, fallback) => Number(env(name, String(fallback)));

export const config = {
  port: num("PORT", 4002),
  aiServiceUrl: env("AI_SERVICE_URL", "http://ai-service:8001").replace(/\/+$/, ""),
  aiTimeoutMs: num("AI_TIMEOUT_MS", 30_000),
  /** Kosong = pakai default ai-service (AI_SIGNAL_TYPE di sana). */
  aiSignalType: env("AI_SIGNAL_TYPE", ""),
  notificationServiceUrl: env("NOTIFICATION_SERVICE_URL", "http://notification-service:4003").replace(/\/+$/, ""),
  /** Laju sampel wristband (Hz). Frontend juga menghitung durasi dengan 50 Hz. */
  samplingRate: num("DEVICE_SAMPLING_RATE", 50),
  /** AI dipanggil mulai 3 detik data (sama dengan aturan frontend: 150 sampel pada 50 Hz). */
  minSamples: num("MIN_ANALYSABLE_SAMPLES", 150),
  maxRecordingSeconds: num("MAX_RECORDING_SECONDS", 180),
  /** Sesi IN_PROGRESS yang lebih tua dari ini diselesaikan server (wristband mati/hilang sinyal). */
  measurementTimeoutSeconds: num("MEASUREMENT_TIMEOUT_SECONDS", 240),
  /** Start ditolak bila wristband tidak polling selama ini (frontend: STALE_AFTER_MS 30 dtk). */
  deviceStaleSeconds: num("DEVICE_STALE_SECONDS", 30),
  /** Sweeper menandai OFFLINE setelah ini tanpa kabar. */
  deviceOfflineSeconds: num("DEVICE_OFFLINE_SECONDS", 60),
  maxChunkSamples: num("MAX_CHUNK_SAMPLES", 2000),
  /** Satu akun boleh mengambil alih wristband milik akun lain (mode demo satu jam fisik). */
  allowDeviceTakeover: env("ALLOW_DEVICE_TAKEOVER", "false") === "true",
  /** Bila diisi, wristband wajib mengirim header X-Device-Key dengan nilai ini. */
  iotDeviceKey: env("IOT_DEVICE_KEY", ""),
  jobIntervalMs: num("JOB_INTERVAL_MS", 15_000),
};

export const LABEL_NOT_ENOUGH_DATA = "Not Enough Data"; // dibaca frontend (ResultKind.ts)
export const LABEL_UNREADABLE = "Sinyal Tidak Terbaca";
export const LABEL_AI_UNAVAILABLE = "AI Tidak Tersedia";
