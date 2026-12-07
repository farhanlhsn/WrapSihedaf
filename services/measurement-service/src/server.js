import path from "node:path";
import { fileURLToPath } from "node:url";

import { createApp, createPool, migrate, startServer } from "@sihedaf/common";

import { config } from "./config.js";
import { startJobs } from "./jobs.js";
import { iotRoutes } from "./routes/iot.js";
import { measurementRoutes } from "./routes/measurement.js";

const here = path.dirname(fileURLToPath(import.meta.url));
const pool = createPool();
await migrate(pool, path.join(here, "..", "migrations"));

// Riwayat dan sinyal membawa data PPG mentah: batas body lebih longgar.
const app = createApp({
  bodyLimit: "5mb",
  health: async () => (await pool.query("SELECT 1"), { db: "ok" }),
});
app.use("/api/v1/measurement", measurementRoutes(pool));
app.use("/api/v1/iot", iotRoutes(pool));

const stopJobs = startJobs(pool);
startServer(app, config.port, async () => {
  stopJobs();
  await pool.end();
});
