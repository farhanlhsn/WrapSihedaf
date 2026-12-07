import jwt from "jsonwebtoken";

import { requireEnv } from "./config.js";
import { AppError } from "./errors.js";

const ISSUER = "sihedaf-auth";

/**
 * @param {{ id: number, email: string }} user
 * @param {"access" | "refresh"} type
 * @param {string} secret
 * @param {string | number} expiresIn
 * @param {Record<string, unknown>} [extra] klaim tambahan (mis. `ver` untuk refresh token)
 */
export function signToken(user, type, secret, expiresIn, extra = {}) {
  return jwt.sign({ ...extra, email: user.email, type }, secret, {
    subject: String(user.id),
    issuer: ISSUER,
    expiresIn,
    algorithm: "HS256",
  });
}

/** @returns {{ id: number, email: string, ver?: number }} */
export function verifyToken(token, type, secret) {
  let payload;
  try {
    payload = jwt.verify(token, secret, { issuer: ISSUER, algorithms: ["HS256"] });
  } catch {
    throw AppError.unauthorized();
  }
  const id = Number(payload.sub);
  if (payload.type !== type || !Number.isInteger(id) || id <= 0) {
    throw AppError.unauthorized();
  }
  return { id, email: payload.email, ver: payload.ver };
}

/**
 * Middleware: `Authorization: Bearer <access token>` → `req.user`.
 * Token kosong/tidak valid/kedaluwarsa → 401 (frontend lalu me-refresh token).
 */
export function requireAuth() {
  const secret = requireEnv("JWT_SECRET");
  return (req, _res, next) => {
    const header = req.get("authorization") ?? "";
    const match = /^Bearer\s+(.+)$/i.exec(header);
    if (!match) return next(AppError.unauthorized());
    try {
      req.user = verifyToken(match[1].trim(), "access", secret);
      next();
    } catch (error) {
      next(error);
    }
  };
}
