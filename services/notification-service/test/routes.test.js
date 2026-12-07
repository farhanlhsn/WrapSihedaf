import assert from "node:assert/strict";
import test from "node:test";

import { toNotification } from "../src/routes.js";

test("notification rows use the camelCase shape the dashboard reads", () => {
  const createdAt = new Date("2026-11-23T01:00:00Z");
  assert.deepEqual(
    toNotification({
      id: 7, user_id: 3, title: "Pengukuran Selesai", message: "ok", type: "SYSTEM_INFO",
      is_read: false, created_at: createdAt, updated_at: createdAt, source_key: "measurement:1",
    }),
    { id: 7, userId: 3, title: "Pengukuran Selesai", message: "ok", type: "SYSTEM_INFO", isRead: false, createdAt, updatedAt: createdAt },
  );
});
