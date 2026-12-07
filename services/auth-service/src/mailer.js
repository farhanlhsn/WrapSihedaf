import nodemailer from "nodemailer";

import { env, logger } from "@sihedaf/common";

let transport = null;

function getTransport() {
  const host = env("SMTP_HOST", "");
  if (!host) return null;
  transport ??= nodemailer.createTransport({
    host,
    port: Number(env("SMTP_PORT", "587")),
    secure: env("SMTP_SECURE", "false") === "true",
    auth: env("SMTP_USER", "") ? { user: env("SMTP_USER"), pass: env("SMTP_PASS", "") } : undefined,
  });
  return transport;
}

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
}

/** Kirim tautan reset. Tanpa SMTP (dev), tautan ditulis ke log. */
export async function sendResetEmail({ to, fullname, link, minutes }) {
  const t = getTransport();
  if (!t) {
    logger.warn("SMTP_HOST kosong: email reset tidak dikirim, tautan ditulis ke log", { to, link });
    return;
  }
  const name = escapeHtml(fullname);
  await t.sendMail({
    from: env("MAIL_FROM", "SiHEDAF <no-reply@sihedaf.local>"),
    to,
    subject: "Reset kata sandi SiHEDAF",
    text: `Halo ${fullname},\n\nKami menerima permintaan reset kata sandi akun SiHEDAF-mu. Buka tautan berikut dalam ${minutes} menit:\n\n${link}\n\nAbaikan email ini bila kamu tidak memintanya.\n`,
    html: `<p>Halo ${name},</p><p>Kami menerima permintaan reset kata sandi akun SiHEDAF-mu. Tautan berlaku ${minutes} menit.</p><p><a href="${escapeHtml(link)}">Buat kata sandi baru</a></p><p>Abaikan email ini bila kamu tidak memintanya.</p>`,
  });
}
