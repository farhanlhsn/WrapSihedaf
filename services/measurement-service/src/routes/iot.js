import { timingSafeEqual } from "node:crypto";

import { Router } from "express";
import { z } from "zod";

import { AppError, ok, parse } from "@sihedaf/common";

import { config } from "../config.js";
import { finalizeMeasurement } from "../finalize.js";
import { activeMeasurementOfDevice, normalizeDeviceNumber } from "../repo.js";

const DeviceParam = z.object({
  deviceNumber: z
    .string()
    .transform(normalizeDeviceNumber)
    .pipe(z.string().regex(/^[A-Z0-9_-]{1,64}$/, "deviceNumber tidak valid")),
});

const SubmitSchema = z.object({
  rawPpgData: z.array(z.number().finite(), { error: "rawPpgData harus array angka" }).max(config.maxChunkSamples),
  isFinished: z.boolean().optional().default(false),
});

function deviceKeyGuard(req, _res, next) {
  if (!config.iotDeviceKey) return next();
  const got = Buffer.from(req.get("x-device-key") ?? "");
  const want = Buffer.from(config.iotDeviceKey);
  if (got.length !== want.length || !timingSafeEqual(got, want)) return next(AppError.unauthorized("Device key tidak valid."));
  next();
}

/**
 * Protokol wristband (HTTP polling), sesuai handbook IoT SiHEDAF:
 *  1. IDLE: GET  /device/:mac/poll   tiap 5 dtk → { hasTask, measurementId }
 *  2. MEASURING: POST /device/:mac/submit tiap 2 dtk { rawPpgData } → { status: "CONTINUE" | "STOP" }
 *  3. FINISH: POST /device/:mac/submit { rawPpgData: [], isFinished: true } → { status: "STOP", ... hasil }
 */
export function iotRoutes(pool) {
  const router = Router();
  router.use(deviceKeyGuard);

  router.get("/device/:deviceNumber/poll", async (req, res) => {
    const { deviceNumber } = parse(DeviceParam, req.params);
    const { rows } = await pool.query(
      `INSERT INTO devices (device_number, status, last_seen) VALUES ($1, 'ONLINE', now())
       ON CONFLICT (device_number) DO UPDATE SET status = 'ONLINE', last_seen = now(), updated_at = now()
       RETURNING *`,
      [deviceNumber],
    );
    const device = rows[0];
    const active = device.user_id ? await activeMeasurementOfDevice(pool, device.id) : null;
    return ok(res, active
      ? { hasTask: true, measurementId: active.id, samplingRate: config.samplingRate, maxDurationSec: config.maxRecordingSeconds }
      : { hasTask: false });
  });

  router.post("/device/:deviceNumber/submit", async (req, res) => {
    const { deviceNumber } = parse(DeviceParam, req.params);
    const { rawPpgData, isFinished } = parse(SubmitSchema, req.body, "Payload wristband tidak valid.");

    const { rows } = await pool.query(
      `UPDATE devices SET status = 'ONLINE', last_seen = now(), updated_at = now()
        WHERE device_number = $1 RETURNING *`,
      [deviceNumber],
    );
    const device = rows[0];
    if (!device) throw AppError.notFound("Perangkat belum terdaftar. Lakukan poll terlebih dahulu.");

    const active = await activeMeasurementOfDevice(pool, device.id);
    if (!active) return ok(res, { status: "STOP", message: "No active measurement, stop sensor." });

    if (rawPpgData.length > 0) {
      await pool.query(
        `INSERT INTO ppg_results (measurement_id, device_id, raw_ppg_data) VALUES ($1, $2, $3::jsonb)
         ON CONFLICT (measurement_id) DO UPDATE
           SET raw_ppg_data = ppg_results.raw_ppg_data || EXCLUDED.raw_ppg_data, updated_at = now()`,
        [active.id, device.id, JSON.stringify(rawPpgData)],
      );
    }

    const elapsedSec = (Date.now() - new Date(active.requested_at).getTime()) / 1000;
    const overtime = elapsedSec > config.maxRecordingSeconds + 10;
    if (!isFinished && !overtime) return ok(res, { status: "CONTINUE" });

    const { measurement } = await finalizeMeasurement(pool, active.id, "device");
    return ok(res, {
      status: "STOP",
      message: "Measurement completed",
      measurementId: active.id,
      resultClass: measurement?.resultClass ?? null,
      resultLabel: measurement?.resultLabel ?? null,
      afibDetected: measurement?.resultClass === 1 || measurement?.resultClass === 2,
      totalData: measurement?.ppgResult?.rawPpgData?.length ?? 0,
    });
  });

  return router;
}
