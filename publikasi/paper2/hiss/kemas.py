"""Kemas berkas submisi HISS: satu folder datar (tanpa ../) yang bisa dikompilasi sendiri, lalu zip.

Jalankan dari root repo SETELAH semua [DIISI PENULIS] di hiss/main.tex dilengkapi:
  python publikasi/paper2/hiss/kemas.py
Keluaran: publikasi/paper2/hiss/kirim/ (main.tex, angka*.tex, Fig*.pdf, refs*.bib, main.bbl, main.pdf) dan hiss/submisi_hiss.zip.
Berhenti dengan pesan bila masih ada isian kosong (pakai --draf untuk tetap mengemas, mis. untuk dicek pembimbing).
"""
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
P2 = HERE.parent
OUT = HERE / "kirim"
GAMBAR = {"../gambar/sintetis.pdf": "Fig1.pdf", "../gambar/pita.pdf": "Fig2.pdf",
          "../jurnal/gambar/pita_lintas.pdf": "Fig3.pdf", "../gambar/tradeoff.pdf": "Fig4.pdf"}


def main(draf=False):
    tex = (HERE / "main.tex").read_text()
    sisa = len(re.findall(r"\\isi\{", tex))                          # isian yang belum dilengkapi
    if sisa > 0 and not draf:
        sys.exit(f"Masih ada {sisa} isian [DIISI PENULIS] di hiss/main.tex. Lengkapi dulu, atau jalankan dengan --draf.")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    tex = tex.replace("\\input{../angka.tex}", "\\input{angka.tex}").replace("\\input{../jurnal/angka_jurnal.tex}",
                                                                            "\\input{angka_jurnal.tex}")
    for src, dst in GAMBAR.items():
        assert src in tex, src
        tex = tex.replace("{" + src + "}", "{" + dst + "}")
        shutil.copy(HERE / src, OUT / dst)
    # komentar internal (bahasa Indonesia, path repo) tidak ikut dikirim
    tex = tex[tex.index("\\documentclass"):]
    tex = "\n".join(l for l in tex.splitlines() if not l.lstrip().startswith("%")) + "\n"
    assert "../" not in tex, "masih ada path ../ di naskah"
    (OUT / "main.tex").write_text(tex)
    for src, dst in ((P2 / "angka.tex", "angka.tex"), (P2 / "jurnal/angka_jurnal.tex", "angka_jurnal.tex"),
                     (P2 / "refs.bib", "refs.bib"), (P2 / "jurnal/refs_tambahan.bib", "refs_tambahan.bib")):
        isi = "\n".join(l for l in src.read_text().splitlines() if not l.lstrip().startswith("%"))   # tanpa catatan internal
        (OUT / dst).write_text(isi + "\n")
    # Online Resource 1 (CI alarm per pita detak). Springer meminta identitas artikel di setiap berkas suplemen.
    judul = re.search(r"\\title\{(.+?)\}", tex, re.S).group(1).replace("\n", " ")
    kepala = [f"# Online Resource 1 for: {judul}",
              "# Journal: Health Information Science and Systems",
              "# Author: Muhammad Farhan Al Hasan, School of Computing, Telkom University, Bandung, Indonesia; farhanlhsn@gmail.com",
              "# Content: fraction of windows at each heart-rate band classified AF or AFL by P2 and D-1, with 95% bootstrap CIs over",
              "#   subjects or records (2,000 resamples, seed 2026); values behind Table A1 (five bands) and Fig. 3 (band '>=120 (Fig. 3)'). AFPDB: presumed AF-free;",
              "#   SVDB: no rhythm labels (excluded from cross-dataset counts)."]
    (OUT / "ESM_1.csv").write_text("\n".join(kepala) + "\n" + (P2 / "jurnal/ESM_1.csv").read_text())
    assert "Online Resource 1" in tex
    # kompilasi di folder datar (bukti bahwa paket berdiri sendiri)
    for cmd in (["pdflatex", "-interaction=nonstopmode", "main.tex"], ["bibtex", "main"],
                ["pdflatex", "-interaction=nonstopmode", "main.tex"], ["pdflatex", "-interaction=nonstopmode", "main.tex"]):
        r = subprocess.run(cmd, cwd=OUT, capture_output=True, text=True)
        if r.returncode != 0 and cmd[0] != "bibtex":
            sys.exit(f"Gagal: {' '.join(cmd)}\n{r.stdout[-2000:]}")
    log = (OUT / "main.log").read_text(errors="ignore")
    peringatan = [l for l in log.splitlines() if "Warning" in l or l.startswith("!")]
    for f in OUT.iterdir():                                          # buang berkas antara, simpan .bbl
        if f.suffix in (".aux", ".log", ".out", ".blg", ".fls", ".fdb_latexmk"):
            f.unlink()
    zp = HERE / ("submisi_hiss_draf.zip" if draf else "submisi_hiss.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(OUT.iterdir()):
            z.write(f, f.name)
    print(f"{len(list(OUT.iterdir()))} berkas di {OUT.relative_to(P2.parents[1])}, zip: {zp.name}")
    print("Peringatan LaTeX:", peringatan or "tidak ada")


if __name__ == "__main__":
    main(draf="--draf" in sys.argv)
