# Website H. Jusuf Alat Pesta

Website statis (HTML/CSS/JS, tanpa framework) untuk jasa sewa tenda & alat pesta di Jabodetabek & Karawang.

## Halaman
| File | Isi |
|---|---|
| `index.html` | Beranda: hero, ringkasan katalog, layanan, portofolio terbaru, ulasan |
| `tentang.html` | Profil bisnis, alasan memilih, cara sewa, area layanan |
| `katalog.html` | Semua perlengkapan + wishlist, pilihan warna, paket |
| `portofolio.html` | Galeri foto (filter + lightbox) dan video galeri |
| `faq.html` | Pertanyaan umum |
| `kontak.html` | Form cek tanggal (terkirim ke WhatsApp), alamat, peta |

## Cara mengedit
Jangan edit file `.html` di root. File itu hasil build dan akan tertimpa. Edit sumbernya di `src/`, lalu jalankan build:

```bash
python tools/build.py
```

| Ingin mengubah | Edit file |
|---|---|
| Harga / deskripsi produk | `src/data/katalog.json` |
| Foto portofolio | `src/data/portofolio.json` (+ file di `assets/img/`) |
| Video galeri | `src/data/video.json` (+ file di `assets/video/`) |
| Menu, logo, footer, alamat | `src/partials/header.html`, `src/partials/footer.html` |
| Isi tiap halaman | `src/pages/*.html` |
| Nomor WhatsApp, link Instagram/TikTok/Facebook | bagian `CONFIG` di `js/main.js` |
| Warna & tampilan | `css/style.css` (bagian *Design tokens*) |

## Yang di-upload ke hosting
Upload hanya: `*.html`, `css/`, `js/`, `assets/`.
Folder `src/`, `tools/`, `gambar/`, `logs/` tidak perlu di-upload.
