const LEVELS = { debug: 10, info: 20, warn: 30, error: 40 };
const threshold = LEVELS[(process.env.LOG_LEVEL ?? "info").toLowerCase()] ?? LEVELS.info;
const service = process.env.SERVICE_NAME ?? "service";

function write(level, message, fields) {
  if (LEVELS[level] < threshold) return;
  const line = { time: new Date().toISOString(), level, service, msg: message, ...fields };
  const out = level === "error" || level === "warn" ? process.stderr : process.stdout;
  out.write(`${JSON.stringify(line)}\n`);
}

/** Log JSON satu baris per kejadian (mudah dibaca `docker compose logs`). */
export const logger = {
  debug: (msg, fields) => write("debug", msg, fields),
  info: (msg, fields) => write("info", msg, fields),
  warn: (msg, fields) => write("warn", msg, fields),
  error: (msg, fields) => write("error", msg, fields),
};
