# DESIGN.md — Sewa Tenda (H. Jusuf Alat Pesta)

> **Status: DISETUJUI Eda 2026-12-22.** Semua token sudah dipasang di `css/style.css` (branch `design-tokens`).
> Kolom **Status** di tabel mencatat asal token: **ada** = sudah ada sebelum migrasi; **usulan** = ditambahkan lewat migrasi 2026-12-22.
> Sumber token: `css/style.css` blok `:root`; font dimuat di `src/partials/head.html`.
> Acuan aturan: `RULES AND PERSONA/rules/02-STANDAR-WEB.md` §3.
> Semua halaman dan revisi wajib memakai token di bawah. Ubah file ini hanya dengan persetujuan Eda.

Stack: HTML/CSS/JS statis. Sumber HTML di `src/pages/` dan `src/partials/`, data di `src/data/*.json`, dibangun oleh `tools/build.py`. Satu-satunya stylesheet adalah `css/style.css`.

**Arah desain:** editorial, tenang, dan korporat. Navy dan biru diambil dari logo, merah hanya untuk garis aksen tipis (swoosh logo). Sudut tajam (tanpa radius) mengikuti kesan rangka tenda dan panggung. Foto acara asli menjadi elemen visual utama, tanpa ilustrasi atau ikon dekoratif.

## 1. Warna

### Merek & netral
| Token | Nilai | Peran | Status |
|---|---|---|---|
| `--c-navy` | `#0f2a4f` | permukaan gelap: hero, footer, tombol utama | ada |
| `--c-navy-2` | `#1a3a66` | hover tombol gelap | ada |
| `--c-blue` | `#2f6bc0` | link, aksen, cincin fokus (5,3:1 di atas putih) | ada |
| `--c-red` | `#e0435a` | garis aksen tipis saja, jangan untuk teks kecil (4,1:1) | ada |
| `--c-logo` | `#3a7bd5` | biru persis logo, khusus wordmark besar | ada |
| `--c-ink` | `#17202c` | heading dan teks utama | ada |
| `--c-text` | `#333a45` | teks paragraf | ada |
| `--c-muted` | `#556070` | teks sekunder (6,4:1 di atas putih, 5,9:1 di atas `--c-soft`) | ada |
| `--c-line` | `#e1e5ea` | garis pemisah tipis | ada |
| `--c-line-strong` | `#cfd6df` | garis judul seksi, pembatas yang lebih tegas. Menggantikan `#cfd6df`, `#c8d0da` | usulan |
| `--c-field` | `#8592a3` | border input dan checkbox (3,2:1, memenuhi WCAG 1.4.11). Menggantikan `#c5cdd8` (1,6:1, gagal) | usulan |
| `--c-soft` | `#f4f6f9` | latar seksi lembut | ada |
| `--c-surface-2` | `#e3e8ef` | latar placeholder foto dan kotak isi. Menggantikan `#e3e8ef`, `#eef1f5`, `#dfe6f0` | usulan |
| `--c-frame` | `#e4e9f0` | bingkai foto | ada |
| `--c-white` | `#ffffff` | latar halaman, teks di atas navy | ada |
| `--c-on-navy-muted` | `#c9d6e8` | teks sekunder di atas navy (9,7:1) | usulan |
| `--c-on-navy-accent` | `#9fc2f0` | eyebrow hero dan aksen di atas navy (7,8:1) | usulan |

### Status
| Token | Nilai | Peran | Kontras | Status |
|---|---|---|---|---|
| `--c-danger` | `#b42318` | pesan error form, border field error | 6,6:1 di atas putih | usulan (nilai sudah dipakai) |
| `--c-success` | `#17834a` | teks atau ikon berhasil | 4,8:1 di atas putih | usulan |
| `--c-warning` | `#b54708` | peringatan (belum dipakai, disiapkan) | 5,4:1 di atas putih | usulan |
| `--c-wa` / `--c-wa-hover` | `#1f9d55` / `#17834a` | khusus tombol WhatsApp (ikon putih 3,5:1, cukup untuk ikon) | — | usulan (nilai sudah dipakai) |

### Overlay
| Token | Nilai | Peran | Status |
|---|---|---|---|
| `--c-scrim` | `rgba(10,25,48,.5)` | latar belakang drawer dan lightbox | usulan |
| `--c-tint` / `--c-tint-hover` | `rgba(15,42,79,.18)` / `rgba(15,42,79,.32)` | lapisan di atas poster video | usulan |
| `--c-on-navy-line` | `rgba(255,255,255,.22)` | garis dan border di atas navy (footer, tombol terang) | usulan |

## 2. Tipografi
| Peran | Font | Bobot |
|---|---|---|
| Display / heading (`--f-display`) | Cinzel, cadangan `"Times New Roman", serif` | 400, 500, 600 |
| Body / UI (`--f-body`) | Montserrat, cadangan `system-ui, sans-serif` | 400, 500, 600, 700 |

Maksimal 2 font, tanpa font mono. Body `16px`, line-height `1.7`, panjang baris paragraf maksimal sekitar 70 karakter (`max-width` 720–760px).

### Type scale (usulan token)
Saat ini ada 25 ukuran berbeda. Usulan: digabung menjadi 6 ukuran teks dan 5 ukuran heading.

| Token | Nilai | Pemakaian | Menggantikan |
|---|---|---|---|
| `--fs-label` | `11px` | label huruf kapital kecil (badge, keterangan di HP). **Batas bawah: tidak boleh lebih kecil** | `9.5px`, `10.5px`, `11px` |
| `--fs-xs` | `12px` | tombol, filter, keterangan foto/video | `11.5px`, `12px`, `12.5px` |
| `--fs-sm` | `13px` | menu, teks kecil | `13px`, `13.5px` |
| `--fs-md` | `14px` | teks kartu, footer, form hint | `14px`, `14.5px` |
| `--fs-lead` | `15px` | paragraf pengantar seksi | `15px`, `15.5px` |
| `--fs-body` | `16px` | paragraf, input form (minimal 16px di HP) | `16px` |
| `--fs-h4` | `clamp(17px, 1.9vw, 22px)` | judul kartu, paket | `17px`–`22px` |
| `--fs-h3` | `clamp(22px, 2.4vw, 27px)` | judul seksi kecil | `.section-title--sm` |
| `--fs-h2` | `clamp(26px, 3vw, 34px)` | judul seksi | `.section-title` |
| `--fs-h1` | `clamp(32px, 3.5vw, 48px)` | judul hero halaman | `.hero__title` |
| `--fs-display` | `clamp(30px, 4.4vw, 52px)` | angka besar (facts, kapasitas) | `30px`–`52px` |

Huruf kapital kecil memakai `letter-spacing` `.08em`–`.18em`. Heading Cinzel selalu huruf kapital.

## 3. Spacing (usulan token, kelipatan 4)
| Token | `--s-1` | `--s-2` | `--s-3` | `--s-4` | `--s-5` | `--s-6` | `--s-8` | `--s-10` | `--s-12` | `--s-14` | `--s-16` | `--s-20` | `--s-24` |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Nilai | 4 | 8 | 12 | 16 | 20 | 24 | 32 | 40 | 48 | 56 | 64 | 80 | 96 |

- Nilai lama di luar skala dibulatkan ke yang terdekat: 6→8, 10→12, 14→16, 18→20, 22→24, 28→32, 30→32, 36→40, 44→48, 52→56, 72→80, 88→96.
- Jarak dekat (4–16) untuk elemen yang berhubungan. Jarak lega (40–96) untuk awal bagian baru.
- Tetap seperti sekarang: `--container: 1180px`, `--gutter: clamp(20px, 4vw, 40px)`, `--section-y: clamp(64px, 9vw, 112px)`, `--header-h: 96px` (76px di HP), lebar sempit `820px`.
- `44px` bukan spacing. Nilai ini adalah tinggi minimum area sentuh (`--tap: 44px`, usulan).
- Z-index: `--z-header: 30`, `--z-float: 40`, `--z-drawer: 50`, `--z-toast: 60` (ada).

## 4. Radius (maksimal 3, usulan token)
| Token | Nilai | Pemakaian |
|---|---|---|
| `--r-0` | `0` | default untuk semua tombol, kartu, input, dan foto (sudut tajam = ciri desain) |
| `--r-circle` | `50%` | elemen bulat: swatch warna, tombol putar video, ikon sosial footer, tombol WhatsApp |

Cukup 2 nilai. Jangan menambah radius kecil (4–12px) karena akan mengubah karakter desain.

## 5. Shadow (maksimal 3, usulan token)
| Token | Nilai | Pemakaian |
|---|---|---|
| `--shadow-focus` | `0 0 0 1px var(--c-blue)` | penegas fokus input |
| `--shadow-float` | `0 4px 14px rgba(15,42,79,.18)` | tombol WhatsApp melayang |

Kartu dan foto tidak memakai shadow. Kedalaman cukup dari bingkai (`--c-frame`) dan garis.

## 6. Motion
| Token | Nilai | Pemakaian | Status |
|---|---|---|---|
| `--ease` | `cubic-bezier(.2, .7, .2, 1)` (ease-out) | semua transisi UI | ada |
| `--t-press` | `140ms` | tekan atau hover tombol, link, filter | usulan |
| `--t-fast` | `180ms` | dropdown, overlay video, perubahan warna | ada |
| `--t-drawer` | `240ms` | drawer wishlist, menu HP, lightbox | usulan (nilai sudah dipakai) |
| `--t-hero` | `1.2s` | crossfade slide hero (dekoratif) | usulan (nilai sudah dipakai) |

- Hanya animasikan `transform`, `opacity`, dan warna. Jangan memakai `transition: all` atau `ease-in`, dan jangan animasi dari `scale(0)`.
- `prefers-reduced-motion` sudah ada dan mematikan semua animasi.

## 7. Komponen inti & varian yang diizinkan
| Komponen | Kelas | Varian |
|---|---|---|
| Tombol | `.btn` | default (navy), `--outline`, `--dark`, `--light`, `--ghost-light`; ukuran `--sm`, `--block`. Minimal 44px tinggi |
| Tombol ikon | `.icon-btn` | satu varian, area sentuh 44px |
| Header & navigasi | `.header`, `.nav` | desktop dan menu HP |
| Kartu katalog | `.card` | `--compact` (rasio foto 4/3), default (rasio sesuai data) |
| Paket | `.package` | satu varian |
| Feature (foto + teks) | `.feature`, `.frame` | `--reverse`, `.frame--left` |
| Form | `.field`, `.check`, `.form__actions` | state default, fokus, error |
| FAQ | `.faq` | satu varian (`details`/`summary`) |
| Galeri & video | `.gallery`, `.video`, `.video--ig`, `.ig-tile` | poster 9/16 untuk semua video |
| Fakta & kapasitas | `.facts`, `.capacity`, `.spec` | — |
| CTA band, footer, WhatsApp melayang, drawer, lightbox, toast | `.cta-band`, `.footer`, `.wa-float`, `.drawer`, `.lightbox` | satu varian masing-masing |

Ikon: satu set SVG sprite di `src/partials/header.html`, `viewBox 0 0 24 24`, stroke `1.6`–`1.8`, ukuran `.icon` 20px (`--lg` 28px).

Rasio gambar: hero beranda 4/5 (poster berteks, tidak boleh terpotong; permintaan Eda 2026-12-22), hero halaman dalam mengikuti layar, galeri 1/1, kartu 4/3 atau sesuai data, video 9/16.

## 8. Migrasi 2026-12-22 (selesai)
Hasil:
- Semua hex di komponen sudah diganti token. Satu-satunya hex yang tersisa ada di ikon panah `select` (data URL SVG, tidak bisa memakai `var()`).
- Semua `font-size` memakai token `--fs-*`. Di HP, `--fs-h1` di-override menjadi `clamp(28px, 8vw, 34px)`.
- Spacing tetap memakai `px` hanya untuk nilai fluid di dalam `clamp()` (jarak grid besar, padding hero/CTA/form; ujung-ujungnya sudah mengikuti skala), offset 1–3px, dan margin negatif label kartu (`-30px`).
- Label kartu katalog: latar `--c-surface-2`, hover `--c-line-strong` (sebelumnya `#eef1f5` → `#e3e8ef`).
- Belum ber-token (transparansi khusus, menunggu keputusan bila perlu): teks putih transparan di atas navy (`rgba(255,255,255,.55/.6/.82/.85/.88)`), lapisan hero halaman `.62`, gradien keterangan galeri, latar lightbox `.95`, ikon putar `.35`, badge video `.78`.

### Temuan sebelum migrasi (arsip)
1. **Border input `#c5cdd8` kontrasnya 1,6:1.** WCAG 1.4.11 meminta minimal 3:1 untuk batas kontrol form. Diganti `--c-field` (`#8592a3`). Ini satu-satunya perubahan yang terlihat secara visual.
2. 12 hex dan sekitar 7 `rgba()` ditulis langsung di komponen. Semuanya diganti token di bagian 1.
3. 25 ukuran font langsung diganti type scale di bagian 2. Ukuran `9.5px` dan `10.5px` naik ke `11px`.
4. Spacing px langsung diganti skala di bagian 3. Selisih maksimal 4px, jadi tampilan hampir tidak berubah.
5. Durasi `240ms` dan `1.2s` dijadikan token.

Cara kerja migrasi:
- Screenshot sebelum dan sesudah di 375px dan 1440px untuk semua halaman.
- Commit di branch terpisah.
- Push hanya setelah Eda setuju.

## 9. Keputusan yang diminta dari Eda
- [x] Setujui token warna tambahan, termasuk warna status dan overlay (bagian 1)
- [x] Setujui type scale 11 token dengan batas bawah 11px (bagian 2)
- [x] Setujui skala spacing dan aturan pembulatannya (bagian 3)
- [x] Setujui radius 2 nilai dan shadow 2 level (bagian 4–5)
- [x] Setujui token motion (bagian 6)
- [x] Status diubah menjadi "DISETUJUI Eda 2026-12-22", migrasi bagian 8 dijalankan
