import assert from "node:assert/strict";
import test from "node:test";

import { interpretAnalysis, publicAnalysis } from "../src/analysis.js";
import { normalizeDeviceNumber } from "../src/repo.js";
import { completedRange } from "../src/routes/measurement.js";

// Salinan aturan classifyResult frontend (frontend/src/components/dashboard/ResultKind.ts),
// supaya kontrak hasil diuji dari sisi backend juga.
function classify(m, samples) {
  const label = (m.resultLabel ?? "").trim().toLowerCase();
  if (label === "not enough data") return "short";
  if (m.resultClass === 1) return "af";
  if (m.resultClass === 2) return "flutter";
  if (m.resultClass === 0) return m.confidenceLevel > 0 ? "normal" : samples < 150 ? "short" : "unavailable";
  return "pending";
}

const aiOk = (classId, name, confidence) => ({
  ok: true,
  body: { status: "ok", class_id: classId, class_name: name, confidence, probabilities: {}, model: { version: "3.1" } },
});

test("AFIB uses the probability of AFIB and raises an AF_DETECTED notification", () => {
  const r = interpretAnalysis(9000, aiOk(1, "AFIB (Atrial Fibrillation)", 0.93));
  assert.equal(r.resultClass, 1);
  assert.equal(r.confidenceLevel, 0.93);
  assert.equal(r.notification.type, "AF_DETECTED");
  assert.equal(classify(r, 9000), "af");
});

test("AFL maps to flutter, Normal to normal", () => {
  assert.equal(classify(interpretAnalysis(9000, aiOk(2, "AFL (Atrial Flutter)", 0.7)), 9000), "flutter");
  const normal = interpretAnalysis(9000, aiOk(0, "Normal", 0.88));
  assert.equal(classify(normal, 9000), "normal");
  assert.equal(normal.notification.type, "SYSTEM_INFO");
});

test("fewer than 150 samples is 'Not Enough Data' and the AI is not called", () => {
  const r = interpretAnalysis(80, null);
  assert.equal(r.resultLabel, "Not Enough Data");
  assert.equal(classify(r, 80), "short");
  assert.equal(classify(interpretAnalysis(0, null), 0), "short");
});

test("unreadable signal and AI errors never read as a normal rhythm", () => {
  const unreadable = interpretAnalysis(9000, { ok: true, body: { status: "tidak_terbaca", reason: "x" } });
  assert.equal(classify(unreadable, 9000), "unavailable");
  assert.notEqual(unreadable.notification.title, "Pengukuran Selesai");

  const failed = interpretAnalysis(9000, { ok: false, error: "timeout" });
  assert.equal(classify(failed, 9000), "unavailable");
  assert.match(failed.notification.title, /AI/);
});

test("publicAnalysis keeps the summary and drops per-window data", () => {
  const out = publicAnalysis({
    status: "ok", signal_type: "ppg", heart_rate_bpm: 71.2, n_windows: 35, n_windows_valid: 34,
    windows: [{}], warnings: [], model: { version: "3.1", weights_sha256: "abc" },
  });
  assert.equal(out.heartRateBpm, 71.2);
  assert.equal(out.windows, undefined);
  assert.deepEqual(out.model, { version: "3.1", weightsSha256: "abc" });
  assert.equal(publicAnalysis(null), null);
});

test("history date filter uses UTC days on completedAt", () => {
  assert.deepEqual(completedRange({ startDate: "2026-11-01", endDate: "2026-11-03" }), [
    "2026-11-01T00:00:00.000Z",
    "2026-11-03T23:59:59.999Z",
  ]);
  assert.deepEqual(completedRange({ startDate: "2026-11-01" }), ["2026-11-01T00:00:00.000Z", "2026-11-01T23:59:59.999Z"]);
  assert.deepEqual(completedRange({ endDate: "2026-11-03" }), [null, "2026-11-03T23:59:59.999Z"]);
  assert.equal(completedRange({}), null);
});

test("device numbers are upper-cased and lose MAC colons", () => {
  assert.equal(normalizeDeviceNumber(" a1:b2:c3:d4:e5:f6 "), "A1B2C3D4E5F6");
  assert.equal(normalizeDeviceNumber("sim-001"), "SIM-001");
});
