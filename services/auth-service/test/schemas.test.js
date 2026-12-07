import assert from "node:assert/strict";
import test from "node:test";

import { parse } from "@sihedaf/common";

import { LoginSchema, RegisterSchema, ResetPasswordSchema, UpdatePasswordSchema } from "../src/schemas.js";

test("register normalises email and enforces the frontend password rules", () => {
  const ok = parse(RegisterSchema, { fullname: "  Budi Santoso ", email: " Budi@Mail.COM ", password: "Rahasia#123" });
  assert.equal(ok.email, "budi@mail.com");
  assert.equal(ok.fullname, "Budi Santoso");

  assert.throws(
    () => parse(RegisterSchema, { fullname: "Budi", email: "budi@mail.com", password: "lemah" }),
    (error) => error.status === 400 && error.fields.password.length > 0,
  );
});

test("login rejects a malformed email with field errors", () => {
  assert.throws(
    () => parse(LoginSchema, { email: "bukan-email", password: "x" }),
    (error) => error.status === 400 && Array.isArray(error.fields.email),
  );
});

test("password update needs a matching, different new password", () => {
  assert.throws(
    () => parse(UpdatePasswordSchema, { old_password: "Lama#1234", new_password: "Baru#12345", confirm_password: "Beda#12345" }),
    (error) => Array.isArray(error.fields.confirm_password),
  );
  assert.throws(
    () => parse(UpdatePasswordSchema, { old_password: "Sama#12345", new_password: "Sama#12345", confirm_password: "Sama#12345" }),
    (error) => Array.isArray(error.fields.new_password),
  );
});

test("reset password accepts the token in the body or leaves it to the header", () => {
  const body = parse(ResetPasswordSchema, { token: "abc", new_password: "Baru#12345", confirm_password: "Baru#12345" });
  assert.equal(body.token, "abc");
  const noToken = parse(ResetPasswordSchema, { new_password: "Baru#12345", confirm_password: "Baru#12345" });
  assert.equal(noToken.token, undefined);
});
