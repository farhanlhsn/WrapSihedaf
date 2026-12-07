#!/usr/bin/env python3
"""
Simulator wristband SiHEDAF (tanpa dependensi, Python 3.9+).

Mengikuti protokol HTTP di handbook IoT:
  IDLE      GET  /api/v1/iot/device/<ID>/poll tiap 5 dtk
  MEASURING POST /api/v1/iot/device/<ID>/submit tiap 2 dtk  {"rawPpgData": [...]}
  FINISH    POST /api/v1/iot/device/<ID>/submit              {"rawPpgData": [], "isFinished": true}

Sinyal PPG sintetis 50 Hz (nilai mirip ADC) dengan ritme pilihan:
  normal  sinus ±72 bpm dengan variasi napas
  af      tidak teratur total (pola Atrial Fibrillation)
  tachy   sinus takikardia teratur ±130 bpm
  noise   derau tanpa denyut (uji "sinyal tidak terbaca")
  random  pilih acak per sesi

Contoh (dari host):
  python3 tools/device-simulator/simulator.py --gateway http://localhost:8000 --device SIMULATOR01 --rhythm af
"""
import argparse
import json
import math
import os
import random
import sys
import time
import urllib.error
import urllib.request


def log(msg: str) -> None:
    print(time.strftime("%H:%M:%S"), msg, flush=True)


class PPGSynth:
    def __init__(self, rhythm: str, fs: float, seed=None):
        self.rhythm = rhythm
        self.fs = fs
        self.rng = random.Random(seed)
        self.n = 0
        self.beats = []          # (waktu, rr)
        self.next_beat = 0.3
        self.wander_phase = self.rng.uniform(0, 2 * math.pi)

    def _rr(self, t: float) -> float:
        r = self.rng
        if self.rhythm == "normal":
            return 0.833 + 0.04 * math.sin(2 * math.pi * 0.25 * t) + r.gauss(0, 0.015)
        if self.rhythm == "af":
            return min(1.5, max(0.33, r.gammavariate(9.0, 0.7 / 9.0)))
        if self.rhythm == "tachy":
            return 0.4615 + r.gauss(0, 0.004)
        return 0.833

    def chunk(self, n_samples: int) -> list:
        out = []
        for _ in range(n_samples):
            t = self.n / self.fs
            self.n += 1
            while self.next_beat <= t + 1.0:
                rr = self._rr(self.next_beat)
                self.beats.append((self.next_beat, rr))
                self.next_beat += rr
            self.beats = [(b, rr) for b, rr in self.beats if b > t - 2.0]
            x = 0.0
            if self.rhythm != "noise":
                for b, rr in self.beats:
                    s = math.sqrt(min(1.0, rr / 0.8))
                    amp = 0.55 + 0.45 * min(1.0, rr / 0.8)
                    x += amp * math.exp(-0.5 * ((t - b - 0.16 * s) / (0.065 * s)) ** 2)
                    x += 0.4 * amp * math.exp(-0.5 * ((t - b - 0.40 * s) / (0.11 * s)) ** 2)
                x += 0.3 * math.sin(2 * math.pi * 0.2 * t + self.wander_phase)
                x += self.rng.gauss(0, 0.03)
            else:
                x = self.rng.gauss(0, 0.6)
            out.append(int(round(30000 + 1500 * x)))
        return out


class Device:
    def __init__(self, args):
        self.base = args.gateway.rstrip("/") + "/api/v1/iot/device/" + args.device
        self.args = args

    def _request(self, method: str, path: str, body=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method)
        req.add_header("Connection", "keep-alive")
        if data is not None:
            req.add_header("Content-Type", "application/json")
        if self.args.device_key:
            req.add_header("X-Device-Key", self.args.device_key)
        with urllib.request.urlopen(req, timeout=60) as res:
            return json.loads(res.read().decode())

    def poll(self):
        return self._request("GET", "/poll")["data"]

    def submit(self, samples, finished=False):
        body = {"rawPpgData": samples}
        if finished:
            body["isFinished"] = True
        return self._request("POST", "/submit", body)["data"]

    def record(self, measurement_id):
        a = self.args
        rhythm = a.rhythm if a.rhythm != "random" else random.choice(["normal", "af", "tachy"])
        synth = PPGSynth(rhythm, a.fs)
        per_chunk = int(round(a.fs * a.chunk_sec))
        n_chunks = int(round(a.duration / a.chunk_sec))
        log(f"mulai merekam sesi {measurement_id} (ritme: {rhythm}, {a.duration:.0f} dtk)")
        started = time.monotonic()
        for i in range(n_chunks):
            target = started + (i + 1) * a.chunk_sec / a.speed
            delay = target - time.monotonic()
            if delay > 0:
                time.sleep(delay)
            res = self.submit(synth.chunk(per_chunk))
            if res.get("status") == "STOP":
                log(f"sesi {measurement_id} dihentikan dari web: {res}")
                return
        res = self.submit([], finished=True)
        log(f"sesi {measurement_id} selesai: {json.dumps(res)}")

    def run(self):
        log(f"wristband {self.args.device} aktif → {self.base}")
        while True:
            try:
                task = self.poll()
                if task.get("hasTask"):
                    self.record(task.get("measurementId"))
                    if self.args.once:
                        return
                    continue
            except urllib.error.HTTPError as e:
                log(f"HTTP {e.code}: {e.read().decode()[:200]}")
            except (urllib.error.URLError, OSError) as e:
                log(f"server belum bisa dihubungi: {e}")
            time.sleep(self.args.poll_interval)


def main():
    env = os.environ.get
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--gateway", default=env("GATEWAY_URL", "http://localhost:8000"))
    p.add_argument("--device", default=env("DEVICE_NUMBER", "SIMULATOR01"))
    p.add_argument("--device-key", default=env("IOT_DEVICE_KEY", ""))
    p.add_argument("--rhythm", default=env("SIM_RHYTHM", "normal"), choices=["normal", "af", "tachy", "noise", "random"])
    p.add_argument("--duration", type=float, default=float(env("SIM_DURATION_SEC", "180")))
    p.add_argument("--fs", type=float, default=float(env("SIM_SAMPLING_RATE", "50")))
    p.add_argument("--chunk-sec", type=float, default=2.0)
    p.add_argument("--poll-interval", type=float, default=float(env("SIM_POLL_INTERVAL", "5")))
    p.add_argument("--speed", type=float, default=float(env("SIM_SPEED", "1")), help="percepat waktu (uji saja)")
    p.add_argument("--once", action="store_true", help="keluar setelah satu sesi")
    args = p.parse_args()
    args.device = args.device.strip().replace(":", "").upper()
    try:
        Device(args).run()
    except KeyboardInterrupt:
        sys.exit(0)


if __name__ == "__main__":
    main()
