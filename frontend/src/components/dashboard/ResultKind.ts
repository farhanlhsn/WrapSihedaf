import { SAMPLE_RATE_HZ } from "@/components/dashboard/Signal";

/**
 * The one place that decides what a measurement result means. The backend
 * writes resultClass 0/1/2 (Normal/AFIB/AFL), "Not Enough Data" for 1–149
 * samples, and "Normal (N)" with confidence 0 both when the AI call failed and
 * when there were no samples at all (the AI is never called then), so the
 * label alone is never enough. UI code must not look at label text itself.
 */
export type ResultKind =
  | "normal"
  | "af"
  | "flutter"
  | "short"
  | "unreadable"
  | "unavailable"
  | "pending";

/** The AI summary the backend attaches to a measurement (`analysis`, see publicAnalysis). */
export type MeasurementAnalysis = {
  /** "ok", "tidak_terbaca" (signal unreadable), "ai_error" or "not_enough_data". */
  status?: string | null;
  /** e.g. "takikardia_teratur": a fast, regular rhythm the model tends to read as AF/AFL. */
  warnings?: readonly string[] | null;
};

export type ClassifiableResult = {
  status?: string | null;
  resultClass?: number | null;
  resultLabel?: string | null;
  confidenceLevel?: number | null;
  /** The recorded samples; history items and /latest carry them. */
  ppgResult?: { rawPpgData?: readonly unknown[] | null } | null;
  analysis?: MeasurementAnalysis | null;
};

/** The backend analyses a recording only from 3 s of samples (150 at 50 Hz). */
export const MIN_ANALYSABLE_SAMPLES = 3 * SAMPLE_RATE_HZ;

function hasConfidence(value: number | null | undefined) {
  return typeof value === "number" && Number.isFinite(value) && value > 0;
}

/**
 * A class-0 row without confidence: too short when it holds fewer than 150
 * samples (none, or no PPG row: the AI never saw it), else the AI failed.
 */
function withoutResult(m: ClassifiableResult): "short" | "unreadable" | "unavailable" {
  const data = m.ppgResult?.rawPpgData;
  const samples = Array.isArray(data) ? data.length : 0;

  if (samples < MIN_ANALYSABLE_SAMPLES) return "short";
  // The AI answered but could not read the pulse: the fix is the wristband fit, not a retry later.
  return m.analysis?.status === "tidak_terbaca" ? "unreadable" : "unavailable";
}

/** The AI service flagged a fast, regular rhythm, which the model tends to report as AF/AFL. */
export function hasFastRegularWarning(m: Pick<ClassifiableResult, "analysis"> | null | undefined): boolean {
  const warnings = m?.analysis?.warnings;
  return Array.isArray(warnings) && warnings.includes("takikardia_teratur");
}

export const FAST_REGULAR_NOTE =
  "Irama pada rekaman ini cepat dan teratur. Pada keadaan seperti ini, misalnya saat atau sesudah olahraga, AI bisa keliru membaca irama normal sebagai AF/AFL. Rekam ulang dalam keadaan istirahat sebelum menyimpulkan.";

export function classifyResult(m: ClassifiableResult): ResultKind {
  if (m.status && m.status.trim().toUpperCase() !== "COMPLETED") {
    return "pending";
  }

  const label = (m.resultLabel ?? "").trim().toLowerCase();

  if (label === "not enough data") return "short";

  if (m.resultClass === 1) return "af";
  if (m.resultClass === 2) return "flutter";
  if (m.resultClass === 0) {
    return hasConfidence(m.confidenceLevel) ? "normal" : withoutResult(m);
  }

  // resultClass missing: fall back to the label.
  if (label.includes("flutter") || label.startsWith("afl")) return "flutter";
  if (label.includes("fibrillation") || label.startsWith("af")) return "af";
  // A whole word, so "abnormal" never reads as normal.
  if (/\bnormal\b/.test(label)) {
    return hasConfidence(m.confidenceLevel) ? "normal" : withoutResult(m);
  }

  return "pending";
}

/** Kinds that carry the alert styling, the AF note and the doctor report link. */
export function isAlertKind(kind: ResultKind): kind is "af" | "flutter" {
  return kind === "af" || kind === "flutter";
}

export type ResultCopy = { label: string; title: string; sentence: string };

export const RESULT_COPY: Record<ResultKind, ResultCopy> = {
  normal: {
    label: "Normal Rhythm",
    title: "Irama Jantung Normal",
    sentence:
      "Jarak antar detak pada rekaman ini terlihat teratur. Tetap pantau secara berkala.",
  },
  af: {
    label: "Terdeteksi AF",
    title: "Terdeteksi Potensi AF",
    sentence:
      "AI menemukan pola tidak teratur yang mirip Atrial Fibrillation. Ini bukan diagnosis; tunjukkan hasil ini ke dokter, terutama bila ada keluhan.",
  },
  flutter: {
    label: "Terdeteksi AFL",
    title: "Terdeteksi Potensi Atrial Flutter",
    sentence:
      "AI menemukan pola yang mirip Atrial Flutter, salah satu jenis irama tidak teratur. Ini bukan diagnosis; tunjukkan hasil ini ke dokter, terutama bila ada keluhan.",
  },
  short: {
    label: "Rekaman terlalu singkat",
    title: "Rekaman terlalu singkat",
    sentence:
      "Rekaman ini kurang dari 3 detik sehingga belum bisa dianalisis. Coba rekam lagi dan biarkan berjalan lebih lama.",
  },
  unreadable: {
    label: "Sinyal tidak terbaca",
    title: "Sinyal tidak terbaca",
    sentence:
      "Detak jantung tidak terbaca jelas pada rekaman ini. Pastikan wristband terpasang pas dan tangan tetap diam selama merekam, lalu coba lagi.",
  },
  unavailable: {
    label: "Hasil AI tidak tersedia",
    title: "Hasil AI tidak tersedia",
    sentence:
      "Layanan AI tidak memberi hasil untuk rekaman ini. Coba rekam lagi beberapa saat lagi.",
  },
  pending: {
    label: "Belum ada hasil",
    title: "Hasil analisis belum tersedia",
    sentence: "Rekaman ini belum memiliki hasil analisis AI.",
  },
};
