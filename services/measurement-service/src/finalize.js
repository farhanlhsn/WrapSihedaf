import { internalFetch, logger } from "@sihedaf/common";

import { interpretAnalysis } from "./analysis.js";
import { config } from "./config.js";
import { getMeasurement } from "./repo.js";

async function callAi(samples) {
  const body = { signal: samples, sampling_rate: config.samplingRate };
  if (config.aiSignalType) body.signal_type = config.aiSignalType;

  let lastError = "unknown";
  for (let attempt = 0; attempt < 2; attempt += 1) {
    try {
      const response = await fetch(`${config.aiServiceUrl}/predict`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify(body),
        signal: AbortSignal.timeout(config.aiTimeoutMs),
      });
      const json = await response.json().catch(() => null);
      if (response.ok && json && typeof json.status === "string") return { ok: true, body: json };
      lastError = `HTTP ${response.status}: ${JSON.stringify(json?.detail ?? json)?.slice(0, 300)}`;
      if (response.status < 500) break; // input ditolak: retry tidak menolong
    } catch (error) {
      lastError = error.message;
    }
    await new Promise((resolve) => setTimeout(resolve, 1000));
  }
  logger.error("ai-service gagal", { error: lastError });
  return { ok: false, error: lastError };
}

async function notify(userId, measurementId, notification) {
  try {
    await internalFetch(`${config.notificationServiceUrl}/internal/notifications`, {
      method: "POST",
      body: { userId, ...notification, sourceKey: `measurement:${measurementId}` },
    });
  } catch (error) {
    // Hasil pengukuran tetap tersimpan walau notifikasi gagal.
    logger.error("notifikasi gagal dikirim", { measurementId, error: String(error) });
  }
}

/**
 * Tutup sesi: klaim (IN_PROGRESS → ANALYZING) secara atomik agar hanya satu
 * pemanggil (wristband, tombol Hentikan, atau sweeper) yang menjalankan AI,
 * lalu simpan hasil sebagai COMPLETED dan kirim notifikasi.
 * @returns {Promise<{ claimed: boolean, measurement: object | null }>}
 */
export async function finalizeMeasurement(pool, measurementId, finishedBy) {
  const claim = await pool.query(
    `UPDATE measurements SET status = 'ANALYZING', finished_by = $2, updated_at = now()
      WHERE id = $1 AND status = 'IN_PROGRESS' RETURNING *`,
    [measurementId, finishedBy],
  );
  const row = claim.rows[0];
  if (!row) return { claimed: false, measurement: await getMeasurement(pool, measurementId) };

  const { rows: ppg } = await pool.query(
    "SELECT raw_ppg_data FROM ppg_results WHERE measurement_id = $1",
    [measurementId],
  );
  const samples = Array.isArray(ppg[0]?.raw_ppg_data) ? ppg[0].raw_ppg_data : [];

  const ai = samples.length >= config.minSamples ? await callAi(samples) : null;
  const result = interpretAnalysis(samples.length, ai);

  await pool.query(
    `UPDATE measurements
        SET status = 'COMPLETED', completed_at = now(), updated_at = now(),
            result_class = $2, result_label = $3, confidence_level = $4, analysis = $5
      WHERE id = $1`,
    [measurementId, result.resultClass, result.resultLabel, result.confidenceLevel, JSON.stringify(result.analysis)],
  );
  logger.info("pengukuran selesai", {
    measurementId,
    finishedBy,
    samples: samples.length,
    resultClass: result.resultClass,
    resultLabel: result.resultLabel,
    confidence: result.confidenceLevel,
  });

  await notify(row.user_id, measurementId, result.notification);
  return { claimed: true, measurement: await getMeasurement(pool, measurementId) };
}

/** Tunggu sesi yang sedang dianalisis pemanggil lain sampai COMPLETED. */
export async function waitForCompletion(pool, measurementId, timeoutMs = 45_000) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    const { rows } = await pool.query("SELECT status FROM measurements WHERE id = $1", [measurementId]);
    if (!rows[0] || rows[0].status !== "ANALYZING") break;
    await new Promise((resolve) => setTimeout(resolve, 300));
  }
  return getMeasurement(pool, measurementId);
}
