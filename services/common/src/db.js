import { readdir, readFile } from "node:fs/promises";
import path from "node:path";

import pg from "pg";

import { requireEnv } from "./config.js";
import { logger } from "./logger.js";

// BIGINT/COUNT(*) sebagai number (nilai di sini jauh di bawah 2^53).
pg.types.setTypeParser(pg.types.builtins.INT8, (value) => Number(value));
pg.types.setTypeParser(pg.types.builtins.NUMERIC, (value) => Number(value));

export function createPool() {
  const pool = new pg.Pool({
    connectionString: requireEnv("DATABASE_URL"),
    max: Number(process.env.DB_POOL_MAX ?? 10),
    idleTimeoutMillis: 30_000,
  });
  pool.on("error", (error) => logger.error("postgres pool error", { error: error.message }));
  return pool;
}

/** Jalankan fungsi di dalam satu transaksi. */
export async function withTransaction(pool, fn) {
  const client = await pool.connect();
  try {
    await client.query("BEGIN");
    const result = await fn(client);
    await client.query("COMMIT");
    return result;
  } catch (error) {
    await client.query("ROLLBACK").catch(() => {});
    throw error;
  } finally {
    client.release();
  }
}

async function waitForDatabase(pool, attempts = 30) {
  for (let i = 1; i <= attempts; i += 1) {
    try {
      await pool.query("SELECT 1");
      return;
    } catch (error) {
      if (i === attempts) throw error;
      logger.info("menunggu database", { attempt: i, error: error.message });
      await new Promise((resolve) => setTimeout(resolve, 2000));
    }
  }
}

/**
 * Migrasi SQL berurutan (`migrations/NNN_nama.sql`). Satu advisory lock
 * mencegah dua replika menjalankan migrasi bersamaan.
 */
export async function migrate(pool, dir) {
  await waitForDatabase(pool);
  const client = await pool.connect();
  try {
    await client.query("SELECT pg_advisory_lock(727274)");
    await client.query(`CREATE TABLE IF NOT EXISTS schema_migrations (
      name TEXT PRIMARY KEY,
      applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
    )`);
    const done = new Set((await client.query("SELECT name FROM schema_migrations")).rows.map((r) => r.name));
    const files = (await readdir(dir)).filter((f) => f.endsWith(".sql")).sort();
    for (const file of files) {
      if (done.has(file)) continue;
      const sql = await readFile(path.join(dir, file), "utf8");
      await client.query("BEGIN");
      try {
        await client.query(sql);
        await client.query("INSERT INTO schema_migrations (name) VALUES ($1)", [file]);
        await client.query("COMMIT");
        logger.info("migrasi diterapkan", { file });
      } catch (error) {
        await client.query("ROLLBACK");
        throw new Error(`Migrasi ${file} gagal: ${error.message}`);
      }
    }
  } finally {
    await client.query("SELECT pg_advisory_unlock(727274)").catch(() => {});
    client.release();
  }
}
