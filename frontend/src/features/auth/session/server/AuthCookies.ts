import type { SessionTokens } from "../shared/SessionTypes";
import {
  ACCESS_TOKEN_COOKIE,
  REFRESH_TOKEN_COOKIE,
} from "../shared/SessionCookies";

export { ACCESS_TOKEN_COOKIE, REFRESH_TOKEN_COOKIE };

export type SessionCookie = {
  name: string;
  value: string;
  httpOnly: true;
  sameSite: "lax";
  secure: boolean;
  path: "/";
  priority: "high";
  maxAge: number;
};

export type SessionCookieStore = {
  set(cookie: SessionCookie): void;
};

export type ReadableSessionCookieStore = SessionCookieStore & {
  get(name: string): { value: string } | undefined;
};

/**
 * Cookie sesi memakai `Secure` di production. Set `SIHEDAF_COOKIE_SECURE=false`
 * hanya bila frontend production diakses lewat HTTP biasa (mis. Docker di
 * jaringan lokal tanpa HTTPS); browser menolak cookie Secure di HTTP selain localhost.
 */
export function defaultCookieSecure(
  env: Record<string, string | undefined> = process.env,
) {
  if (env.SIHEDAF_COOKIE_SECURE === "false") return false;
  if (env.SIHEDAF_COOKIE_SECURE === "true") return true;
  return env.NODE_ENV === "production";
}

const ACCESS_TOKEN_MAX_AGE = 86_400;
const REFRESH_TOKEN_MAX_AGE = 31_536_000;

function sessionCookie(
  name: string,
  value: string,
  maxAge: number,
  secure: boolean,
): SessionCookie {
  return {
    name,
    value,
    httpOnly: true,
    sameSite: "lax",
    secure,
    path: "/",
    priority: "high",
    maxAge,
  };
}

export function writeSessionCookies(
  store: SessionCookieStore,
  tokens: SessionTokens,
  secure = defaultCookieSecure(),
) {
  store.set(
    sessionCookie(
      ACCESS_TOKEN_COOKIE,
      tokens.accessToken,
      ACCESS_TOKEN_MAX_AGE,
      secure,
    ),
  );
  store.set(
    sessionCookie(
      REFRESH_TOKEN_COOKIE,
      tokens.refreshToken,
      REFRESH_TOKEN_MAX_AGE,
      secure,
    ),
  );
}

export function writeAccessTokenCookie(
  store: SessionCookieStore,
  accessToken: string,
  secure = defaultCookieSecure(),
) {
  store.set(
    sessionCookie(
      ACCESS_TOKEN_COOKIE,
      accessToken,
      ACCESS_TOKEN_MAX_AGE,
      secure,
    ),
  );
}

export function clearSessionCookies(
  store: SessionCookieStore,
  secure = defaultCookieSecure(),
) {
  store.set(sessionCookie(ACCESS_TOKEN_COOKIE, "", 0, secure));
  store.set(sessionCookie(REFRESH_TOKEN_COOKIE, "", 0, secure));
}
