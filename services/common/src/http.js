import express from "express";

import { failure } from "./envelope.js";
import { AppError } from "./errors.js";
import { logger } from "./logger.js";

/**
 * Aplikasi Express dengan pengaturan bersama: body JSON, log request,
 * `/health`, 404 dan error handler dengan envelope frontend.
 * @param {{ health?: () => Promise<Record<string, unknown>>, bodyLimit?: string }} [options]
 */
export function createApp({ health, bodyLimit = "1mb" } = {}) {
  const app = express();
  app.disable("x-powered-by");
  app.set("trust proxy", true);
  app.use(express.json({ limit: bodyLimit }));

  app.use((req, res, next) => {
    const started = process.hrtime.bigint();
    res.on("finish", () => {
      if (req.path === "/health") return;
      const ms = Number(process.hrtime.bigint() - started) / 1e6;
      logger.info("request", {
        method: req.method,
        path: req.originalUrl.split("?")[0],
        status: res.statusCode,
        ms: Math.round(ms * 10) / 10,
      });
    });
    next();
  });

  app.get("/health", async (_req, res) => {
    try {
      res.json({ status: "ok", ...(health ? await health() : {}) });
    } catch (error) {
      res.status(503).json({ status: "error", error: error.message });
    }
  });

  return app;
}

/** Pasang 404 + error handler (panggil setelah semua route), lalu listen. */
export function startServer(app, port, onShutdown = async () => {}) {
  app.use((req, res) => failure(res, 404, "Endpoint tidak ditemukan."));

  // eslint-disable-next-line no-unused-vars
  app.use((error, req, res, _next) => {
    if (error instanceof AppError) {
      return failure(res, error.status, error.message, error.fields);
    }
    if (error?.type === "entity.parse.failed") {
      return failure(res, 400, "Format JSON tidak valid.");
    }
    if (error?.type === "entity.too.large") {
      return failure(res, 413, "Data yang dikirim terlalu besar.");
    }
    logger.error("unhandled error", { path: req.originalUrl, error: error?.stack ?? String(error) });
    return failure(res, 500, "Terjadi kesalahan pada server.");
  });

  const server = app.listen(port, () => logger.info("listening", { port }));

  const shutdown = (signal) => {
    logger.info("shutting down", { signal });
    server.close(async () => {
      await onShutdown().catch(() => {});
      process.exit(0);
    });
    setTimeout(() => process.exit(1), 10_000).unref();
  };
  process.on("SIGTERM", () => shutdown("SIGTERM"));
  process.on("SIGINT", () => shutdown("SIGINT"));
  return server;
}
