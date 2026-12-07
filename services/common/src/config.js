/** Ambil env wajib; service gagal start bila kosong (lebih baik daripada jalan dengan rahasia kosong). */
export function requireEnv(name) {
  const value = process.env[name];
  if (value === undefined || value.trim() === "") {
    throw new Error(`Environment variable ${name} wajib diisi.`);
  }
  return value;
}

export function env(name, fallback) {
  const value = process.env[name];
  return value === undefined || value === "" ? fallback : value;
}
