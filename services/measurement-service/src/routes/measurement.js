import { Router } from "express";
import { z } from "zod";

import { AppError, ok, parse, requireAuth, withTransaction } from "@sihedaf/common";

import { config } from "../config.js";
import { finalizeMeasurement, waitForCompletion } from "../finalize.js";
import {
  activeMeasurementOfDevice,
  deviceOfUser,
  getMeasurement,
  MEASUREMENT_SELECT,
  normalizeDeviceNumber,
  toDevice,
  toMeasurement,
} from "../repo.js";

const BindSchema = z.object({
  deviceNumber: z
    .string({ error: "Device ID wajib diisi." })
    .trim()
    .min(1, "Device ID wajib diisi.")
    .max(64, "Device ID maksimal 64 karakter.")
    .regex(/^[A-Za-z0-9_:-]+$/, "Device ID hanya boleh berisi huruf, angka, strip, atau underscore.")
    .transform(normalizeDeviceNumber),
});

const day = z.string().regex(/^\d{4}-\d{2}-\d{2}$/, "Format tanggal YYYY-MM-DD.").refine((v) => !Number.isNaN(Date.parse(`${v}T00:00:00Z`)), "Tanggal tidak valid.");

const HistoryQuery = z.object({
  page: z.coerce.number().int().min(1).default(1),
  limit: z.coerce.number().int().min(1).max(100).default(10),
  startDate: day.optional(),
  endDate: day.optional(),
});

const SignalsQuery = z.object({
  minutes: z.coerce.number().int().min(1).max(1440).default(12),
});

/** Filter tanggal memakai hari UTC atas completedAt (kontrak yang dijelaskan di halaman Riwayat FE). */
export function completedRange({ startDate, endDate }) {
  if (startDate && endDate) return [`${startDate}T00:00:00.000Z`, `${endDate}T23:59:59.999Z`];
  if (startDate) return [`${startDate}T00:00:00.000Z`, `${startDate}T23:59:59.999Z`];
  if (endDate) return [null, `${endDate}T23:59:59.999Z`];
  return null;
}

export function measurementRoutes(pool) {
  const router = Router();
  router.use(requireAuth());

  router.post("/bind", async (req, res) => {
    const { deviceNumber } = parse(BindSchema, req.body, "Periksa kembali ID perangkat.");
    const userId = req.user.id;

    await withTransaction(pool, async (db) => {
      const { rows } = await db.query("SELECT * FROM devices WHERE device_number = $1 FOR UPDATE", [deviceNumber]);
      const device = rows[0];
      if (!device) {
        throw AppError.badRequest(
          "Perangkat belum pernah tersambung ke server. Nyalakan wristband, pastikan terhubung ke internet, tunggu sekitar 10 detik, lalu coba lagi.",
        );
      }
      if (device.user_id === userId) return;
      if (device.status !== "ONLINE") {
        throw AppError.badRequest("Perangkat sedang offline. Nyalakan wristband dan pastikan terhubung ke internet, lalu coba lagi.");
      }
      if (device.user_id !== null && !config.allowDeviceTakeover) {
        throw AppError.conflict("Perangkat sudah terhubung dengan akun lain.");
      }
      if (await activeMeasurementOfDevice(db, device.id, ["IN_PROGRESS", "ANALYZING"])) {
        throw AppError.badRequest("Perangkat sedang dipakai merekam. Tunggu hingga rekaman selesai, lalu coba lagi.");
      }
      // Satu akun satu wristband: lepas wristband lama milik akun ini.
      await db.query("UPDATE devices SET user_id = NULL, bound_at = NULL, updated_at = now() WHERE user_id = $1", [userId]);
      await db.query(
        "UPDATE devices SET user_id = $1, bound_at = now(), updated_at = now() WHERE id = $2",
        [userId, device.id],
      );
    });
    return ok(res, { message: "Perangkat berhasil terhubung ke akunmu." });
  });

  router.get("/my-device", async (req, res) => {
    return ok(res, toDevice(await deviceOfUser(pool, req.user.id)));
  });

  router.post("/start", async (req, res) => {
    const device = await deviceOfUser(pool, req.user.id);
    if (!device) throw AppError.badRequest("Belum ada wristband yang terhubung ke akunmu.");

    const staleBefore = Date.now() - config.deviceStaleSeconds * 1000;
    if (device.status !== "ONLINE" || !device.last_seen || new Date(device.last_seen).getTime() < staleBefore) {
      throw AppError.badRequest(
        "Wristband sedang offline atau koneksinya tidak stabil. Pastikan wristband menyala dan terhubung ke internet.",
      );
    }

    let row;
    try {
      ({ rows: [row] } = await pool.query(
        `INSERT INTO measurements (user_id, device_id, status) VALUES ($1, $2, 'IN_PROGRESS') RETURNING *`,
        [req.user.id, device.id],
      ));
    } catch (error) {
      if (error.code === "23505") throw AppError.badRequest("Wristband masih merekam atau menganalisis sesi lain.");
      throw error;
    }
    return ok(res, toMeasurement(row, { withData: false }));
  });

  router.post("/stop", async (req, res) => {
    const device = await deviceOfUser(pool, req.user.id);
    if (!device) throw AppError.badRequest("Belum ada wristband yang terhubung ke akunmu.");

    const { rows } = await pool.query(
      `SELECT * FROM measurements WHERE device_id = $1 AND user_id = $2 AND status IN ('IN_PROGRESS', 'ANALYZING')
        ORDER BY requested_at DESC LIMIT 1`,
      [device.id, req.user.id],
    );
    const active = rows[0];
    if (!active) throw AppError.badRequest("Tidak ada sesi pengukuran yang sedang berjalan.");

    let measurement;
    if (active.status === "IN_PROGRESS") {
      ({ measurement } = await finalizeMeasurement(pool, active.id, "user"));
      if (measurement?.status === "ANALYZING") measurement = await waitForCompletion(pool, active.id);
    } else {
      // Wristband baru saja menutup sesi ini sendiri: tunggu hasilnya.
      measurement = await waitForCompletion(pool, active.id);
    }

    return ok(res, {
      message: "Pengukuran dihentikan. Data sudah disimpan dan dianalisis.",
      resultClass: measurement?.resultClass ?? null,
      resultLabel: measurement?.resultLabel ?? null,
      confidenceLevel: measurement?.confidenceLevel ?? null,
      totalDataSaved: measurement?.ppgResult?.rawPpgData?.length ?? 0,
      measurement,
    });
  });

  router.get("/history", async (req, res) => {
    const query = parse(HistoryQuery, req.query, "Parameter riwayat tidak valid.");
    const params = [req.user.id];
    let where = "m.user_id = $1";
    const range = completedRange(query);
    if (range) {
      if (range[0]) {
        params.push(range[0]);
        where += ` AND m.completed_at >= $${params.length}`;
      }
      params.push(range[1]);
      where += ` AND m.completed_at <= $${params.length}`;
    }

    const [{ rows: countRows }, { rows: summaryRows }, { rows }] = await Promise.all([
      pool.query(`SELECT count(*) AS n FROM measurements m WHERE ${where}`, params),
      // Ringkasan sepanjang waktu (tidak ikut filter), seperti yang dijelaskan halaman Riwayat.
      pool.query(
        `SELECT count(*) AS total,
                count(*) FILTER (WHERE result_class = 1) AS afib,
                count(*) FILTER (WHERE result_class = 2) AS afl,
                count(*) FILTER (WHERE result_class = 0 AND confidence_level > 0) AS normal
           FROM measurements WHERE user_id = $1 AND status = 'COMPLETED'`,
        [req.user.id],
      ),
      pool.query(
        `${MEASUREMENT_SELECT} WHERE ${where}
          ORDER BY m.requested_at DESC, m.id DESC
          LIMIT $${params.length + 1} OFFSET $${params.length + 2}`,
        [...params, query.limit, (query.page - 1) * query.limit],
      ),
    ]);

    const totalFiltered = countRows[0].n;
    const s = summaryRows[0];
    return ok(
      res,
      {
        summary: { totalData: s.total, totalAfib: s.afib, totalNormal: s.normal, totalAfl: s.afl },
        metadata: {
          totalFiltered,
          currentPage: query.page,
          totalPages: Math.max(1, Math.ceil(totalFiltered / query.limit)),
          limit: query.limit,
        },
        data: rows.map((row) => toMeasurement(row)),
      },
      totalFiltered,
    );
  });

  router.get("/latest", async (req, res) => {
    const { rows } = await pool.query(
      `${MEASUREMENT_SELECT} WHERE m.user_id = $1 AND m.status = 'COMPLETED'
        ORDER BY m.completed_at DESC, m.id DESC LIMIT 1`,
      [req.user.id],
    );
    return ok(res, rows[0] ? toMeasurement(rows[0]) : null);
  });

  router.get("/signals", async (req, res) => {
    const { minutes } = parse(SignalsQuery, req.query, "Parameter rentang tidak valid.");
    const { rows } = await pool.query(
      `SELECT p.raw_ppg_data FROM measurements m
         JOIN ppg_results p ON p.measurement_id = m.id
        WHERE m.user_id = $1 AND m.status = 'COMPLETED'
          AND m.completed_at >= now() - make_interval(mins => $2)
        ORDER BY m.completed_at ASC, m.id ASC`,
      [req.user.id, minutes],
    );
    const rawPpgData = rows.flatMap((r) => (Array.isArray(r.raw_ppg_data) ? r.raw_ppg_data : []));
    return ok(res, {
      timeframe_minutes: minutes,
      sessions_found: rows.length,
      total_points: rawPpgData.length,
      sampling_rate: config.samplingRate,
      rawPpgData,
    });
  });

  router.get("/:id", async (req, res) => {
    if (!/^\d+$/.test(req.params.id)) throw AppError.notFound("Pengukuran tidak ditemukan.");
    const measurement = await getMeasurement(pool, Number(req.params.id));
    if (!measurement || measurement.userId !== req.user.id) throw AppError.notFound("Pengukuran tidak ditemukan.");
    return ok(res, measurement);
  });

  return router;
}
