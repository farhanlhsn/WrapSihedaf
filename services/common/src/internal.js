import { timingSafeEqual } from "node:crypto";

import { requireEnv } from "./config.js";
import { AppError } from "./errors.js";
import { logger } from "./logger.js";

function sameSecret(a, b) {
  const x = Buffer.from(a);
  const y = Buffer.from(b);
  return x.length === y.length && timingSafeEqual(x, y);
}

/**
 * Endpoint `/internal/*` hanya untuk panggilan antar-service. Gateway tidak
 * meneruskan path ini, dan token bersama tetap diperiksa di sini.
 */
export function requireInternalToken() {
  const secret = requireEnv("INTERNAL_API_TOKEN");
  return (req, _res, next) => {
    const token = req.get("x-internal-token") ?? "";
    if (!sameSecret(token, secret)) return next(AppError.forbidden());
    next();
  };
}

/**
 * Panggilan HTTP ke service lain dengan token internal, timeout, dan retry
 * sederhana untuk kegagalan jaringan / 5xx.
 */
export async function internalFetch(url, { method = "GET", body, timeoutMs = 5000, retries = 2 } = {}) {
  const token = requireEnv("INTERNAL_API_TOKEN");
  let lastError;
  for (let attempt = 0; attempt <= retries; attempt += 1) {
    try {
      const response = await fetch(url, {
        method,
        headers: { "content-type": "application/json", "x-internal-token": token },
        body: body === undefined ? undefined : JSON.stringify(body),
        signal: AbortSignal.timeout(timeoutMs),
      });
      if (response.status < 500) return response;
      lastError = new Error(`HTTP ${response.status}`);
    } catch (error) {
      lastError = error;
    }
    if (attempt < retries) {
      await new Promise((resolve) => setTimeout(resolve, 300 * 2 ** attempt));
    }
  }
  logger.warn("internal call failed", { url, error: String(lastError) });
  throw lastError;
}
