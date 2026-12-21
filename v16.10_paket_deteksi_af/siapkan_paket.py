"""Siapkan komponen pihak ketiga paket S1 di model_export/: bobot ECGFounder, net1d.py, dan lisensinya (MIT).

Pemakaian:  python siapkan_paket.py [folder_model_export]

Sumber dan SHA256 dibaca dari sihedaf_af_d1.json. Berkas yang sudah ada dan cocok dilewati; bila repo ini punya salinan yang cocok
di data/ecgfounder/, salinan itu dipakai; selain itu diunduh. Checksum tidak cocok → gagal dan berkas dibuang. Hanya pustaka standar.
"""
import hashlib
import json
import shutil
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMA = "sihedaf_af_d1"
LOKAL = {"weights": "1_lead_ECGFounder.pth", "kode": "kode/net1d.py", "lisensi": "kode/LICENSE"}


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def siapkan(folder=None, log=print):
    folder = Path(folder) if folder else HERE / "model_export"
    m = json.loads((folder / f"{NAMA}.json").read_text())["model"]
    for k in ("weights", "kode", "lisensi"):
        dst, url, harap = folder / m[f"{k}_file"], m[f"{k}_url"], m[f"{k}_sha256"]
        if dst.exists() and sha256(dst) == harap:
            log(f"sudah ada dan cocok: {dst.name}")
            continue
        lokal = HERE.parent / "data/ecgfounder" / LOKAL[k]
        if lokal.exists() and sha256(lokal) == harap:
            shutil.copyfile(lokal, dst)
            log(f"disalin dari {lokal}")
            continue
        part = dst.with_name(dst.name + ".part")
        log(f"mengunduh {url}")
        with urllib.request.urlopen(url, timeout=120) as r, open(part, "wb") as f:
            shutil.copyfileobj(r, f, 1 << 20)
        if sha256(part) != harap:
            part.unlink()
            raise RuntimeError(f"checksum tidak cocok untuk {url}")
        part.replace(dst)
        log(f"siap: {dst.name} ({dst.stat().st_size:,} byte)")
    return folder


if __name__ == "__main__":
    siapkan(sys.argv[1] if len(sys.argv) > 1 else None)
