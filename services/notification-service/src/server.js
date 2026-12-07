import path from "node:path";
import { fileURLToPath } from "node:url";

import { createApp, createPool, env, migrate, startServer } from "@sihedaf/common";

import { internalRoutes, notificationRoutes } from "./routes.js";

const here = path.dirname(fileURLToPath(import.meta.url));
const pool = createPool();
await migrate(pool, path.join(here, "..", "migrations"));

const app = createApp({ health: async () => (await pool.query("SELECT 1"), { db: "ok" }) });
app.use("/api/v1/notification", notificationRoutes(pool));
app.use("/internal", internalRoutes(pool));

startServer(app, Number(env("PORT", "4003")), () => pool.end());
