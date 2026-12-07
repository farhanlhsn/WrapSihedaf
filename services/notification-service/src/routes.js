import { Router } from "express";
import { z } from "zod";

import { AppError, ok, parse, requireAuth, requireInternalToken } from "@sihedaf/common";

export function toNotification(row) {
  return {
    id: row.id,
    userId: row.user_id,
    title: row.title,
    message: row.message,
    type: row.type,
    isRead: row.is_read,
    createdAt: row.created_at,
    updatedAt: row.updated_at,
  };
}

const CreateSchema = z.object({
  userId: z.number().int().positive(),
  title: z.string().trim().min(1).max(200),
  message: z.string().trim().min(1).max(2000),
  type: z.enum(["AF_DETECTED", "SYSTEM_INFO"]).default("SYSTEM_INFO"),
  sourceKey: z.string().trim().min(1).max(200).optional(),
});

const ListQuery = z.object({
  limit: z.coerce.number().int().min(1).max(200).default(100),
});

/** API publik (lewat gateway): /api/v1/notification */
export function notificationRoutes(pool) {
  const router = Router();
  router.use(requireAuth());

  router.get("/", async (req, res) => {
    const { limit } = parse(ListQuery, req.query);
    const { rows } = await pool.query(
      "SELECT * FROM notifications WHERE user_id = $1 ORDER BY created_at DESC, id DESC LIMIT $2",
      [req.user.id, limit],
    );
    return ok(res, rows.map(toNotification));
  });

  router.patch("/read-all", async (req, res) => {
    const { rowCount } = await pool.query(
      "UPDATE notifications SET is_read = true, updated_at = now() WHERE user_id = $1 AND NOT is_read",
      [req.user.id],
    );
    return ok(res, { updated: rowCount });
  });

  router.patch("/:id/read", async (req, res) => {
    if (!/^\d+$/.test(req.params.id)) throw AppError.notFound("Notifikasi tidak ditemukan.");
    const { rows } = await pool.query(
      `UPDATE notifications SET is_read = true, updated_at = now()
        WHERE id = $1 AND user_id = $2 RETURNING *`,
      [Number(req.params.id), req.user.id],
    );
    if (!rows[0]) throw AppError.notFound("Notifikasi tidak ditemukan.");
    return ok(res, toNotification(rows[0]));
  });

  return router;
}

/** API internal (tidak lewat gateway): dipanggil measurement-service. */
export function internalRoutes(pool) {
  const router = Router();
  router.use(requireInternalToken());

  router.post("/notifications", async (req, res) => {
    const input = parse(CreateSchema, req.body);
    const { rows } = await pool.query(
      `INSERT INTO notifications (user_id, title, message, type, source_key)
       VALUES ($1, $2, $3, $4, $5)
       ON CONFLICT (source_key) DO UPDATE SET source_key = EXCLUDED.source_key
       RETURNING *`,
      [input.userId, input.title, input.message, input.type, input.sourceKey ?? null],
    );
    return ok(res, toNotification(rows[0]));
  });

  return router;
}
