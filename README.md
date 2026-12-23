# Website H. Jusuf Alat Pesta

Website statis (HTML/CSS/JS, tanpa framework) untuk jasa sewa tenda dan perlengkapan acara sejak 1992, fokus acara perusahaan, instansi, dan sekolah di Jabodetabek & Karawang.

## Halaman
| File | Isi |
|---|---|
| `index.html` | Beranda: hero "2.000+ Event Besar Ditangani Sejak 1992", layanan korporat, katalog, klien, portofolio, pernikahan |
| `tentang.html` | Profil, fakta (1992 / 30+ / 2.000+), kapasitas & kesiapan operasional, alasan memilih, cara sewa, area layanan |
| `katalog.html` | Perlengkapan utama + wishlist, "juga tersedia", layanan pendukung (ikon), pilihan warna, paket |
| `portofolio.html` | Galeri foto (filter, lightbox, tampilkan lebih banyak) dan video galeri |
| `faq.html` | Pertanyaan umum (+ schema FAQPage) |
| `kontak.html` | Form cek tanggal (kirim via WhatsApp atau email), alamat, peta |
| `404.html` | Halaman tidak ditemukan (noindex) |

> **Sumber angka:** "2.000+ event besar", "sejak 1992", dan "30+ tahun" berasal dari brief Eda tanggal 2026-12-18 (data pemilik usaha). Jangan mengubah atau menambah angka/statistik tanpa konfirmasi pemilik.

## Cara mengedit
Jangan edit file `.html` di root. File itu hasil build dan akan tertimpa. Edit sumbernya di `src/`, lalu jalankan build.

| Ingin mengubah | Edit file |
|---|---|
| Produk katalog (`utama` = berfoto besar, `tersedia` = kartu kecil) | `src/data/katalog.json` |
| Foto portofolio (urutan = urutan tampil) | `src/data/portofolio.json` (+ file di `assets/img/`) |
| Foto cuplikan portofolio di beranda | `TEASER_IMAGES` di `tools/build.py` |
| Video galeri | `src/data/video.json` (+ file di `assets/video/`) |
| Reel Instagram di video galeri | `src/data/instagram.json` (link reel + poster `assets/video/ig-*.webp`, maks. 3 agar pas dengan kotak profil) |
| Pertanyaan umum (`"draft": true` = belum dikonfirmasi pemilik: tampil di preview, disembunyikan di build final. Hapus tanda draft setelah dikonfirmasi) | `src/data/faq.json` |
| Kalimat klien | `src/partials/trust.html` (hanya kalimat yang disetujui pemilik) |
| Menu, logo, footer, alamat | `src/partials/header.html`, `src/partials/footer.html` |
| Meta, Open Graph, schema bisnis | `src/partials/head.html` |
| Isi tiap halaman | `src/pages/*.html` |
| Nomor WhatsApp, email, Instagram/TikTok/Facebook | bagian `CONFIG` di `js/main.js` |
| Warna & tampilan | `css/style.css` (bagian *Design tokens*) |

Gambar: simpan sebagai WebP (maks. 1600 px). Bila lebar > 1000 px, sediakan juga versi `nama-800.webp`; build otomatis menambah `srcset`, `width`, dan `height`.

## Build
```bash
# Preview GitHub Pages (noindex, agar Google tidak mengindeks salinan)
python tools/build.py --preview

# Rilis di domain asli hjusufalatpesta.com (boleh diindeks Google)
python tools/build.py
```
Build juga menulis `sitemap.xml` dan `robots.txt`, serta mengingatkan bila ada jawaban FAQ yang masih draft.

## Tracking (Google Tag Manager & konversi Google Ads)
GTM `GTM-KN2DBQ4W` (container yang sama dengan situs lama) dipasang **satu kali** di `src/partials/head.html`.
Jangan tambah gtag `AW-…` langsung di HTML; semua tag diatur dari GTM agar konversi tidak dobel.

Yang disediakan situs untuk GTM:
| Konversi | Cara mendeteksi di GTM |
|---|---|
| Klik WhatsApp | Trigger *Click – Just Links*, Click URL berisi `wa.me` atau `api.whatsapp.com` |
| Klik telepon | Trigger *Click – Just Links*, Click URL diawali `tel:` |
| Form Cek Tanggal terkirim | Trigger *Custom Event* `cek_tanggal_terkirim` (hanya kirim via WhatsApp, `form_method = whatsapp`) |

Semua link WhatsApp sudah berisi URL `wa.me` di HTML (diisi saat build dari `WHATSAPP` di `tools/build.py`,
harus sama dengan `CONFIG.whatsapp` di `js/main.js`). Tombol "Kirim via WhatsApp" di formulir adalah tombol
submit, jadi hanya terhitung sebagai konversi form, bukan klik WhatsApp.

Di GTM: tambahkan tag **Conversion Linker** (trigger All Pages). Pada tag konversi, tambahkan syarat
`Page Hostname` sama dengan `hjusufalatpesta.com` agar klik di preview GitHub Pages tidak ikut terhitung.

## Yang di-upload ke hosting
Upload hanya: `*.html`, `sitemap.xml`, `robots.txt`, `favicon.ico`, `css/`, `js/`, `assets/`.
Folder `src/`, `tools/`, `gambar/`, `logs/` tidak perlu di-upload.
Pastikan hosting memakai `404.html` sebagai halaman tidak ditemukan.
