import { logger } from "@sihedaf/common";

import { config } from "./config.js";
import { finalizeMeasurement } from "./finalize.js";

/**
 * Pekerjaan latar (aman dijalankan beberapa replika: setiap langkah atomik).
 * - Wristband tanpa kabar > DEVICE_OFFLINE_SECONDS → OFFLINE (kecuali sedang merekam).
 * - Sesi ANALYZING yang macet (proses mati saat analisis) → kembali IN_PROGRESS.
 * - Sesi IN_PROGRESS melewati MEASUREMENT_TIMEOUT_SECONDS → diselesaikan server dengan data yang ada.
 */
export async function runJobsOnce(pool) {
  const offline = await pool.query(
    `UPDATE devices d SET status = 'OFFLINE', updated_at = now()
      WHERE d.status = 'ONLINE' AND d.last_seen < now() - make_interval(secs => $1)
        AND NOT EXISTS (SELECT 1 FROM measurements m WHERE m.device_id = d.id AND m.status IN ('IN_PROGRESS', 'ANALYZING'))`,
    [config.deviceOfflineSeconds],
  );
  if (offline.rowCount) logger.info("wristband ditandai offline", { count: offline.rowCount });

  const stuck = await pool.query(
    `UPDATE measurements SET status = 'IN_PROGRESS', updated_at = now()
      WHERE status = 'ANALYZING' AND updated_at < now() - interval '2 minutes'`,
  );
  if (stuck.rowCount) logger.warn("sesi ANALYZING macet dikembalikan", { count: stuck.rowCount });

  const { rows: expired } = await pool.query(
    `SELECT id FROM measurements
      WHERE status = 'IN_PROGRESS' AND requested_at < now() - make_interval(secs => $1)`,
    [config.measurementTimeoutSeconds],
  );
  for (const { id } of expired) {
    logger.warn("sesi melewati batas waktu, diselesaikan server", { measurementId: id });
    await finalizeMeasurement(pool, id, "timeout");
  }
}

export function startJobs(pool) {
  let running = false;
  const timer = setInterval(async () => {
    if (running) return;
    running = true;
    try {
      await runJobsOnce(pool);
    } catch (error) {
      logger.error("job gagal", { error: error.message });
    } finally {
      running = false;
    }
  }, config.jobIntervalMs);
  timer.unref();
  return () => clearInterval(timer);
}
