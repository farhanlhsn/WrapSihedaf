import { LABEL_AI_UNAVAILABLE, LABEL_NOT_ENOUGH_DATA, LABEL_UNREADABLE } from "./config.js";

/**
 * Terjemahkan jawaban ai-service menjadi kolom hasil + notifikasi.
 *
 * Kontrak dengan frontend (src/components/dashboard/ResultKind.ts):
 * - resultClass 0/1/2 = Normal/AFIB/AFL; "Normal" hanya bila confidenceLevel > 0.
 * - resultLabel "Not Enough Data" → "Rekaman terlalu singkat".
 * - Kelas 0 dengan keyakinan 0 dan ≥ 150 sampel → "Hasil AI tidak tersedia".
 * confidenceLevel = probabilitas kelas yang dipilih (bukan probabilitas "Normal").
 *
 * @param {number} sampleCount
 * @param {{ ok: true, body: any } | { ok: false, error: string } | null} ai  null = AI tidak dipanggil
 */
export function interpretAnalysis(sampleCount, ai) {
  if (ai === null) {
    return {
      resultClass: 0,
      resultLabel: LABEL_NOT_ENOUGH_DATA,
      confidenceLevel: 0,
      analysis: { status: "not_enough_data", samples: sampleCount },
      notification: {
        type: "SYSTEM_INFO",
        title: "Rekaman Terlalu Singkat",
        message: "Rekaman kurang dari 3 detik sehingga belum bisa dianalisis. Coba rekam lagi dan biarkan berjalan lebih lama.",
      },
    };
  }

  if (!ai.ok) {
    return {
      resultClass: 0,
      resultLabel: LABEL_AI_UNAVAILABLE,
      confidenceLevel: 0,
      analysis: { status: "ai_error", error: ai.error, samples: sampleCount },
      notification: {
        type: "SYSTEM_INFO",
        title: "Hasil AI Belum Tersedia",
        message: "Rekaman tersimpan, tetapi layanan AI tidak memberi hasil. Coba rekam lagi beberapa saat lagi.",
      },
    };
  }

  const body = ai.body;
  const analysis = { ...body, samples: sampleCount };

  if (body.status !== "ok") {
    return {
      resultClass: 0,
      resultLabel: LABEL_UNREADABLE,
      confidenceLevel: 0,
      analysis,
      notification: {
        type: "SYSTEM_INFO",
        title: "Sinyal Tidak Terbaca",
        message: "Detak jantung tidak terbaca jelas pada rekaman ini. Pastikan wristband terpasang pas dan tangan tetap diam selama merekam, lalu coba lagi.",
      },
    };
  }

  const resultClass = Number(body.class_id);
  const confidenceLevel = Number(body.confidence);
  const base = { resultClass, resultLabel: String(body.class_name), confidenceLevel, analysis };

  if (resultClass === 1) {
    return {
      ...base,
      notification: {
        type: "AF_DETECTED",
        title: "Peringatan: Indikasi Atrial Fibrillation",
        message: "AI menemukan pola tidak teratur yang mirip Atrial Fibrillation (AFIB). Ini bukan diagnosis; tunjukkan hasil ini ke dokter, terutama bila ada keluhan.",
      },
    };
  }
  if (resultClass === 2) {
    return {
      ...base,
      notification: {
        type: "AF_DETECTED",
        title: "Peringatan: Indikasi Atrial Flutter",
        message: "AI menemukan pola yang mirip Atrial Flutter (AFL). Ini bukan diagnosis; tunjukkan hasil ini ke dokter, terutama bila ada keluhan.",
      },
    };
  }
  return {
    ...base,
    notification: {
      type: "SYSTEM_INFO",
      title: "Pengukuran Selesai",
      message: "Jarak antar detak pada rekaman ini terlihat teratur (irama normal). Tetap pantau secara berkala.",
    },
  };
}

/** Ringkasan analisis untuk respons API (tanpa daftar window agar ringan). */
export function publicAnalysis(analysis) {
  if (!analysis || typeof analysis !== "object") return null;
  return {
    status: analysis.status ?? null,
    signalType: analysis.signal_type ?? null,
    probabilities: analysis.probabilities ?? null,
    heartRateBpm: analysis.heart_rate_bpm ?? null,
    windowsTotal: analysis.n_windows ?? null,
    windowsValid: analysis.n_windows_valid ?? null,
    alarmWindowFraction: analysis.alarm_window_fraction ?? null,
    warnings: analysis.warnings ?? [],
    reason: analysis.reason ?? analysis.error ?? null,
    model: analysis.model ? { version: analysis.model.version, weightsSha256: analysis.model.weights_sha256 } : null,
  };
}
