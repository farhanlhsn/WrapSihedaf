"""
ambil_layar.py — tangkapan layar alur pengguna SiHEDAF Web untuk manual penggunaan HKI.

Butuh stack web yang sedang berjalan (branch `web`: `docker compose up -d`, atau service dijalankan manual) dan
Playwright + Chromium (`pip install playwright && playwright install chromium`, atau `--chromium <executable>`).
Simulator wristband dari monorepo dinyalakan oleh skrip ini dengan ritme yang sesuai tiap pengukuran.

    python hki/sihedaf_web/ambil_layar.py --web ../WrapSihedaf-web            # semua langkah, database kosong
    python hki/sihedaf_web/ambil_layar.py --web ../WrapSihedaf-web --mulai riwayat

Selain PNG, setiap gambar mencatat ke aset/layar/layar.json: ukuran viewport, kotak POTONGAN (bagian yang dibahas
manual) dan kotak elemen yang diberi PENANDA bernomor, semuanya dalam piksel CSS. Kotak diambil dari elemen halaman
(bukan diukur manual), jadi tetap tepat bila tampilan berubah. build_manual.py memotong dan menggambar penanda.

Akun yang dibuat adalah akun uji fiktif di stack lokal (domain .test), bukan data pengguna. Tautan atur ulang kata sandi
diambil dari Mailpit (`--mailpit`, bawaan Docker Compose) atau dari log auth-service (`--log-auth`, bila SMTP_HOST
kosong auth-service menulis tautannya ke log).
"""
import argparse
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "aset/layar"
META = OUT / "layar.json"
STATE = HERE / "_build/sesi.json"          # cookie sesi, supaya langkah bisa dilanjutkan

AKUN = {"nama": "Budi Santoso", "email": "budi.santoso@sihedaf.test", "sandi": "Sihedaf#2026"}
DEVICE = "24:6F:28:A1:B2:C3"               # Device ID ditulis seperti MAC di stiker; server menyimpannya tanpa pemisah
DEVICE_ID = DEVICE.replace(":", "")
LAYAR = {"width": 1440, "height": 900}
PONSEL = {"width": 390, "height": 844}

# "derau" terakhir: rekaman tak terbaca tidak ikut riwayat/laporan (antarmuka menghitungnya sebagai normal di ringkasan)
# "cepat" (irama teratur ±130 bpm → hasil AFL + catatan takikardia) juga di akhir, supaya riwayat tetap contoh biasa
LANGKAH = ["publik", "akun", "perangkat", "normal", "af", "riwayat", "profil", "reset", "ponsel", "cepat", "derau"]

TANPA_SCROLLBAR = ("document.addEventListener('DOMContentLoaded', () => { const s = document.createElement('style');"
                   "s.textContent = 'html{scrollbar-width:none} ::-webkit-scrollbar{display:none}';"
                   "document.head.appendChild(s); });")


class Simulator:
    """Wristband virtual dari monorepo (tools/device-simulator)."""

    def __init__(self, web: Path, gateway: str):
        self.script = web / "tools/device-simulator/simulator.py"
        self.gateway = gateway
        self.proc = None

    def nyala(self, ritme: str, speed: float = 3.0):
        self.mati()
        self.proc = subprocess.Popen(
            [sys.executable, str(self.script), "--gateway", self.gateway, "--device", DEVICE, "--rhythm", ritme,
             "--speed", str(speed), "--poll-interval", "2"],
            stdout=open(HERE / "_build/simulator.log", "a"), stderr=subprocess.STDOUT)
        time.sleep(3)

    def mati(self):
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            self.proc.wait(10)
        self.proc = None


def _kotak(loc):
    """Kotak elemen (x, y, w, h) relatif viewport, piksel CSS. Gagal keras bila elemen tidak ada."""
    loc.wait_for(state="visible", timeout=15_000)
    b = loc.bounding_box()
    assert b, f"elemen tanpa kotak: {loc}"
    return [round(b["x"], 1), round(b["y"], 1), round(b["width"], 1), round(b["height"], 1)]


def _gabung(kotak, pad):
    x0 = min(k[0] for k in kotak) - pad
    y0 = min(k[1] for k in kotak) - pad
    x1 = max(k[0] + k[2] for k in kotak) + pad
    y1 = max(k[1] + k[3] for k in kotak) + pad
    return [round(x0, 1), round(y0, 1), round(x1 - x0, 1), round(y1 - y0, 1)]


def foto(page, nama, potong=(), penanda=(), pad=18, elemen=None):
    """Simpan PNG viewport (atau satu elemen) + kotak potongan dan penanda ke layar.json.
    potong: daftar locator yang digabung jadi satu kotak; penanda: daftar (locator, posisi) dengan posisi
    kiri/kanan/atas/bawah/dalam (letak bulatan nomor terhadap elemen)."""
    page.wait_for_timeout(700)                  # animasi masuk selesai
    path = OUT / f"{nama}.png"
    vp = page.viewport_size
    asal = [0.0, 0.0]
    if elemen is not None:
        k = _kotak(elemen)
        asal = k[:2]
        vp = {"width": k[2], "height": k[3]}
        elemen.screenshot(path=str(path))
    else:
        page.screenshot(path=str(path))
    geser = lambda k: [round(k[0] - asal[0], 1), round(k[1] - asal[1], 1), k[2], k[3]]   # noqa: E731
    data = {"lebar": vp["width"], "tinggi": vp["height"],
            "potong": geser(_gabung([_kotak(l) for l in potong], pad)) if potong else None,
            "penanda": [{"kotak": geser(_kotak(l)), "posisi": pos} for l, pos in penanda]}
    meta = json.loads(META.read_text()) if META.exists() else {}
    meta[nama] = data
    META.write_text(json.dumps(meta, indent=1, sort_keys=True))
    print("  ✓", path.name, f"(potong={bool(potong)}, penanda={len(penanda)})", flush=True)


def tautan_reset(a, email):
    """Tautan atur ulang kata sandi terbaru untuk email ini: dari Mailpit atau dari log auth-service."""
    for _ in range(20):
        if a.log_auth:
            for baris in reversed(Path(a.log_auth).read_text().splitlines()):
                if '"link"' in baris and email in baris:
                    return json.loads(baris)["link"]
        else:
            daftar = json.load(urllib.request.urlopen(f"{a.mailpit}/api/v1/messages"))["messages"]
            for m in daftar:
                if any(t.get("Address") == email for t in m.get("To", [])):
                    teks = json.load(urllib.request.urlopen(f"{a.mailpit}/api/v1/message/{m['ID']}"))["Text"]
                    return re.search(r"https?://\S+reset-password\?token=\S+", teks).group(0)
        time.sleep(1)
    raise RuntimeError("tautan atur ulang kata sandi tidak ditemukan")


def ukur(page, sim, ritme, nama, tunggu_s=150):
    """Satu sesi rekam: simulator menyala dengan ritme tertentu, Mulai Monitoring, tunggu jendela hasil."""
    sim.nyala(ritme)
    page.goto("/dashboard")
    page.wait_for_load_state("networkidle")
    tombol = page.get_by_role("button", name="Mulai Monitoring")
    tombol.wait_for(timeout=30_000)
    page.wait_for_function("b => !b.disabled", arg=tombol.element_handle(), timeout=30_000)
    tombol.click()
    page.get_by_role("button", name="Hentikan Monitoring").wait_for(timeout=30_000)
    if ritme == "normal":
        page.wait_for_timeout(12_000)
        kartu = page.locator("#monitor")
        foto(page, "06_dashboard_merekam", potong=[kartu],
             penanda=[(page.locator('[aria-label^="Lama perekaman"]'), "kanan"),
                      (page.get_by_role("button", name="Hentikan Monitoring"), "kanan")])
    dialog = page.get_by_role("dialog")
    dialog.wait_for(timeout=tunggu_s * 1000)
    page.wait_for_timeout(1500)
    penanda = [(dialog.get_by_role("heading").first, "kiri"),
               (dialog.get_by_text("Keyakinan AI", exact=True), "kiri")]
    if ritme == "af":
        penanda.append((dialog.get_by_role("link", name="Buat laporan dokter"), "kiri"))
    if ritme == "tachy":                         # catatan irama cepat-teratur dari peringatan takikardia_teratur
        penanda = [(dialog.get_by_role("heading").first, "kiri"),
                   (dialog.get_by_role("note").filter(has_text="cepat dan teratur"), "kiri")]
    foto(page, f"{nama}_modal", potong=[dialog], penanda=penanda if ritme != "noise" else [])
    dialog.get_by_role("button", name="Tutup").first.click()
    page.wait_for_timeout(800)
    if ritme == "af":
        foto(page, f"{nama}_dashboard",
             penanda=[(page.locator("main h1, section h1").first, "kiri"),
                      (page.get_by_role("heading", name="Notifikasi"), "kiri")])
    else:
        foto(page, f"{nama}_dashboard")
    sim.mati()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--web", type=Path, required=True, help="folder monorepo web (branch `web`)")
    ap.add_argument("--frontend", default="http://localhost:3000")
    ap.add_argument("--gateway", default="http://localhost:8000")
    ap.add_argument("--mailpit", default="http://localhost:8025")
    ap.add_argument("--log-auth", help="log auth-service (bila SMTP_HOST kosong); menggantikan Mailpit")
    ap.add_argument("--mulai", choices=LANGKAH, default=LANGKAH[0])
    ap.add_argument("--hanya", choices=LANGKAH)
    ap.add_argument("--chromium", help="executable browser berbasis Chromium (bawaan: Chromium milik Playwright)")
    a = ap.parse_args()
    from playwright.sync_api import sync_playwright

    OUT.mkdir(parents=True, exist_ok=True)
    STATE.parent.mkdir(parents=True, exist_ok=True)
    jalan = [a.hanya] if a.hanya else LANGKAH[LANGKAH.index(a.mulai):]
    sim = Simulator(a.web.resolve(), a.gateway)

    with sync_playwright() as p:
        args = ["--hide-scrollbars"]
        browser = (p.chromium.launch(executable_path=a.chromium, args=args) if a.chromium
                   else p.chromium.launch(args=args))
        umum = dict(base_url=a.frontend, locale="id-ID", timezone_id="Asia/Jakarta",
                    reduced_motion="reduce")                       # animasi langsung di keadaan akhir
        opsi = dict(umum, viewport=LAYAR, device_scale_factor=2)
        if STATE.exists() and jalan[0] not in ("publik", "akun"):
            opsi["storage_state"] = str(STATE)
        ctx = browser.new_context(**opsi)
        ctx.add_init_script(TANPA_SCROLLBAR)
        page = ctx.new_page()
        page.set_default_timeout(30_000)

        def form(judul):
            return [page.get_by_role("heading", name=judul, exact=True), page.locator("form").first]

        try:
            for langkah in jalan:
                print("»", langkah, flush=True)
                if langkah == "publik":
                    page.goto("/")
                    page.wait_for_load_state("networkidle")
                    foto(page, "01_beranda",
                         penanda=[(page.get_by_role("link", name="Daftar", exact=True).first, "bawah"),
                                  (page.get_by_role("link", name="Masuk", exact=True).first, "bawah")])
                    page.goto("/lupa-kata-sandi")
                    foto(page, "15_lupa_sandi", potong=form("Lupa Kata Sandi"))

                elif langkah == "akun":
                    page.goto("/register")
                    page.get_by_placeholder("Masukkan nama lengkap").fill(AKUN["nama"])
                    page.get_by_placeholder("Masukkan email").fill(AKUN["email"])
                    page.get_by_placeholder("Buat kata sandi").fill(AKUN["sandi"])
                    page.get_by_placeholder("Masukkan ulang kata sandi").fill(AKUN["sandi"])
                    foto(page, "02_daftar", potong=form("Daftar Akun"))
                    page.get_by_role("button", name="Daftar", exact=True).click()
                    page.wait_for_timeout(2500)          # akun yang sudah ada: tetap lanjut ke halaman masuk
                    page.goto("/login")
                    page.get_by_placeholder("Masukkan email").fill(AKUN["email"])
                    page.get_by_placeholder("Masukkan kata sandi").fill(AKUN["sandi"])
                    foto(page, "03_masuk", potong=form("Masuk ke Akun"),
                         penanda=[(page.get_by_role("link", name="Lupa kata sandi?"), "kanan")])
                    page.get_by_role("button", name="Masuk", exact=True).click()
                    # akun baru → hubungkan perangkat; akun yang wristband-nya sudah terikat → dashboard
                    page.wait_for_url(re.compile(r"/(hubungkan-perangkat|dashboard)"))
                    ctx.storage_state(path=str(STATE))

                elif langkah == "perangkat":
                    sim.nyala("normal")              # wristband menyala → tercatat di server lewat poll
                    page.goto("/hubungkan-perangkat")
                    page.get_by_placeholder("308398DC47BC").fill(DEVICE_ID)
                    foto(page, "04_hubungkan_perangkat", potong=form("Hubungkan Perangkat"))
                    page.get_by_role("button", name="Hubungkan").first.click()
                    page.wait_for_url("**/dashboard**")
                    page.wait_for_load_state("networkidle")
                    # pesan "Perangkat berhasil terhubung" ditunggu hilang supaya tidak menutupi bagian atas
                    page.get_by_text("Perangkat berhasil terhubung").first.wait_for()
                    page.mouse.move(700, 600)
                    page.get_by_text("Perangkat berhasil terhubung").first.wait_for(state="hidden", timeout=20_000)
                    foto(page, "05_dashboard_awal",
                         penanda=[(page.get_by_role("navigation", name="Navigasi dashboard"), "kanan"),
                                  (page.get_by_label("Langkah menjalankan analisis pertama"), "kiri"),
                                  (page.get_by_role("button", name="Mulai Monitoring"), "kanan"),
                                  (page.get_by_role("heading", name="Notifikasi"), "kanan"),
                                  (page.get_by_role("link", name=re.compile("^Buka profil")), "kiri")])
                    ctx.storage_state(path=str(STATE))
                    sim.mati()

                elif langkah == "normal":
                    ukur(page, sim, "normal", "07_hasil_normal")
                elif langkah == "af":
                    ukur(page, sim, "af", "08_hasil_af")
                elif langkah == "derau":
                    ukur(page, sim, "noise", "09_hasil_tidak_terbaca")
                elif langkah == "cepat":
                    ukur(page, sim, "tachy", "09b_hasil_cepat_teratur")

                elif langkah == "riwayat":
                    page.goto("/riwayat")
                    page.wait_for_load_state("networkidle")
                    foto(page, "10_riwayat",
                         penanda=[(page.get_by_role("button", name="Pilih rentang tanggal"), "kiri"),
                                  (page.get_by_role("link", name="Buat laporan dokter"), "bawah"),
                                  (page.get_by_role("heading", name="Ringkasan sepanjang waktu"), "kiri"),
                                  (page.get_by_role("button", name=re.compile("^Lihat detail analisis")).first,
                                   "kiri")])
                    page.get_by_role("button", name="Pilih rentang tanggal").click()
                    kal = page.get_by_role("dialog", name="Pilih rentang tanggal")
                    foto(page, "10b_riwayat_kalender", potong=[kal], pad=10)
                    page.keyboard.press("Escape")
                    page.wait_for_timeout(500)
                    page.get_by_role("button", name=re.compile("^Lihat detail analisis")).first.click()  # terbaru = AF
                    dialog = page.get_by_role("dialog")
                    foto(page, "11_detail_riwayat", potong=[dialog])
                    page.goto("/riwayat/laporan")
                    page.wait_for_load_state("networkidle")
                    page.set_viewport_size({"width": LAYAR["width"], "height": 2400})   # laporan utuh, tidak terpotong
                    page.wait_for_timeout(900)
                    foto(page, "12_laporan_dokter", elemen=page.locator("article").first)
                    page.set_viewport_size(LAYAR)

                elif langkah == "profil":
                    page.goto("/profil")
                    page.wait_for_load_state("networkidle")
                    page.set_viewport_size({"width": LAYAR["width"], "height": 1500})   # semua tindakan akun terlihat
                    page.wait_for_timeout(600)
                    foto(page, "13_profil",
                         penanda=[(page.get_by_role("link", name="Edit Profil"), "kanan"),
                                  (page.get_by_role("group", name=re.compile("Ukuran teks")), "kiri"),
                                  (page.get_by_role("button", name="Ubah kata sandi"), "kiri"),
                                  (page.get_by_role("button", name="Keluar akun"), "kiri")])
                    grup = page.get_by_role("group", name=re.compile("Ukuran teks"))
                    grup.get_by_text("Besar", exact=True).click()
                    foto(page, "13b_ukuran_teks", potong=[grup], pad=8)
                    grup.get_by_text("Normal", exact=True).click()   # kembalikan, supaya gambar lain tidak ikut besar
                    page.set_viewport_size(LAYAR)
                    page.get_by_role("button", name="Ubah kata sandi").first.click()
                    dialog = page.get_by_role("dialog")
                    foto(page, "14_ubah_sandi", potong=[dialog])

                elif langkah == "reset":
                    tamu = browser.new_context(**dict(umum, viewport=LAYAR, device_scale_factor=2))
                    tamu.add_init_script(TANPA_SCROLLBAR)
                    tp = tamu.new_page()
                    tp.goto(f"{a.frontend}/lupa-kata-sandi")
                    tp.get_by_placeholder("Masukkan email").fill(AKUN["email"])
                    tp.get_by_role("button", name=re.compile("Kirim")).click()
                    tp.wait_for_timeout(2500)
                    tp.goto(tautan_reset(a, AKUN["email"]))
                    tp.wait_for_load_state("networkidle")
                    judul = tp.get_by_role("heading", name="Buat Kata Sandi Baru")   # tautan sah (bukan "Minta Tautan Baru")
                    foto(tp, "15b_buat_sandi_baru", potong=[judul, tp.locator("form").first])
                    tamu.close()

                elif langkah == "ponsel":
                    sim.nyala("normal")              # wristband menyala, supaya kartu status menunjukkan Terhubung
                    m = browser.new_context(**dict(umum, viewport=PONSEL, device_scale_factor=3, is_mobile=True,
                                                   has_touch=True, storage_state=str(STATE)))
                    m.add_init_script(TANPA_SCROLLBAR)
                    mp = m.new_page()
                    mp.goto(f"{a.frontend}/dashboard")
                    mp.wait_for_load_state("networkidle")
                    foto(mp, "16_ponsel_dashboard",
                         penanda=[(mp.get_by_role("button", name="Tampilkan sidebar"), "bawah")])
                    mp.get_by_role("button", name="Tampilkan sidebar").click()
                    mp.get_by_role("navigation", name="Navigasi dashboard").wait_for()
                    foto(mp, "17_ponsel_menu")
                    m.close()
                    sim.mati()
        finally:
            sim.mati()
            browser.close()


if __name__ == "__main__":
    main()
