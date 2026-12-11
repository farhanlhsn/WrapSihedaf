# Paper 2 untuk Health Information Science and Systems (HISS), koleksi "Toward Trustworthy and Generalizable AI in Healthcare"

Disiapkan 29 November 2026 atas keputusan pemilik repo. Tenggat koleksi: **29 November 2026** (zona waktu tidak disebut). Halaman
koleksi: <https://link.springer.com/collections/gjccefcbej>. HISS hybrid: pilih **jalur langganan** setelah diterima (tanpa APC;
open access £2.690 / USD 4.090).

Naskah ini turunan dari versi PMEA (`../jurnal/main.tex`); isi ilmiahnya sama. Yang berbeda hanya aturan HISS:
- abstrak terstruktur Purpose/Methods/Results/Conclusion, ±241 kata (batas 150–250);
- 6 kata kunci;
- sitasi angka `[n]`;
- paper 1 (masih direview) hanya disebut di teks, tidak ada di daftar pustaka;
- "Statements and Declarations" sebelum daftar pustaka;
- penggunaan AI dicatat di Methods §2.7;
- halaman judul bernama (bukan anonim).

| Berkas | Isi |
|---|---|
| `main.tex` | Naskah HISS. Isian merah `\isi{...}` = **[DIISI PENULIS]** |
| `latexmkrc` | BIBINPUTS ke `..` dan `../jurnal` |
| `kemas.py` | Membuat folder datar `kirim/` (tanpa `../`, tanpa komentar internal), mengompilasinya, lalu membuat zip. Menolak berjalan bila isian masih kosong, kecuali dengan `--draf` |
| `kirim/`, `submisi_hiss.zip` | Paket unggahan: `main.tex` (angka.tex dan angka_jurnal.tex sudah disatukan ke dalamnya, karena sistem Springer tidak menerima `.tex` sebagai LaTeX Supporting File), `Fig1–4.pdf`, `refs*.bib`, `main.bbl`, `main.pdf`, `ESM_1.pdf` (Online Resource 1: CI alarm per pita detak, PDF karena sistem Springer menolak CSV; unggah sebagai *Supplementary Material*) |
| `cover_letter.md` | Draf cover letter (bahasa Inggris) |

## Langkah sebelum klik "Submit"

1. Lengkapi semua `\isi{...}` di `main.tex` (12 tempat):
   - nama penulis, afiliasi, email korespondensi, ORCID;
   - ucapan terima kasih;
   - Funding, Competing interests, Author contributions;
   - konfirmasi etik dan pilihan Code availability;
   - konfirmasi paragraf penggunaan AI (§2.7).
2. **Minta persetujuan semua penulis**, termasuk pembimbing. Ini syarat HISS: mengirim naskah berarti semua penulis setuju.
3. Kemas: `python publikasi/paper2/hiss/kemas.py`, lalu buka `kirim/main.pdf` dan periksa setiap halaman.
4. Di sistem submisi (tombol "Submit manuscript" di halaman jurnal/koleksi):
   - jenis naskah: Research article;
   - pada *Additional Information*: "Does this manuscript belong to a special issue/collection?" → **Yes** → pilih koleksi
     "Toward Trustworthy and Generalizable AI in Healthcare";
   - unggah `submisi_hiss.zip` (atau berkasnya satu per satu, sesuai permintaan sistem) dan `main.pdf`;
   - tempel cover letter;
   - isi deklarasi di formulir sistem dengan isi yang sama seperti di naskah.
5. Setelah diterima nanti: pilih **subscription** (bukan open access).

## Yang sengaja belum dikerjakan

Analisis tambahan yang diminta review internal (batas detak, keterpisahan RR, detektor RR independen) dan deposit rancangan dengan cap
waktu publik. Ini disiapkan untuk tahap revisi. Batasannya sudah ditulis terbuka di naskah.

## Status

- **29 November 2026: dikirim** ke Health Information Science and Systems, koleksi *Toward Trustworthy and Generalizable AI in
  Healthcare*. Status awal: *Under consideration* (Version 1, private; dipantau lewat dashboard Research Square).
- Selama naskah diproses HISS, versi PMEA (`../jurnal/`) **tidak** dikirim ke jurnal lain.
- Bahan revisi yang sudah diantisipasi: pemilihan bias nested untuk hasil AFDB, evaluasi episode sebelum cek kualitas, detektor RR
  independen yang sudah terbit, dan mitigasi batas detak.
- **10 Desember 2026: ditolak tanpa review** (desk reject; editor: data AF PhysioNet tidak cukup, kurang bukti aplikasi
  klinis). Dialihkan ke BSPC: [../bspc/README.md](../bspc/README.md).
