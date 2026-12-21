# DESIGN.md — Sewa Tenda (H. Jusuf Alat Pesta)

> **Status: DRAFT** — diekstrak otomatis dari kode pada 2026-12-21, belum direview Eda.
> Sumber token: `css/style.css:8-40` (blok `:root`); font dimuat di `src/partials/head.html:27-29`.
> Acuan aturan: `RULES AND PERSONA/rules/02-STANDAR-WEB.md` §3.
> Semua halaman dan revisi wajib memakai token di bawah. Ubah file ini hanya dengan persetujuan Eda.

Stack: HTML/CSS/JS statis. Sumber HTML di `src/pages/` dan `src/partials/` (head, header, footer, reviews, trust), data di `src/data/*.json`. Tidak ada sumber CSS di `src/`; satu-satunya stylesheet adalah `css/style.css`. Arah desain (komentar style.css:1-5): editorial, tenang, premium; warna merek diturunkan dari logo. Total 12 token warna.

## Warna
| Nama token | Nilai | Peran | Sumber |
|---|---|---|---|
| `--c-navy` | `#0f2a4f` | permukaan gelap: hero, footer, tombol | style.css:10 |
| `--c-navy-2` | `#1a3a66` | hover tombol gelap | style.css:11 |
| `--c-blue` | `#2f6bc0` | biru logo untuk link, aksen, fokus (komentar: kontras 5.3:1 di atas putih) | style.css:12 |
| `--c-red` | `#e0435a` | garis swoosh logo, hanya aksen tipis | style.css:13 |
| `--c-logo` | `#3a7bd5` | biru persis logo, hanya wordmark besar | style.css:14 |
| `--c-ink` | `#17202c` | teks utama (body) (disimpulkan, style.css:50) | style.css:17 |
| `--c-text` | `#333a45` | teks paragraf (disimpulkan) | style.css:18 |
| `--c-muted` | `#556070` | teks sekunder (komentar: kontras 6.4:1) | style.css:19 |
| `--c-line` | `#e1e5ea` | garis (disimpulkan) | style.css:20 |
| `--c-soft` | `#f4f6f9` | latar lembut (disimpulkan) | style.css:21 |
| `--c-frame` | `#e4e9f0` | bingkai foto (disimpulkan) | style.css:22 |
| `--c-white` | `#ffffff` | latar halaman dan teks di atas navy | style.css:23 |

Status success / warning / danger: Belum ditentukan sebagai token (tidak ditemukan di `:root`). Nilai langsung di komponen: error `#b42318` (style.css:513-514), WhatsApp `#1f9d55` / hover `#17834a` (style.css:584, 587).

## Tipografi
| Peran | Font | Sumber |
|---|---|---|
| heading / display | Cinzel (400, 500, 600), cadangan `"Times New Roman", serif` | style.css:25; head.html:29 |
| body | Montserrat (400, 500, 600, 700), cadangan `system-ui, sans-serif` | style.css:26; head.html:29 |
| mono | Belum ditentukan (tidak ditemukan di kode) | — |

Type scale: tidak ada token; ukuran ditulis langsung per kelas. Yang ditemukan: body `16px` / line-height `1.7` (style.css:47-49); `.hero__title` `clamp(32px, 3.5vw, 48px)` (169); `.section-title` `clamp(26px, 3vw, 34px)` (201); `.section-title--sm` `clamp(22px, 2.4vw, 27px)` (204); `.package__title` `22px` (281); `.btn` `12.5px` uppercase (88); `.nav__link` `13px` (133); `.field input` `16px` (501).

## Spacing
Tidak ada skala spacing; token yang ada:
- `--container: 1180px`, `--gutter: clamp(20px, 4vw, 40px)`, `--section-y: clamp(64px, 9vw, 112px)`, `--header-h: 96px` (style.css:28-31).
- Lebar sempit `.container--narrow` `820px` (style.css:79).
- Z-index: `--z-header: 30`, `--z-float: 40`, `--z-drawer: 50`, `--z-toast: 60` (style.css:36-39).

## Radius
Belum ditentukan sebagai token. Nilai di kode: `0` (`.btn` style.css:90; `.field input` 502) dan `50%` (lingkaran: style.css:268, 439, 563, 583).

## Shadow
Belum ditentukan sebagai token. Nilai langsung: `0 0 0 1px var(--c-blue)` (fokus input, style.css:512) dan `0 4px 14px rgba(0,0,0,.18)` (`.wa-float`, style.css:584).

## Motion
- Easing: `--ease: cubic-bezier(.2, .7, .2, 1)` (style.css:33).
- Durasi: `--t-fast: 180ms` (style.css:34); drawer `slide-in 240ms` (596); crossfade hero `1.2s ease` (161).
- `prefers-reduced-motion`: ada (style.css:750-753), menyetel `scroll-behavior: auto` dan menekan durasi animasi/transisi menjadi `.01ms`.
- Tidak ditemukan `transition: all` maupun `ease-in`.

## Komponen inti
Tidak ada folder komponen; komponen berupa kelas di `css/style.css` dan potongan HTML di `src/partials/`:
`.btn` (`--sm`, `--block`, `--outline`, `--dark`, `--light`, `--ghost-light`; baris 85-104), `.icon-btn` (106), `.header` + `.nav` (115-143), `.badge` (147), `.card` (`.card__title` 248), `.package` (280-285), `.feature` / `.frame` (296-319), `.field` + `.check` (499-518), `.faq` (532-545), `.cta-band` (553), `.footer` (559-578), `.wa-float` (583), `.drawer` (592-605), `.lightbox` (613-617), `.gallery` (410), `.video` (447), `.ig-tile` (469), `.skip-link` (71), `.visually-hidden` (67).
Partials: `src/partials/head.html`, `header.html`, `footer.html`, `reviews.html`, `trust.html`.

## Temuan yang belum sesuai 02 §3/§4
1. Hex acak di luar token: `#eef1f5` (245), `#e3e8ef` (247, 410, 528), `#cfd6df` (325, 363, 376), `#c8d0da` (340, 532, 533), `#c5cdd8` (502), `#8592a3` (511), `#dfe6f0` (319), `#9fc2f0` (166, 285), `#c9d6e8` (470), `#b42318` (513, 514), `#1f9d55` (584), `#17834a` (587).
2. `rgba(...)` acak di komponen: `rgba(255,255,255,.55/.08/.6/.22)` (103-104, 563, 570), `rgba(15,42,79,.18)` (454), `rgba(10,25,48,.5)` (592), `rgba(0,0,0,.18)` (584); beberapa menyalin `--c-navy` / `--c-white` tanpa token.
3. Warna status (success, warning, danger) tidak ada sebagai token (lihat bagian Warna).
4. Ukuran font ditulis sebagai px literal di hampir semua kelas, tanpa type scale; ada ukuran sangat kecil: `9.5px` (731), `10.5px` (461, 710), `11px` (149, 717, 724).
5. Radius, shadow, dan skala spacing tidak punya token; px literal dipakai langsung (mis. `padding: 0 30px` style.css:87, `gap: 32px` 121).
6. Durasi di luar token: `240ms` (596) dan `1.2s` (161) ditulis langsung, tidak lewat `--t-fast`.

## Perlu keputusan Eda
- Token warna status success, warning, danger.
- Type scale tunggal (ukuran heading dan body) sebagai token.
- Skala spacing kelipatan 4/8.
- Token radius (saat ini hanya 0 dan lingkaran) dan shadow (maksimal 3 level).
- Token motion tambahan (durasi drawer dan crossfade hero).
- Font mono (jika dibutuhkan).
- Penetapan warna netral tambahan (abu-biru `#cfd6df`, `#c8d0da`, `#e3e8ef`, dst.) menjadi token atau diganti dengan token yang ada.
