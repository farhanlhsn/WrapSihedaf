/**
 * Error yang sengaja dilempar service. Pesan tampil ke pengguna (lewat FE),
 * jadi tulis dalam Bahasa Indonesia dan sebutkan langkah berikutnya.
 */
export class AppError extends Error {
  /**
   * @param {number} status
   * @param {string} message
   * @param {Record<string, string[]>} [fields]
   */
  constructor(status, message, fields) {
    super(message);
    this.name = "AppError";
    this.status = status;
    this.fields = fields;
  }

  static badRequest(message, fields) {
    return new AppError(400, message, fields);
  }

  static unauthorized(message = "Sesi tidak valid atau sudah berakhir.") {
    return new AppError(401, message);
  }

  static forbidden(message = "Akses ditolak.") {
    return new AppError(403, message);
  }

  static notFound(message = "Data tidak ditemukan.") {
    return new AppError(404, message);
  }

  static conflict(message) {
    return new AppError(409, message);
  }

  static tooManyRequests(message) {
    return new AppError(429, message);
  }
}
