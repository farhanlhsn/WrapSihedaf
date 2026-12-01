"""Banding berpasangan antar resep untuk model yang SAMA (paper 1 versi jurnal, jawaban review internal 2 Desember 2026).

Tidak ada training baru. Pasangan yang sudah dihitung v11 (cache/v11/*/banding_*.json) dibaca dari sana. Pasangan yang belum ada
dihitung dengan fungsi v11 `bersama.evaluasi.banding_setelan` (OOF v11, bias cross-fit di kedua setelan, sampel bootstrap pasien
yang sama), paralel satu proses per pasangan (±10 menit per pasangan di CPU), dan disimpan per pasangan sehingga bisa dilanjutkan.

Jalankan dari root repo:  python publikasi/paper1/jurnal/banding_resep.py
Keluaran: cache/publikasi/paper1_jurnal/banding/<model>_<kandidat>_vs_<referensi>.json dan banding_resep.json (gabungan)
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V11 = ROOT / "cache/v11"
OUT = ROOT / "cache/publikasi/paper1_jurnal"
PASANGAN = [  # (model, kandidat, referensi)
    ("bigru", "over", "bawaan"), ("bigru", "under", "bawaan"), ("bigru", "wp100", "bawaan"),
    ("tcn", "wp100", "bawaan"), ("inceptiontime", "wp100", "bawaan"),
    ("xgboost", "smote", "bawaan"), ("xgboost", "under", "bawaan"), ("xgboost", "bobot_penuh", "bawaan"),
]
DARI_V11 = {("bigru", "under", "bawaan"): ("bigru/banding_e1_balancing.json", "under_vs_bawaan"),
            ("inceptiontime", "wp100", "bawaan"): ("inceptiontime/banding_e2_wp100.json", "wp100_vs_bawaan"),
            ("xgboost", "smote", "bawaan"): ("xgboost/banding_balancing.json", "smote_vs_bawaan"),
            ("xgboost", "under", "bawaan"): ("xgboost/banding_balancing.json", "under_vs_bawaan"),
            ("xgboost", "bobot_penuh", "bawaan"): ("xgboost/banding_bobot_penuh.json", "bobot_penuh_vs_bawaan")}


def hitung(pasangan):
    m, k, r = pasangan
    sys.path.insert(0, str(ROOT / "v11_model_tim"))
    from bersama import data, evaluasi as E
    b = E.banding_setelan(data.muat(), V11 / m / k, V11 / m / r)
    assert b["ulangan"] == [0, 1, 2, 3, 4], (m, k, b["ulangan"])
    path = OUT / "banding" / f"{m}_{k}_vs_{r}.json"
    path.write_text(json.dumps(b["banding"], indent=1))
    print(m, k, "vs", r, [round(x, 3) for x in b["banding"]["Macro-F1"]], flush=True)
    return pasangan


def main():
    (OUT / "banding").mkdir(parents=True, exist_ok=True)
    hasil = {}
    for p, (f, kunci) in DARI_V11.items():
        b = json.loads((V11 / f).read_text())["banding"][kunci]
        assert b["ulangan"] == [0, 1, 2, 3, 4] and (b["model"], b["kandidat"], b["referensi"]) == p, (p, b["ulangan"])
        hasil[p] = b["banding"]
    sisa = [p for p in PASANGAN if p not in hasil and not (OUT / "banding" / f"{p[0]}_{p[1]}_vs_{p[2]}.json").exists()]
    if sisa:
        with ProcessPoolExecutor(max_workers=len(sisa)) as ex:
            list(ex.map(hitung, sisa))
    for p in PASANGAN:
        if p not in hasil:
            hasil[p] = json.loads((OUT / "banding" / f"{p[0]}_{p[1]}_vs_{p[2]}.json").read_text())
    gabung = {f"{m}/{k}_vs_{r}": hasil[(m, k, r)] for m, k, r in PASANGAN}
    (OUT / "banding_resep.json").write_text(json.dumps(gabung, indent=1))
    for kunci, b in gabung.items():
        print(kunci, [round(x, 3) for x in b["Macro-F1"]])
    print("tulis", OUT / "banding_resep.json")


if __name__ == "__main__":
    main()
