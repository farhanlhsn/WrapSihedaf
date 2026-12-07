#!/usr/bin/env python3
"""
Uji end-to-end stack Docker SiHEDAF (tanpa dependensi).

Semua langkah pengguna lewat route API frontend (seperti browser, dengan cookie),
wristband lewat gateway memakai simulator, email reset dibaca dari Mailpit.

  docker compose up -d --build
  python3 scripts/e2e_test.py --frontend http://localhost:3000
"""
import argparse
import http.cookiejar
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools", "device-simulator"))
from simulator import Device  # noqa: E402

PASSWORD = "Rahasia#2026"
NEW_PASSWORD = "Baru#Sandi2026"
failures = []


def check(cond, label, detail=""):
    print(("  ✔ " if cond else "  ✘ ") + label + ("" if cond else f"  → {detail}"), flush=True)
    if not cond:
        failures.append(label)
    return cond


class BrowserLikePolicy(http.cookiejar.DefaultCookiePolicy):
    """Browser mengirim cookie Secure ke http://localhost (secure context); cookiejar Python tidak."""

    def return_ok_secure(self, cookie, request):
        if urllib.parse.urlparse(request.get_full_url()).hostname in ("localhost", "127.0.0.1"):
            return True
        return super().return_ok_secure(cookie, request)


class Client:
    def __init__(self, base):
        self.base = base.rstrip("/")
        self.jar = http.cookiejar.CookieJar(BrowserLikePolicy())
        self.opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))

    def call(self, method, path, body=None, headers=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method)
        if data is not None:
            req.add_header("Content-Type", "application/json")
        for k, v in (headers or {}).items():
            req.add_header(k, v)
        try:
            with self.opener.open(req, timeout=90) as res:
                return res.status, json.loads(res.read() or b"null")
        except urllib.error.HTTPError as e:
            raw = e.read()
            try:
                return e.code, json.loads(raw or b"null")
            except json.JSONDecodeError:
                return e.code, raw.decode(errors="replace")

    def cookie(self, name):
        return next((c.value for c in self.jar if c.name == name), None)


def wait_for(fn, timeout=90, interval=1.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        value = fn()
        if value:
            return value
        time.sleep(interval)
    return None


def simulate(gateway, device_number, rhythm, duration, speed):
    args = argparse.Namespace(gateway=gateway, device=device_number, device_key=os.environ.get("IOT_DEVICE_KEY", ""),
                              rhythm=rhythm, duration=duration, fs=50.0, chunk_sec=2.0, poll_interval=1.0,
                              speed=speed, once=True)
    t = threading.Thread(target=Device(args).run, daemon=True)
    t.start()
    return t


def measure(fe, gateway, device, rhythm, duration=180, speed=20.0):
    sim = simulate(gateway, device, rhythm, duration, speed)
    status, start = fe.call("POST", "/api/v1/measurement/start")
    check(status == 200 and start.get("code") == 200, f"[{rhythm}] start monitoring", start)
    sim.join(timeout=120)
    latest = wait_for(lambda: (lambda s, b: b["data"] if b.get("data") and b["data"]["id"] == start["data"]["id"] else None)(
        *fe.call("GET", "/api/v1/measurement/latest")), timeout=30)
    return start, latest


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--frontend", default="http://localhost:3000")
    p.add_argument("--gateway", default="http://localhost:8000")
    p.add_argument("--mailpit", default="http://localhost:8025")
    a = p.parse_args()

    run = uuid.uuid4().hex[:8]
    email = f"e2e-{run}@sihedaf.test"
    device = f"E2E{run.upper()}"
    fe = Client(a.frontend)

    print("1. Akun")
    s, b = fe.call("POST", "/api/v1/auth/register", {"fullname": "Uji Coba E2E", "email": email, "password": PASSWORD})
    check(s == 200 and b.get("success"), "register", b)
    s, b = fe.call("POST", "/api/v1/auth/register", {"fullname": "Uji Coba E2E", "email": email, "password": PASSWORD})
    check(s == 409 and b.get("message") == "Email sudah terdaftar.", "register email ganda → 409", (s, b))
    s, b = fe.call("POST", "/api/v1/auth/login", {"email": email, "password": "Salah#12345"})
    check(s == 401, "login kata sandi salah → 401", (s, b))
    s, b = fe.call("POST", "/api/v1/auth/login", {"email": email.upper(), "password": PASSWORD})
    check(s == 200 and b.get("success") and b.get("hasDeviceBound") is False, "login (belum ada perangkat)", b)
    check(fe.cookie("sihedaf_access_token") and fe.cookie("sihedaf_refresh_token"), "cookie sesi tersimpan")
    s, b = fe.call("GET", "/api/v1/auth/me")
    check(s == 200 and b["user"]["email"] == email, "GET /me", b)
    s, b = fe.call("PUT", "/api/v1/auth/me/update", {"fullname": "Uji Coba Ganti"})
    check(s == 200 and b.get("success"), "ubah nama profil", b)

    print("2. Wristband")
    s, b = fe.call("POST", "/api/v1/measurement/bind", {"deviceNumber": device})
    check(s == 400, "bind perangkat yang belum pernah poll → 400", (s, b))
    Device(argparse.Namespace(gateway=a.gateway, device=device, device_key=os.environ.get("IOT_DEVICE_KEY", ""))).poll()
    s, b = fe.call("POST", "/api/v1/measurement/bind", {"deviceNumber": device.lower()})
    check(s == 200 and b.get("success"), "bind perangkat", b)
    s, b = fe.call("GET", "/api/v1/measurement/my-device")
    check(b.get("data", {}).get("deviceNumber") == device and b["data"]["status"] == "ONLINE", "my-device ONLINE", b)
    s, b = fe.call("GET", "/api/v1/measurement/latest")
    check(s == 200 and b.get("data") is None, "latest kosong sebelum pengukuran", b)

    print("3. Pengukuran + AI (PPG normal, 3 menit dipercepat)")
    start, latest = measure(fe, a.gateway, device, "normal")
    ok = check(latest is not None, "hasil masuk ke /latest", latest)
    if ok:
        check(latest["resultClass"] == 0 and latest["confidenceLevel"] > 0.5, "AI: Normal",
              (latest["resultClass"], latest["resultLabel"], latest["confidenceLevel"]))
        check(len(latest["ppgResult"]["rawPpgData"]) == 9000, "9000 sampel tersimpan (180 dtk × 50 Hz)",
              len(latest["ppgResult"]["rawPpgData"]))
        check(latest["finishedBy"] == "device" and latest["analysis"]["model"]["version"] == "3.1", "ditutup wristband, model v3.1",
              latest.get("analysis"))
        print(f"     {latest['resultLabel']} · keyakinan {latest['confidenceLevel']:.2f} · "
              f"{latest['analysis']['heartRateBpm']} bpm · window {latest['analysis']['windowsValid']}/{latest['analysis']['windowsTotal']}")

    print("4. Pengukuran + AI (PPG Atrial Fibrillation)")
    start, latest = measure(fe, a.gateway, device, "af")
    if check(latest is not None, "hasil masuk ke /latest", latest):
        check(latest["resultClass"] == 1, "AI: AFIB", (latest["resultClass"], latest["resultLabel"], latest["confidenceLevel"]))
        print(f"     {latest['resultLabel']} · keyakinan {latest['confidenceLevel']:.2f} · "
              f"{latest['analysis']['heartRateBpm']} bpm · window {latest['analysis']['windowsValid']}/{latest['analysis']['windowsTotal']}")

    print("5. Hentikan manual dari web + sinyal tanpa denyut")
    sim = simulate(a.gateway, device, "noise", 180, 1.0)
    s, start = fe.call("POST", "/api/v1/measurement/start")
    check(s == 200, "start", start)
    s, b = fe.call("POST", "/api/v1/measurement/start")
    check(s == 400, "start kedua saat merekam → ditolak", (s, b))
    s, hist = fe.call("GET", "/api/v1/measurement/history?page=1&limit=1")
    check(hist["data"]["data"][0]["status"] == "IN_PROGRESS", "history menampilkan sesi IN_PROGRESS (resume)", hist)
    time.sleep(14)
    s, b = fe.call("POST", "/api/v1/measurement/stop")
    check(s == 200 and b.get("code") == 200, "stop dari web", b)
    m = b.get("data", {}).get("measurement") or {}
    check(m.get("status") == "COMPLETED" and m.get("finishedBy") == "user", "sesi selesai oleh pengguna", m.get("status"))
    check(m.get("resultClass") == 0 and m.get("confidenceLevel") == 0 and m.get("resultLabel") == "Sinyal Tidak Terbaca",
          "derau tidak dianggap AF/normal (Sinyal Tidak Terbaca)", (m.get("resultLabel"), m.get("confidenceLevel")))
    sim.join(timeout=10)
    s, b = fe.call("POST", "/api/v1/measurement/stop")
    check(s == 400, "stop tanpa sesi aktif → ditolak", (s, b))

    print("6. Riwayat, sinyal, notifikasi")
    s, b = fe.call("GET", "/api/v1/measurement/history?page=1&limit=2")
    d = b.get("data", {})
    check(d.get("metadata", {}).get("totalFiltered") == 3 and d["metadata"]["totalPages"] == 2, "history: paginasi", d.get("metadata"))
    check(d.get("summary") == {"totalData": 3, "totalAfib": 1, "totalNormal": 2, "totalAfl": 0}, "history: ringkasan", d.get("summary"))
    today = time.strftime("%Y-%m-%d", time.gmtime())
    s, b = fe.call("GET", f"/api/v1/measurement/history?page=1&limit=10&startDate={today}&endDate={today}")
    check(b["data"]["metadata"]["totalFiltered"] == 3, "history: filter tanggal (UTC)", b["data"]["metadata"])
    s, b = fe.call("GET", "/api/v1/measurement/signals?minutes=12")
    check(b["data"]["sessions_found"] == 3 and b["data"]["total_points"] >= 18000, "signals 12 menit", {k: v for k, v in b["data"].items() if k != "rawPpgData"})
    s, b = fe.call("GET", "/api/v1/notification")
    notes = b.get("data") or []
    check(len(notes) == 3, "3 notifikasi", notes)
    check(sum(n["type"] == "AF_DETECTED" for n in notes) == 1, "1 notifikasi AF_DETECTED", [n["title"] for n in notes])
    if notes:
        s, b = fe.call("PATCH", f"/api/v1/notification/{notes[0]['id']}/read")
        check(s == 200 and b["data"]["isRead"] is True, "tandai notifikasi dibaca", b)

    print("7. Sesi & token")
    s, b = Client(a.gateway).call("POST", "/api/v1/auth/refresh-token", {"refresh_token": fe.cookie("sihedaf_refresh_token")})
    check(s == 200 and b["data"]["access_token"], "refresh token menghasilkan access token baru", b)
    s, b = Client(a.gateway).call("GET", "/api/v1/measurement/latest", headers={"Authorization": "Bearer palsu"})
    check(s == 401, "token palsu → 401", s)
    s, b = Client(a.gateway).call("GET", "/internal/notifications")
    check(s == 404, "endpoint internal tidak terekspos di gateway", s)

    print("8. Lupa kata sandi (email via Mailpit)")
    s, b = fe.call("POST", "/api/v1/auth/email-reset-password", {"email": email})
    check(s == 200 and b.get("success"), "minta email reset", b)

    def find_token():
        _, msgs = Client(a.mailpit).call("GET", f"/api/v1/search?query=to:{email}")
        for msg in (msgs or {}).get("messages", []):
            _, full = Client(a.mailpit).call("GET", f"/api/v1/message/{msg['ID']}")
            m = re.search(r"reset-password\?token=([0-9a-f]{64})", full.get("Text", ""))
            if m:
                return m.group(1)
        return None

    token = wait_for(find_token, timeout=20)
    if check(token is not None, "email reset diterima"):
        s, b = fe.call("GET", f"/api/v1/auth/verify-reset-password/{token}")
        check(s == 200 and b.get("success"), "verifikasi token", (s, b))
        s, b = fe.call("POST", "/api/v1/auth/reset-password",
                       {"token": token, "new_password": NEW_PASSWORD, "confirm_password": NEW_PASSWORD})
        check(s == 200 and b.get("success"), "reset kata sandi", (s, b))
        s, b = fe.call("POST", "/api/v1/auth/reset-password",
                       {"token": token, "new_password": NEW_PASSWORD, "confirm_password": NEW_PASSWORD})
        check(s == 400, "token reset sekali pakai", (s, b))
        s, b = Client(a.gateway).call("POST", "/api/v1/auth/refresh-token", {"refresh_token": fe.cookie("sihedaf_refresh_token")})
        check(s == 401, "refresh token lama dicabut setelah reset", s)
        s, b = Client(a.frontend).call("POST", "/api/v1/auth/login", {"email": email, "password": NEW_PASSWORD})
        check(s == 200 and b.get("hasDeviceBound") is True, "login dengan kata sandi baru (perangkat terikat)", b)

    print()
    if failures:
        print(f"GAGAL: {len(failures)} pemeriksaan")
        sys.exit(1)
    print("SEMUA PEMERIKSAAN LOLOS")


if __name__ == "__main__":
    main()
