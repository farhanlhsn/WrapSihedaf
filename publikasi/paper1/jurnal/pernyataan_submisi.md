# Bahan sistem submisi Physiological Measurement, paper 1 (draf, 2 Desember 2026)

Penulis tunggal (pemilik repo). IOP memakai review **double-anonymous**: nama, afiliasi, dan pernyataan etik diisi di sistem submisi,
bukan di PDF. Teks di bawah dalam bahasa Inggris supaya bisa langsung ditempel. Bagian dalam kurung siku harus diputuskan pemilik
repo.

## 1. Pernyataan etik

> This study is a secondary analysis of the publicly available, de-identified MIT-BIH Atrial Fibrillation Database (PhysioNet). No
> new data were collected and no human participants were contacted. [According to the policy of the author's institution,
> secondary analysis of public de-identified data does not require separate ethical approval.]

Sama seperti paper 2: tanyakan ke komisi etik kampus apakah perlu surat pembebasan (*exemption letter*).

## 2. Penggunaan AI generatif

Sudah ada di naskah ("Declaration of generative AI use"), ditulis sesuai pemakaian sebenarnya (Claude untuk kode, referensi, dan draf;
ChatGPT untuk review draf konferensi). Sesuaikan bila ada pemakaian lain.

## 3. Cover letter (poin)

- Naskah ini belum pernah diterbitkan atau dikirim ke mana pun. Draf versi konferensi yang lebih pendek pernah disiapkan, tetapi tidak
  dikirim.
- Ada naskah terkait dari penulis yang sama yang sedang direview di *Health Information Science and Systems*. Naskah itu menguji
  model yang sama pada sinus takikardia (stres-tes lintas 14 dataset), sedangkan naskah ini membahas evaluasi di AFDB. Isinya tidak
  tumpang tindih: naskah itu tidak mengulang dekomposisi maupun perbandingan konfigurasi, dan naskah ini tidak memuat uji
  sinus takikardia. Dalam versi anonim, naskah itu dirujuk sebagai "Anonymous (2026)". [Sebutkan judulnya di cover letter; editor
  boleh tahu.]
- Kontribusi: dekomposisi dengan model tetap, inflasi tanpa kebocoran pasien, 16 konfigurasi dengan uji berpasangan, bias nested
  sepenuhnya, kerapuhan karena satu pasien, jebakan `StratifiedGroupKFold`, dan daftar periksa 7 butir.
- Kesesuaian dengan PMEA: validasi metode yang sudah ada dan metodologi pengukuran (evaluasi detektor AF berbasis RR, front-end 50 Hz).
- Tidak ada pendanaan dan konflik kepentingan [konfirmasi]. Jalur publikasi: langganan (tanpa biaya open access).

## 4. Sebelum submit

- [ ] Baca naskah dari awal (`paper1_jurnal_draft.pdf`).
- [ ] Nama, afiliasi, ORCID, dan email korespondensi diisi di sistem (bukan di PDF).
- [ ] Pernyataan etik (butir 1).
- [ ] Keputusan rilis kode (repositori anonim saat submisi, atau setelah diterima).
- [x] *Author guidelines* PMEA (dicek 2 Desember 2026): abstrak terstruktur ≤ 250 kata (kini ±240), *research paper* ≤ ±8.000
      kata (isi ±6.700), sitasi Harvard. Pedoman SAGER (seks/gender) tidak relevan: data publik tanpa analisis per jenis kelamin.
- [ ] Cek terakhir apakah gambar harus diunggah terpisah di sistem submisi.
- [ ] Bangun ulang angka dan PDF (lihat README), lalu render dan lihat semua halaman.
- [ ] Pastikan versi PMEA paper 2 (`../../paper2/jurnal/`) **tidak** dikirim ke PMEA selama paper 1 di sana. Cadangan paper 2 bila
      HISS menolak: BSPC.
