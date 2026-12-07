import { publicAnalysis } from "./analysis.js";

export function toDevice(row) {
  if (!row) return null;
  return {
    id: row.id,
    deviceNumber: row.device_number,
    status: row.status,
    lastSeen: row.last_seen,
    boundAt: row.bound_at ?? null,
    createdAt: row.created_at,
    updatedAt: row.updated_at,
  };
}

/** Baris measurement (+ ppg_results dan devices opsional, prefiks p_ dan d_) → bentuk API. */
export function toMeasurement(row, { withData = true } = {}) {
  const measurement = {
    id: row.id,
    userId: row.user_id,
    deviceId: row.device_id,
    status: row.status,
    requestedAt: row.requested_at,
    completedAt: row.completed_at,
    finishedBy: row.finished_by,
    resultClass: row.result_class,
    resultLabel: row.result_label,
    confidenceLevel: row.confidence_level,
    analysis: publicAnalysis(row.analysis),
    createdAt: row.created_at,
    updatedAt: row.updated_at,
  };
  if (withData) {
    measurement.ppgResult = row.p_id
      ? {
          id: row.p_id,
          measurementId: row.id,
          deviceId: row.device_id,
          rawPpgData: row.p_raw_ppg_data ?? [],
          measuredAt: row.p_measured_at,
          createdAt: row.p_created_at,
          updatedAt: row.p_updated_at,
        }
      : null;
    measurement.device = row.d_id
      ? { id: row.d_id, deviceNumber: row.d_device_number, status: row.d_status, lastSeen: row.d_last_seen }
      : null;
  }
  return measurement;
}

export const MEASUREMENT_SELECT = `
  SELECT m.*,
         p.id AS p_id, p.raw_ppg_data AS p_raw_ppg_data, p.measured_at AS p_measured_at,
         p.created_at AS p_created_at, p.updated_at AS p_updated_at,
         d.id AS d_id, d.device_number AS d_device_number, d.status AS d_status, d.last_seen AS d_last_seen
    FROM measurements m
    LEFT JOIN ppg_results p ON p.measurement_id = m.id
    LEFT JOIN devices d ON d.id = m.device_id`;

export async function getMeasurement(db, id) {
  const { rows } = await db.query(`${MEASUREMENT_SELECT} WHERE m.id = $1`, [id]);
  return rows[0] ? toMeasurement(rows[0]) : null;
}

export async function deviceOfUser(db, userId) {
  const { rows } = await db.query("SELECT * FROM devices WHERE user_id = $1", [userId]);
  return rows[0] ?? null;
}

export async function activeMeasurementOfDevice(db, deviceId, statuses = ["IN_PROGRESS"]) {
  const { rows } = await db.query(
    `SELECT * FROM measurements WHERE device_id = $1 AND status = ANY($2::text[])
      ORDER BY requested_at DESC LIMIT 1`,
    [deviceId, statuses],
  );
  return rows[0] ?? null;
}

export function normalizeDeviceNumber(value) {
  return String(value ?? "").trim().replace(/:/g, "").toUpperCase();
}
