import { AppError } from "./errors.js";

/**
 * Validasi dengan zod. Gagal → 400 dengan `errors.fields` per field
 * (format sama dengan `flatten().fieldErrors` di frontend).
 * @template T
 * @param {import("zod").ZodType<T>} schema
 * @param {unknown} input
 * @param {string} [message]
 * @returns {T}
 */
export function parse(schema, input, message = "Periksa kembali data yang dikirim.") {
  const result = schema.safeParse(input ?? {});
  if (result.success) return result.data;

  /** @type {Record<string, string[]>} */
  const fields = {};
  for (const issue of result.error.issues) {
    const key = issue.path.length ? String(issue.path[0]) : "_";
    (fields[key] ??= []).push(issue.message);
  }
  throw AppError.badRequest(message, fields);
}
