"""Web Kedai Kopi kotok - Flask

Jalankan:
    pip install flask
    python app.py
Lalu buka http://127.0.0.1:5000
"""
from datetime import datetime

from flask import (Flask, Response, flash, redirect, render_template_string,
                   request, session, url_for)

app = Flask(__name__)
app.secret_key = "naufal123"  # ganti sebelum dipublikasikan

KATEGORI = ["Kopi", "Non-Kopi", "Camilan"]

MENU = [
    {"id": 1, "nama": "Kopi Susu Gula Aren", "harga": 22000, "kategori": "Kopi",
     "desc": "Espresso, susu segar, gula aren cair"},
    {"id": 2, "nama": "Americano", "harga": 18000, "kategori": "Kopi",
     "desc": "Double shot espresso, air panas"},
    {"id": 3, "nama": "Flat White", "harga": 26000, "kategori": "Kopi",
     "desc": "Espresso dengan susu steam yang tipis"},
    {"id": 4, "nama": "V60 Manual Brew", "harga": 28000, "kategori": "Kopi",
     "desc": "Biji single origin pilihan barista hari ini"},
    {"id": 5, "nama": "Cold Brew", "harga": 25000, "kategori": "Kopi",
     "desc": "Diseduh dingin 16 jam, disajikan dengan es"},
    {"id": 6, "nama": "Matcha Latte", "harga": 27000, "kategori": "Non-Kopi",
     "desc": "Matcha Jepang, susu, sedikit madu"},
    {"id": 7, "nama": "Teh Tarik", "harga": 20000, "kategori": "Non-Kopi",
     "desc": "Teh hitam pekat, susu kental manis"},
    {"id": 8, "nama": "Cokelat Panas", "harga": 24000, "kategori": "Non-Kopi",
     "desc": "Cokelat batangan leleh, susu hangat"},
    {"id": 9, "nama": "Pisang Goreng Keju", "harga": 18000, "kategori": "Camilan",
     "desc": "Pisang kepok, keju parut, susu kental"},
    {"id": 10, "nama": "Roti Bakar Cokelat", "harga": 20000, "kategori": "Camilan",
     "desc": "Roti tebal, selai cokelat, mentega"},
    {"id": 11, "nama": "Croissant Mentega", "harga": 25000, "kategori": "Camilan",
     "desc": "Dipanggang pagi hari, terbatas"},
]
MENU_BY_ID = {m["id"]: m for m in MENU}
PESANAN = []  # disimpan di memori; ganti dengan database untuk produksi


@app.template_filter("rupiah")
def rupiah(n):
    return "Rp" + f"{n:,}".replace(",", ".")


def baca_keranjang():
    baris, total = [], 0
    for item_id, qty in session.get("cart", {}).items():
        m = MENU_BY_ID.get(int(item_id))
        if m:
            sub = m["harga"] * qty
            total += sub
            baris.append({"m": m, "qty": qty, "sub": sub})
    return baris, total


@app.route("/")
def home():
    baris, total = baca_keranjang()
    jumlah = sum(b["qty"] for b in baris)
    return render_template_string(PAGE, menu=MENU, kategori=KATEGORI,
                                  baris=baris, total=total, jumlah=jumlah)


@app.post("/ubah/<int:item_id>")
def ubah(item_id):
    if item_id in MENU_BY_ID:
        delta = 1 if request.form.get("aksi") == "tambah" else -1
        cart = session.get("cart", {})
        qty = cart.get(str(item_id), 0) + delta
        if qty > 0:
            cart[str(item_id)] = qty
        else:
            cart.pop(str(item_id), None)
        session["cart"] = cart
    return redirect(url_for("home") + "#nota")


@app.post("/pesan")
def pesan():
    baris, total = baca_keranjang()
    nama = request.form.get("nama", "").strip()
    meja = request.form.get("meja", "").strip()
    if not baris:
        flash("Keranjang masih kosong. Pilih menu dulu.", "error")
    elif not nama or not meja:
        flash("Isi nama dan nomor meja dulu.", "error")
    else:
        PESANAN.append({"waktu": datetime.now().strftime("%H:%M"),
                        "nama": nama, "meja": meja, "total": total,
                        "item": [(b["m"]["nama"], b["qty"]) for b in baris]})
        session.pop("cart", None)
        flash(f"Pesanan atas nama {nama} untuk meja {meja} sudah dikirim ke dapur.", "ok")
    return redirect(url_for("home") + "#nota")


ADMIN_USER = "admin"
ADMIN_PASSWORD = "naufal123"  


@app.route("/admin")
def admin():
    auth = request.authorization
    if not auth or auth.username != ADMIN_USER or auth.password != ADMIN_PASSWORD:
        return Response("Login diperlukan.", 401,
                        {"WWW-Authenticate": 'Basic realm="Admin Kedai"'})
    return render_template_string(ADMIN_PAGE, pesanan=list(reversed(PESANAN)))


ADMIN_PAGE = """<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="refresh" content="15">
<title>Pesanan masuk</title>
<style>
  body { font: 1rem/1.5 system-ui, sans-serif; margin: 0; padding: 1.5rem; background: #f4f5f4; color: #1d2a26; }
  h1 { margin-top: 0; }
  .kartu { background: #fff; border-left: 6px solid #1f3a34; padding: 1rem 1.25rem; margin-bottom: 1rem; border-radius: 4px; }
  .kartu h2 { margin: 0 0 .25rem; font-size: 1.1rem; }
  .kartu ul { margin: .5rem 0; padding-left: 1.2rem; }
  .total { font-weight: 600; }
  .kosong { color: #6b6a60; }
</style>
</head>
<body>
  <h1>Pesanan masuk ({{ pesanan|length }})</h1>
  <p class="kosong">Halaman ini memuat ulang sendiri setiap 15 detik.</p>
  {% for p in pesanan %}
    <div class="kartu">
      <h2>Meja {{ p.meja }} · {{ p.nama }} · {{ p.waktu }}</h2>
      <ul>{% for nama, qty in p["item"] %}<li>{{ qty }}× {{ nama }}</li>{% endfor %}</ul>
      <div class="total">Total {{ p.total | rupiah }}</div>
    </div>
  {% else %}
    <p class="kosong">Belum ada pesanan.</p>
  {% endfor %}
</body>
</html>"""


PAGE = """<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kedai Kopi kotok</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Caveat+Brush&family=Figtree:wght@400;600&display=swap" rel="stylesheet">
<style>
  :root {
    --papan: #1f3a34; --kapur: #f1efe4; --kapur-redup: #b9c7bf;
    --kuning: #f4c95d; --merah: #f2a5a0; --nota: #fbfaf5; --tinta: #1d2a26;
  }
  * { box-sizing: border-box; }
  body { margin: 0; background: var(--papan); color: var(--kapur);
         font: 400 1.05rem/1.5 "Figtree", system-ui, sans-serif; }
  a, button, input { font: inherit; }
  :focus-visible { outline: 3px solid var(--kuning); outline-offset: 2px; }
  .wrap { max-width: 1100px; margin: 0 auto; padding: 2rem 1.25rem 4rem; }
  header { padding: 2.5rem 0 2rem; }
  h1 { font: 400 clamp(3.2rem, 11vw, 7rem)/0.95 "Caveat Brush", cursive;
       margin: 0; color: var(--kuning); }
  header p { margin: .75rem 0 0; max-width: 34rem; color: var(--kapur-redup); }
  .layout { display: grid; gap: 2.5rem; grid-template-columns: 1fr; }
  @media (min-width: 900px) { .layout { grid-template-columns: 1.6fr 1fr; align-items: start; } }
  h2 { font: 400 2.2rem/1 "Caveat Brush", cursive; margin: 2rem 0 1rem; color: var(--merah); }
  h2:first-child { margin-top: 0; }
  .item { display: flex; align-items: baseline; gap: .6rem; }
  .item + .item { margin-top: 1rem; }
  .nama { font-weight: 600; }
  .titik { flex: 1; border-bottom: 2px dotted var(--kapur-redup); transform: translateY(-.3rem); min-width: 1rem; }
  .harga { font-weight: 600; }
  .desc { margin: .1rem 0 0; font-size: .95rem; color: var(--kapur-redup); }
  .tambah { margin-left: .5rem; background: transparent; color: var(--kuning);
            border: 2px solid var(--kuning); border-radius: 999px; padding: .15rem .9rem; cursor: pointer; }
  .tambah:hover { background: var(--kuning); color: var(--papan); }
  .kiri { flex: 1; }
  /* Nota */
  #nota { background: var(--nota); color: var(--tinta); padding: 1.5rem; border-radius: 4px;
          position: sticky; top: 1rem; }
  #nota h2 { color: var(--tinta); margin: 0 0 1rem; }
  .baris { display: flex; justify-content: space-between; gap: .75rem; padding: .5rem 0;
           border-bottom: 1px dashed #c9c6b8; }
  .qty { display: inline-flex; align-items: center; gap: .4rem; }
  .qty button { width: 1.8rem; height: 1.8rem; border-radius: 50%; border: 1px solid var(--tinta);
                background: transparent; cursor: pointer; line-height: 1; }
  .qty button:hover { background: var(--tinta); color: var(--nota); }
  .total { display: flex; justify-content: space-between; font-weight: 600; font-size: 1.2rem; margin: 1rem 0; }
  label { display: block; font-size: .9rem; margin-top: .75rem; }
  input[type=text] { width: 100%; padding: .55rem .7rem; border: 1px solid #a9a698;
                     border-radius: 4px; background: #fff; color: var(--tinta); }
  .kirim { width: 100%; margin-top: 1.1rem; padding: .75rem; border: 0; border-radius: 4px;
           background: var(--papan); color: var(--kapur); font-weight: 600; cursor: pointer; }
  .kirim:hover { background: #2a4d44; }
  .pesan { padding: .7rem .9rem; border-radius: 4px; margin-bottom: 1rem; font-size: .95rem; }
  .pesan.ok { background: #dcefd9; } .pesan.error { background: #f7d9d5; }
  .kosong { color: #6b6a60; margin: 0 0 1rem; }
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>Kedai Kopi Senja</h1>
    <p>Buka setiap hari, 08.00 sampai 22.00. Pilih menu, kirim pesanan dari meja Anda, kami antar.</p>
  </header>

  <div class="layout">
    <main>
      {% for k in kategori %}
        <h2>{{ k }}</h2>
        {% for m in menu if m.kategori == k %}
          <div class="item">
            <div class="kiri">
              <div style="display:flex; align-items:baseline; gap:.6rem">
                <span class="nama">{{ m.nama }}</span>
                <span class="titik"></span>
                <span class="harga">{{ m.harga | rupiah }}</span>
              </div>
              <p class="desc">{{ m.desc }}</p>
            </div>
            <form method="post" action="{{ url_for('ubah', item_id=m.id) }}">
              <input type="hidden" name="aksi" value="tambah">
              <button class="tambah" aria-label="Tambah {{ m.nama }} ke nota">Tambah</button>
            </form>
          </div>
        {% endfor %}
      {% endfor %}
    </main>

    <aside id="nota">
      <h2>Nota pesanan</h2>
      {% for kategori_pesan, isi in get_flashed_messages(with_categories=true) %}
        <div class="pesan {{ kategori_pesan }}" role="status">{{ isi }}</div>
      {% endfor %}

      {% if baris %}
        {% for b in baris %}
          <div class="baris">
            <div>
              <div>{{ b.m.nama }}</div>
              <div class="qty">
                <form method="post" action="{{ url_for('ubah', item_id=b.m.id) }}">
                  <input type="hidden" name="aksi" value="kurang">
                  <button aria-label="Kurangi {{ b.m.nama }}">−</button>
                </form>
                <span>{{ b.qty }}</span>
                <form method="post" action="{{ url_for('ubah', item_id=b.m.id) }}">
                  <input type="hidden" name="aksi" value="tambah">
                  <button aria-label="Tambah {{ b.m.nama }}">+</button>
                </form>
              </div>
            </div>
            <div>{{ b.sub | rupiah }}</div>
          </div>
        {% endfor %}
        <div class="total"><span>Total</span><span>{{ total | rupiah }}</span></div>
      {% else %}
        <p class="kosong">Belum ada pesanan. Tekan Tambah pada menu yang Anda mau.</p>
      {% endif %}

      <form method="post" action="{{ url_for('pesan') }}">
        <label for="nama">Nama</label>
        <input type="text" id="nama" name="nama" autocomplete="name">
        <label for="meja">Nomor meja</label>
        <input type="text" id="meja" name="meja" inputmode="numeric">
        <button class="kirim">Kirim pesanan</button>
      </form>
    </aside>
  </div>
</div>
</body>
</html>"""

if __name__ == "__main__":
    app.run(host="10.5.0.153", port=5000)
