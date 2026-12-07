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


def buat_esm_pdf(judul, csv_teks):
    """Online Resource 1 sebagai PDF (identitas artikel + tabel CI per pita detak), dikompilasi di folder sementara."""
    import csv
    rows = list(csv.DictReader(csv_teks.splitlines()))
    pita = {"<100": "$<$100", ">=140": "$\\geq$140", ">=120 (Fig. 3)": "$\\geq$120$^{\\dagger}$"}
    catat = {"": "", "single unit: between-unit uncertainty not estimable": "a",
             "degenerate: all resampled units gave the same value; not a precise estimate": "b"}
    PENDEK = {"AFPDB (presumed AF-free by design, no rhythm labels)": "AFPDB (presumed AF-free)"}
    baris, sebelum = [], None
    for r in rows:
        if sebelum is not None and r["dataset"] != sebelum:
            baris.append("\\midrule")
        sebelum = r["dataset"]
        ci = "NA" if r["ci95_low"] == "NA" else f"{100 * float(r['ci95_low']):.1f}--{100 * float(r['ci95_high']):.1f}"
        baris.append(" & ".join([PENDEK.get(r["dataset"], r["dataset"]), pita.get(r["heart_rate_band_bpm"], r["heart_rate_band_bpm"]), r["system"],
                                 f"{int(r['non_af_windows']):,}", f"{int(r['units']):,}", f"{100 * float(r['alarm_fraction']):.1f}", ci,
                                 catat[r["ci_note"]]]) + " \\\\")
    tex = r"""\documentclass[10pt,a4paper]{article}
\usepackage[margin=2cm]{geometry}
\usepackage[T1]{fontenc}
\usepackage{lmodern,booktabs,longtable}
\pdfinfoomitdate=1
\pdftrailerid{}
\begin{document}
\noindent{\large\textbf{Online Resource 1}}\\[4pt]
\textbf{Article:} """ + judul + r"""\\
\textbf{Journal:} Health Information Science and Systems\\
\textbf{Author:} Muhammad Farhan Al Hasan, School of Computing, Telkom University, Bandung, Indonesia;
corresponding author e-mail: farhanlhsn@gmail.com

\medskip\noindent Fraction of windows without an AF or AFL label, by heart-rate band, classified AF or AFL by the reference RR-interval
classifier (P2) and the waveform gate (D-1), with 95\% percentile bootstrap confidence intervals over subjects or records
(2{,}000 resamples, seed 2026). These are the values behind Table A1 (five bands) and Fig.~3 (pooled band marked $\dagger$).
AFPDB has no rhythm annotations and is presumed AF-free by design; SVDB has beat annotations only, so its rhythm is not verified
and it is excluded from cross-dataset counts. D-1 was not run on Chapman.

\small
\begin{longtable}{@{}l l l r r r r c@{}}
\toprule
Dataset & Band (bpm) & System & Windows & Units & Alarm (\%) & 95\% CI (\%) & Note \\
\midrule
\endhead
\bottomrule
\endfoot
""" + "\n".join(baris) + r"""
\end{longtable}
\noindent Note a: a single unit; between-unit uncertainty cannot be estimated (CI not reported). Note b: zero-width bootstrap
interval; all resampled units gave the same value, which does not indicate precision.
\end{document}
"""
    tmp = OUT / "_esm"
    tmp.mkdir()
    (tmp / "ESM_1.tex").write_text(tex)
    for _ in range(2):
        r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "ESM_1.tex"], cwd=tmp, capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit("Gagal membuat ESM_1.pdf\n" + r.stdout[-2000:])
    shutil.copy(tmp / "ESM_1.pdf", OUT / "ESM_1.pdf")
    shutil.rmtree(tmp)


def main(draf=False):
    tex = (HERE / "main.tex").read_text()
    sisa = len(re.findall(r"\\isi\{", tex))                          # isian yang belum dilengkapi
    if sisa > 0 and not draf:
        sys.exit(f"Masih ada {sisa} isian [DIISI PENULIS] di hiss/main.tex. Lengkapi dulu, atau jalankan dengan --draf.")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    # angka.tex dan angka_jurnal.tex disatukan ke main.tex: sistem Springer tidak menerima .tex sebagai LaTeX Supporting File
    def tanpa_komentar(path):
        return "\n".join(l for l in path.read_text().splitlines() if not l.lstrip().startswith("%"))
    for inp, src in (("\\input{../angka.tex}", P2 / "angka.tex"), ("\\input{../jurnal/angka_jurnal.tex}", P2 / "jurnal/angka_jurnal.tex")):
        assert tex.count(inp) == 1, inp
        tex = tex.replace(inp, tanpa_komentar(src))
    for src, dst in GAMBAR.items():
        assert src in tex, src
        tex = tex.replace("{" + src + "}", "{" + dst + "}")
        shutil.copy(HERE / src, OUT / dst)
    # komentar internal (bahasa Indonesia, path repo) tidak ikut dikirim
    tex = tex[tex.index("\\documentclass"):]
    tex = "\n".join(l for l in tex.splitlines() if not l.lstrip().startswith("%")) + "\n"
    assert "../" not in tex, "masih ada path ../ di naskah"
    (OUT / "main.tex").write_text(tex)
    assert "\\input{" not in tex, "masih ada \\input di naskah"
    for src, dst in ((P2 / "refs.bib", "refs.bib"), (P2 / "jurnal/refs_tambahan.bib", "refs_tambahan.bib")):
        isi = "\n".join(l for l in src.read_text().splitlines() if not l.lstrip().startswith("%"))   # tanpa catatan internal
        (OUT / dst).write_text(isi + "\n")
    # Online Resource 1 (CI alarm per pita detak). Springer meminta identitas artikel di setiap berkas suplemen.
    judul = re.search(r"\\title\{(.+?)\}", tex, re.S).group(1).replace("\n", " ")
    buat_esm_pdf(judul, (P2 / "jurnal/ESM_1.csv").read_text())       # sistem Springer tidak menerima CSV untuk suplemen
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
