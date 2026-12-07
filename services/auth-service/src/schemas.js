import { z } from "zod";

// Aturan sama dengan frontend (src/features/auth/shared/PasswordSchema.ts),
// tetapi panjang maksimum 128 agar kata sandi dari ubah/reset diterima.
export function passwordSchema(label = "Kata sandi") {
  return z
    .string({ error: `${label} wajib diisi.` })
    .min(8, `${label} minimal 8 karakter.`)
    .max(128, `${label} maksimal 128 karakter.`)
    .regex(/[A-Z]/, `${label} harus memiliki huruf besar.`)
    .regex(/[a-z]/, `${label} harus memiliki huruf kecil.`)
    .regex(/[0-9]/, `${label} harus memiliki angka.`)
    .regex(/[^A-Za-z0-9\s]/, `${label} harus memiliki simbol.`)
    .regex(/^\S+$/, `${label} tidak boleh mengandung spasi.`);
}

const email = z
  .string({ error: "Email wajib diisi." })
  .trim()
  .max(254, "Email maksimal 254 karakter.")
  .pipe(z.email("Format email tidak valid."))
  .transform((value) => value.toLowerCase());

export const RegisterSchema = z.object({
  fullname: z
    .string({ error: "Nama lengkap wajib diisi." })
    .trim()
    .min(3, "Nama lengkap minimal 3 karakter.")
    .max(100, "Nama lengkap maksimal 100 karakter."),
  email,
  password: passwordSchema(),
});

export const LoginSchema = z.object({
  email,
  password: z.string({ error: "Kata sandi wajib diisi." }).min(1, "Kata sandi wajib diisi.").max(128),
});

export const RefreshSchema = z.object({
  refresh_token: z.string({ error: "Refresh token wajib diisi." }).min(1).max(4096),
});

export const UpdateProfileSchema = z.object({
  fullname: z
    .string({ error: "Nama lengkap wajib diisi." })
    .trim()
    .min(4, "Nama lengkap minimal 4 karakter.")
    .max(100, "Nama lengkap maksimal 100 karakter."),
});

export const UpdatePasswordSchema = z
  .object({
    old_password: z.string({ error: "Kata sandi saat ini wajib diisi." }).min(1).max(128),
    new_password: passwordSchema("Kata sandi baru"),
    confirm_password: z.string({ error: "Konfirmasi kata sandi wajib diisi." }).min(1),
  })
  .refine((v) => v.new_password === v.confirm_password, {
    message: "Konfirmasi kata sandi baru belum sama.",
    path: ["confirm_password"],
  })
  .refine((v) => v.old_password !== v.new_password, {
    message: "Kata sandi baru harus berbeda dari kata sandi saat ini.",
    path: ["new_password"],
  });

export const ResetEmailSchema = z.object({ email });

export const ResetPasswordSchema = z
  .object({
    token: z.string().trim().min(1).max(2048).optional(),
    new_password: passwordSchema("Kata sandi baru"),
    confirm_password: z.string({ error: "Konfirmasi kata sandi wajib diisi." }).min(1),
  })
  .refine((v) => v.new_password === v.confirm_password, {
    message: "Konfirmasi kata sandi baru belum sama.",
    path: ["confirm_password"],
  });
