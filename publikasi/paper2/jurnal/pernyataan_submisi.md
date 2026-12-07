# Bahan sistem submisi Physiological Measurement (draf, 29 November 2026)

IOP memakai review **double-anonymous** secara bawaan. Untuk jurnal double-anonymous, pernyataan etik **tidak** ditaruh di naskah,
melainkan diisi di sistem submisi (ScholarOne). Teks di bawah dalam bahasa Inggris supaya bisa langsung ditempel. Bagian dalam kurung
siku harus diputuskan atau dilengkapi pemilik repo.

## 1. Pernyataan etik (isi di sistem submisi)

> This study is a secondary analysis of publicly available, de-identified electrocardiogram databases (PhysioNet, Zenodo and
> published datasets listed in table 1 of the manuscript). No new data were collected and no human participants were contacted.
> The original studies obtained ethical approval and participant consent as described in their publications. [According to the
> policy of the authors' institution, secondary analysis of public de-identified data does not require separate ethical approval.]

Catatan: tanyakan ke komisi etik kampus apakah mereka mensyaratkan surat pembebasan (*exemption letter*). Kalau ya, kalimat terakhir
diganti dengan nama komisi dan nomor suratnya.

## 2. Pernyataan penggunaan AI generatif (wajib di IOP bila kontribusinya material)

Di naskah ada bagian "Declaration of generative AI use" yang masih kosong. Draf berikut menggambarkan pemakaian yang sebenarnya di
proyek ini; sesuaikan bila ada pemakaian lain.

> During this work the authors used Claude (Anthropic), through the Claude Code tool, to write and run analysis code, to search for
> and check references, and to draft and revise the manuscript text. All analyses run from code reviewed by the authors; every
> number in the manuscript is generated from cached results by scripts that check it against earlier outputs; and the authors
> verified each reference against its source. The authors take full responsibility for the content of the manuscript.

## 3. Ketersediaan data dan kode

Sudah ada di naskah ("Data availability statement"). Keputusan yang masih terbuka: apakah kode dirilis saat submisi (repositori
anonim, mis. lewat anonymous GitHub) atau setelah diterima. Turunan Icentia11k (CC BY-NC-SA) tidak ikut dirilis.

## 4. Cover letter (poin yang perlu disebut)

- Naskah ini bukan versi diperluas dari paper konferensi. Paper terkait (ICIMPACT 2027, *Where did the F1 go?*, sedang direview)
  membahas protokol evaluasi dan perbandingan model di AFDB; naskah ini tidak mengulang perbandingan itu. Dalam versi anonim, paper
  itu dirujuk sebagai "Anonymous (2026)".
- Kontribusi: uji stres sinus takikardia lintas 14 dataset, analisis flutter cepat-teratur di luar AFDB yang dikunci sebelumnya, dan
  biaya setiap mitigasi pada data yang tidak dipakai memilih ambang.
- Semua data publik; tidak ada konflik kepentingan [konfirmasi]; pendanaan [isi atau "none"].
- Jalur publikasi: langganan (tanpa biaya open access).

## 5. Sebelum submit

- [ ] Daftar penulis, afiliasi, ORCID (hanya di sistem, bukan di PDF anonim).
- [ ] Isi bagian "Declaration of generative AI use" di `main.tex`.
- [ ] Keputusan rilis kode.
- [ ] Cek ulang angka: `python publikasi/paper2/jurnal/analisis.py`, `python publikasi/paper2/jurnal/angka_jurnal.py`, lalu kompilasi.
- [ ] Opsional: penilaian klinisi atas 20 strip EKG latihan (rencana_jurnal.md §5 C).
