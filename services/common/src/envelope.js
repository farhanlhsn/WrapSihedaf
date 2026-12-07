/**
 * Bentuk respons yang dibaca frontend SiHEDAF:
 *   { code, status, recordsTotal, data, errors }
 * Jawaban sukses selalu `code: 200` (frontend memeriksa `code === 200`).
 * Jawaban gagal: `errors: { message, fields? }`, `data: null`.
 */
const STATUS_TEXT = {
  200: "OK",
  400: "BAD_REQUEST",
  401: "UNAUTHORIZED",
  403: "FORBIDDEN",
  404: "NOT_FOUND",
  409: "CONFLICT",
  413: "PAYLOAD_TOO_LARGE",
  422: "UNPROCESSABLE_ENTITY",
  429: "TOO_MANY_REQUESTS",
  500: "INTERNAL_SERVER_ERROR",
  502: "BAD_GATEWAY",
  503: "SERVICE_UNAVAILABLE",
};

export function statusText(code) {
  return STATUS_TEXT[code] ?? "ERROR";
}

function countRecords(data) {
  if (Array.isArray(data)) return data.length;
  return data === null || data === undefined ? 0 : 1;
}

export function ok(res, data, recordsTotal = countRecords(data)) {
  return res.status(200).json({
    code: 200,
    status: "OK",
    recordsTotal,
    data: data ?? null,
    errors: null,
  });
}

export function failure(res, code, message, fields) {
  return res.status(code).json({
    code,
    status: statusText(code),
    recordsTotal: 0,
    data: null,
    message,
    errors: fields ? { message, fields } : { message },
  });
}
