import { createHash, randomBytes } from "node:crypto";

import bcrypt from "bcryptjs";
import { Router } from "express";

import { AppError, env, logger, ok, parse, requireAuth, requireEnv, signToken, verifyToken } from "@sihedaf/common";

import { sendResetEmail } from "./mailer.js";
import {
  LoginSchema,
  RefreshSchema,
  RegisterSchema,
  ResetEmailSchema,
  ResetPasswordSchema,
  UpdatePasswordSchema,
  UpdateProfileSchema,
} from "./schemas.js";

const BCRYPT_ROUNDS = 10;
// Hash dummy agar login dengan email tak terdaftar butuh waktu yang sama.
const DUMMY_HASH = bcrypt.hashSync("dummy-password-for-timing", BCRYPT_ROUNDS);
const RESET_TTL_MINUTES = Number(env("RESET_TOKEN_TTL_MINUTES", "30"));
const RESET_COOLDOWN_SECONDS = Number(env("RESET_EMAIL_COOLDOWN_SECONDS", "60"));
const INVALID_RESET = "Tautan reset kata sandi tidak valid atau sudah kedaluwarsa.";

const sha256 = (value) => createHash("sha256").update(value).digest("hex");

function publicUser(row) {
  return { id: row.id, fullname: row.fullname, email: row.email, profileImage: row.profile_image ?? null };
}

/** @param {import("pg").Pool} pool */
export function authRoutes(pool) {
  const accessSecret = requireEnv("JWT_SECRET");
  const refreshSecret = requireEnv("JWT_REFRESH_SECRET");
  const accessTtl = env("ACCESS_TOKEN_TTL", "1h");
  const refreshTtl = env("REFRESH_TOKEN_TTL", "30d");
  const frontendUrl = env("FRONTEND_URL", "http://localhost:3000").replace(/\/+$/, "");
  const router = Router();
  const auth = requireAuth();

  const issueAccess = (user) => signToken(user, "access", accessSecret, accessTtl);
  const issueRefresh = (user) => signToken(user, "refresh", refreshSecret, refreshTtl, { ver: user.token_version });

  async function findUser(id) {
    const { rows } = await pool.query("SELECT * FROM users WHERE id = $1", [id]);
    if (!rows[0]) throw AppError.unauthorized();
    return rows[0];
  }

  async function findValidResetToken(token) {
    if (!token || token.length > 2048) return null;
    const { rows } = await pool.query(
      `SELECT t.id, t.user_id FROM password_reset_tokens t
        WHERE t.token_hash = $1 AND t.used_at IS NULL AND t.expires_at > now()`,
      [sha256(token)],
    );
    return rows[0] ?? null;
  }

  router.post("/register", async (req, res) => {
    const input = parse(RegisterSchema, req.body, "Periksa kembali data pendaftaran.");
    const hash = await bcrypt.hash(input.password, BCRYPT_ROUNDS);
    const { rows } = await pool.query(
      `INSERT INTO users (fullname, email, password_hash) VALUES ($1, $2, $3)
       ON CONFLICT (email) DO NOTHING RETURNING id`,
      [input.fullname, input.email, hash],
    );
    if (!rows[0]) throw AppError.conflict("Email sudah terdaftar.");
    logger.info("user registered", { userId: rows[0].id });
    return ok(res, { message: "Akun berhasil dibuat. Silakan masuk." });
  });

  router.post("/login", async (req, res) => {
    const input = parse(LoginSchema, req.body, "Periksa kembali data login.");
    const { rows } = await pool.query("SELECT * FROM users WHERE email = $1", [input.email]);
    const user = rows[0];
    const valid = await bcrypt.compare(input.password, user?.password_hash ?? DUMMY_HASH);
    if (!user || !valid) throw AppError.unauthorized("Email atau kata sandi salah.");
    return ok(res, { access_token: issueAccess(user), refresh_token: issueRefresh(user) });
  });

  router.post("/refresh-token", async (req, res) => {
    const { refresh_token: token } = parse(RefreshSchema, req.body);
    const claims = verifyToken(token, "refresh", refreshSecret);
    const user = await findUser(claims.id);
    if ((claims.ver ?? 0) !== user.token_version) throw AppError.unauthorized();
    return ok(res, { access_token: issueAccess(user) });
  });

  router.get("/me", auth, async (req, res) => {
    return ok(res, { user: publicUser(await findUser(req.user.id)) });
  });

  router.put("/me/update", auth, async (req, res) => {
    const input = parse(UpdateProfileSchema, req.body, "Data profil tidak valid.");
    const { rows } = await pool.query(
      "UPDATE users SET fullname = $1, updated_at = now() WHERE id = $2 RETURNING *",
      [input.fullname, req.user.id],
    );
    if (!rows[0]) throw AppError.unauthorized();
    return ok(res, { message: "Profil berhasil diperbarui.", user: publicUser(rows[0]) });
  });

  router.patch("/me/update-password", auth, async (req, res) => {
    const input = parse(UpdatePasswordSchema, req.body, "Data kata sandi tidak valid.");
    const user = await findUser(req.user.id);
    if (!(await bcrypt.compare(input.old_password, user.password_hash))) {
      throw AppError.badRequest("Kata sandi saat ini salah.", { old_password: ["Kata sandi saat ini salah."] });
    }
    const hash = await bcrypt.hash(input.new_password, BCRYPT_ROUNDS);
    await pool.query("UPDATE users SET password_hash = $1, updated_at = now() WHERE id = $2", [hash, user.id]);
    return ok(res, { message: "Kata sandi berhasil diperbarui." });
  });

  router.post("/email-reset-password", async (req, res) => {
    const { email } = parse(ResetEmailSchema, req.body);
    const sent = { message: "Jika email terdaftar, tautan reset kata sandi sudah dikirim." };
    const { rows } = await pool.query("SELECT id, fullname, email FROM users WHERE email = $1", [email]);
    const user = rows[0];
    // Jawaban sama untuk email terdaftar atau tidak (tidak membocorkan akun).
    if (!user) return ok(res, sent);

    const recent = await pool.query(
      `SELECT 1 FROM password_reset_tokens
        WHERE user_id = $1 AND created_at > now() - make_interval(secs => $2) LIMIT 1`,
      [user.id, RESET_COOLDOWN_SECONDS],
    );
    if (recent.rowCount) {
      throw AppError.tooManyRequests("Tunggu sebentar sebelum meminta tautan reset lagi.");
    }

    const token = randomBytes(32).toString("hex");
    await pool.query(
      `INSERT INTO password_reset_tokens (user_id, token_hash, expires_at)
       VALUES ($1, $2, now() + make_interval(mins => $3))`,
      [user.id, sha256(token), RESET_TTL_MINUTES],
    );
    const link = `${frontendUrl}/reset-password?token=${token}`;
    try {
      await sendResetEmail({ to: user.email, fullname: user.fullname, link, minutes: RESET_TTL_MINUTES });
    } catch (error) {
      logger.error("gagal mengirim email reset", { userId: user.id, error: error.message });
      throw new AppError(502, "Email reset belum bisa dikirim. Coba lagi beberapa saat.");
    }
    return ok(res, sent);
  });

  router.get("/verify-reset-password/:token", async (req, res) => {
    const row = await findValidResetToken(req.params.token);
    if (!row) throw AppError.badRequest(INVALID_RESET);
    return ok(res, { valid: true });
  });

  router.post("/reset-password", async (req, res) => {
    const input = parse(ResetPasswordSchema, req.body);
    const bearer = /^Bearer\s+(.+)$/i.exec(req.get("authorization") ?? "")?.[1]?.trim();
    const token = input.token ?? bearer;
    const row = await findValidResetToken(token);
    if (!row) throw AppError.badRequest(INVALID_RESET);

    const hash = await bcrypt.hash(input.new_password, BCRYPT_ROUNDS);
    const client = await pool.connect();
    try {
      await client.query("BEGIN");
      const used = await client.query(
        "UPDATE password_reset_tokens SET used_at = now() WHERE id = $1 AND used_at IS NULL",
        [row.id],
      );
      if (!used.rowCount) throw AppError.badRequest(INVALID_RESET);
      await client.query(
        `UPDATE users SET password_hash = $1, token_version = token_version + 1, updated_at = now()
          WHERE id = $2`,
        [hash, row.user_id],
      );
      // Token reset lain milik pengguna ini ikut gugur.
      await client.query(
        "UPDATE password_reset_tokens SET used_at = now() WHERE user_id = $1 AND used_at IS NULL",
        [row.user_id],
      );
      await client.query("COMMIT");
    } catch (error) {
      await client.query("ROLLBACK").catch(() => {});
      throw error;
    } finally {
      client.release();
    }
    return ok(res, { message: "Kata sandi berhasil diatur ulang. Silakan masuk." });
  });

  return router;
}
