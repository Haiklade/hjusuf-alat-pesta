"""
Build website statis H. Jusuf Alat Pesta.

Menggabungkan src/partials + src/pages + src/data menjadi file .html siap upload
di folder root project, plus sitemap.xml dan robots.txt. Jalankan dari mana saja:

    python tools/build.py             # versi final (domain hjusufalatpesta.com, boleh diindeks Google)
    python tools/build.py --preview   # versi preview GitHub Pages: disembunyikan dari Google (noindex)

Sintaks di dalam src/pages/*.html:
    <!-- meta
    title: Judul halaman
    description: Deskripsi untuk Google
    nav: tentang            (menu yang aktif; kosongkan untuk beranda)
    preload: assets/img/x.webp
    robots: noindex         (opsional, mis. halaman 404)
    base: site              (opsional, pakai <base href> agar aset tetap benar di URL bertingkat)
    -->
    {{> nama-partial}}      sisipkan src/partials/nama-partial.html
    {{catalog:carousel}}    kartu katalog utama untuk carousel beranda
    {{catalog:grid}}        kartu katalog utama dengan deskripsi
    {{catalog:compact}}     item "juga tersedia" (tenda roder, sarnafil, taman)
    {{gallery:all}}         seluruh foto portofolio (dengan lightbox)
    {{gallery:teaser}}      3 foto pilihan untuk beranda
    {{video:all}}           seluruh video galeri (diputar saat diklik)
    {{instagram:reels}}     kartu reel Instagram + kotak profil (src/data/instagram.json)
    {{faq:list}}            daftar tanya-jawab dari src/data/faq.json
    {{faq:schema}}          data FAQPage untuk Google

Gambar: setiap assets/img/x.webp yang punya pasangan x-800.webp otomatis
mendapat srcset, jadi HP mengunduh versi 800 px.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import sys
from html import escape, unescape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
PARTIALS = SRC / "partials"
PAGES = SRC / "pages"
DATA = SRC / "data"

SITE_URL = "https://hjusufalatpesta.com/"
PREVIEW_BASE = "/hjusuf-alat-pesta/"          # path GitHub Pages untuk versi preview
DEFAULT_PRELOAD = "assets/img/akad-kredit-serut-merah-putih.webp"
DEFAULT_SIZES = "(max-width: 900px) 100vw, 50vw"
# foto portofolio yang tampil di beranda (nama file, dipilih yang tanpa nama klien terbaca)
TEASER_IMAGES = ("roder-layar-led", "roder-seminar", "tenda-merah-putih-kursi-futura")
SMALL_SUFFIX = "-800"

SIZES = {
    "carousel": "(max-width: 640px) 78vw, (max-width: 1024px) 45vw, 360px",
    "grid": "(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 360px",
    "compact": "(max-width: 640px) 100vw, (max-width: 1024px) 50vw, 360px",
    "gallery": "(max-width: 1180px) 33vw, 380px",
    "teaser": "(max-width: 640px) 100vw, 33vw",
}

META_RE = re.compile(r"\A\s*<!--\s*meta\s*(.*?)-->", re.S)
INCLUDE_RE = re.compile(r"\{\{>\s*([\w-]+)\s*\}\}")
TOKEN_RE = re.compile(r"\{\{(catalog|gallery|video|instagram|faq):(\w+)\}\}")
INSTAGRAM_PREFIX = "https://www.instagram.com/"
IMG_RE = re.compile(r"<img\b[^>]*>")
# Nomor WhatsApp juga ada di CONFIG.whatsapp (js/main.js) untuk pesan wishlist & formulir;
# build() menolak jalan bila keduanya berbeda.
WHATSAPP = "6281574900798"
WA_LINK_RE = re.compile(r'<a\b[^>]*\sdata-wa-link="([^"]*)"[^>]*>')
TAG_RE = re.compile(r"<[^>]+>")


def read(path: Path) -> str:
    """Baca file teks UTF-8; hentikan build dengan pesan jelas bila tidak ada."""
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        sys.exit(f"[build] File tidak ditemukan: {path.relative_to(ROOT)}")


def load_json(name: str) -> list[dict] | dict:
    """Muat data JSON dari src/data."""
    try:
        return json.loads(read(DATA / name))
    except json.JSONDecodeError as exc:
        sys.exit(f"[build] JSON tidak valid di src/data/{name}: {exc}")


def parse_meta(source: str) -> tuple[dict[str, str], str]:
    """Pisahkan blok <!-- meta --> dari isi halaman."""
    match = META_RE.match(source)
    if not match:
        return {}, source
    meta = {}
    for line in match.group(1).strip().splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip()
    return meta, source[match.end():]


# ---------- Gambar ----------

def webp_size(rel_path: str) -> tuple[int, int]:
    """Baca lebar & tinggi WebP langsung dari header file (tanpa library tambahan)."""
    file = ROOT / rel_path
    try:
        head = file.read_bytes()[:40]
    except FileNotFoundError:
        sys.exit(f"[build] Gambar tidak ditemukan: {rel_path}")
    if head[:4] != b"RIFF" or head[8:12] != b"WEBP":
        sys.exit(f"[build] Bukan file WebP: {rel_path}")
    kind = head[12:16]
    if kind == b"VP8X":
        return 1 + int.from_bytes(head[24:27], "little"), 1 + int.from_bytes(head[27:30], "little")
    if kind == b"VP8 ":
        return int.from_bytes(head[26:28], "little") & 0x3FFF, int.from_bytes(head[28:30], "little") & 0x3FFF
    if kind == b"VP8L":
        b0, b1, b2, b3 = head[21:25]
        return 1 + (((b1 & 0x3F) << 8) | b0), 1 + (((b3 & 0x0F) << 10) | (b2 << 2) | ((b1 & 0xC0) >> 6))
    sys.exit(f"[build] Format WebP tidak dikenal: {rel_path}")


def small_variant(src: str) -> str | None:
    """Path versi 800 px (x-800.webp) bila ada."""
    if not src.startswith("assets/img/") or not src.endswith(".webp"):
        return None
    small = src[:-5] + SMALL_SUFFIX + ".webp"
    return small if (ROOT / small).is_file() else None


def srcset_for(src: str) -> str | None:
    """Nilai srcset (800 px + ukuran asli) untuk satu gambar."""
    small = small_variant(src)
    if not small:
        return None
    return f"{small} 800w, {src} {webp_size(src)[0]}w"


def img_tag(src: str, alt: str, sizes: str, extra: str = 'loading="lazy"') -> str:
    """Tag <img> lengkap: dimensi asli (mencegah layout shift) + srcset bila ada."""
    w, h = webp_size(src)
    srcset = srcset_for(src)
    responsive = f' srcset="{srcset}" sizes="{sizes}"' if srcset else ""
    return f'<img src="{src}"{responsive} alt="{escape(alt)}" width="{w}" height="{h}" {extra}>'


def add_srcset(html: str) -> str:
    """Lengkapi <img> tulisan tangan: width/height asli (cegah layout shift) dan srcset 800 px."""
    def repl(match: re.Match) -> str:
        tag = match.group(0)
        src = re.search(r'\ssrc="(assets/img/[^"]+\.webp)"', tag)
        if not src:
            return tag
        path = src.group(1)
        extra = ""
        if "width=" not in tag:
            w, h = webp_size(path)
            extra += f' width="{w}" height="{h}"'
        srcset = None if "srcset=" in tag else srcset_for(path)
        if srcset:
            extra += f' srcset="{srcset}"' + ("" if "sizes=" in tag else f' sizes="{DEFAULT_SIZES}"')
        return tag.replace(f'src="{path}"', f'src="{path}"{extra}', 1)
    return IMG_RE.sub(repl, html)


def wa_url(message: str) -> str:
    """URL wa.me dengan pesan ter-encode, sama seperti encodeURIComponent di JS."""
    return f"https://wa.me/{WHATSAPP}?text=" + quote(message, safe="-_.!~*'()")


def add_wa_links(html: str) -> str:
    """Tulis URL wa.me langsung di href link [data-wa-link].

    Link harus sudah berisi wa.me di HTML (bukan "#" yang diisi JS) agar tetap jalan tanpa JS
    dan agar trigger klik GTM "Click URL berisi wa.me" membaca URL yang benar.
    """
    def repl(match: re.Match) -> str:
        tag = match.group(0)
        if 'href="#"' not in tag:
            sys.exit(f"[build] Link data-wa-link harus memakai href=\"#\": {tag[:80]}")
        tag = tag.replace('href="#"', f'href="{escape(wa_url(unescape(match.group(1))))}"', 1)
        return tag[:-1] + ' target="_blank" rel="noopener">'
    return WA_LINK_RE.sub(repl, html)


def preload_link(body: str, src: str) -> str:
    """<link rel=preload> yang cocok dengan srcset gambar pertama (agar tidak unduh dua kali)."""
    tag = next((t for t in IMG_RE.findall(body) if f'src="{src}"' in t), "")
    srcset = re.search(r'srcset="([^"]+)"', tag)
    sizes = re.search(r'sizes="([^"]+)"', tag)
    if srcset and sizes:
        return f'<link rel="preload" as="image" href="{src}" imagesrcset="{srcset.group(1)}" imagesizes="{sizes.group(1)}">'
    return f'<link rel="preload" as="image" href="{src}">'


# ---------- Komponen dari data ----------

def heart_button(item: dict) -> str:
    """Tombol simpan ke wishlist (dipakai semua kartu katalog)."""
    return (
        '<button type="button" class="card__heart" data-wishlist-toggle aria-pressed="false" '
        f'aria-label="Simpan {escape(item["name"])} ke wishlist">'
        '<svg class="icon" aria-hidden="true"><use href="#i-heart"/></svg></button>'
    )


def render_catalog(items: list[dict], variant: str) -> str:
    """Render kartu katalog: 'carousel' (beranda), 'grid' (utama) atau 'compact' (juga tersedia)."""
    if variant not in SIZES or variant in ("gallery", "teaser"):
        sys.exit(f"[build] Varian katalog tidak dikenal: {variant}")
    group = "tersedia" if variant == "compact" else "utama"
    cards = []
    for item in (i for i in items if i.get("group", "utama") == group):
        name = escape(item["name"])
        media = f'<div class="card__media">{img_tag(item["img"], item["alt"], SIZES[variant])}{heart_button(item)}</div>'
        price = f'<p class="card__price">{escape(item["price"])}</p>'
        if variant == "carousel":
            cards.append(
                f'<li class="card" data-item="{item["id"]}" data-name="{name}">{media}'
                f'<a href="katalog.html#{item["id"]}" class="card__label"><h3 class="card__title">{name}</h3>{price}</a></li>'
            )
        else:
            modifier = " card--compact" if variant == "compact" else ""
            cards.append(
                f'<li class="card card--grid{modifier}" id="{item["id"]}" data-item="{item["id"]}" data-name="{name}">{media}'
                f'<div class="card__label"><h3 class="card__title">{name}</h3>{price}</div>'
                f'<p class="card__desc">{escape(item["desc"])}</p></li>'
            )
    return "\n".join(cards)


def render_gallery(items: list[dict], variant: str) -> str:
    """Render foto portofolio: 'all' (dengan lightbox) atau 'teaser' (link ke portofolio)."""
    out = []
    if variant == "all":
        for it in items:
            out.append(
                f'<li class="gallery__item" data-cat="{it["cat"]}">'
                '<button type="button" class="gallery__btn" data-lightbox>'
                f'{img_tag(it["img"], it["alt"], SIZES["gallery"])}'
                f'<span class="gallery__cap">{escape(it["caption"])}</span></button></li>'
            )
    elif variant == "teaser":
        by_name = {Path(it["img"]).stem: it for it in items}
        missing = [name for name in TEASER_IMAGES if name not in by_name]
        if missing:
            sys.exit(f"[build] Foto teaser tidak ada di portofolio.json: {', '.join(missing)}")
        for name in TEASER_IMAGES:
            it = by_name[name]
            out.append(
                f'<li class="teaser__item"><a href="portofolio.html#{it["cat"]}" class="teaser__link">'
                f'{img_tag(it["img"], it["alt"], SIZES["teaser"])}'
                f'<span class="teaser__cap">{escape(it["caption"])}</span></a></li>'
            )
    else:
        sys.exit(f"[build] Varian galeri tidak dikenal: {variant}")
    return "\n".join(out)


def render_videos(items: list[dict], variant: str) -> str:
    """Render video galeri. Video tidak dimuat sampai pengunjung menekan tombol putar."""
    if variant != "all":
        sys.exit(f"[build] Varian video tidak dikenal: {variant}")
    out = []
    for it in items:
        caption = escape(it["caption"])
        out.append(
            '<li class="video" data-video>'
            f'<video src="{it["src"]}" poster="{it["poster"]}" width="{it["w"]}" height="{it["h"]}" '
            f'preload="none" playsinline aria-label="Video: {caption}"></video>'
            f'<button type="button" class="video__play" data-video-play aria-label="Putar video {caption}">'
            '<span class="video__icon" aria-hidden="true"></span></button>'
            f'<p class="video__cap">{caption}</p></li>'
        )
    return "\n".join(out)


def render_instagram(data: dict, variant: str) -> str:
    """Render reel Instagram: poster yang membuka reel di tab baru, ditutup kotak profil.

    Tidak memakai embed Instagram agar halaman tetap ringan (tanpa skrip pihak ketiga).
    """
    if variant != "reels":
        sys.exit(f"[build] Varian instagram tidak dikenal: {variant}")
    links = [data["profile"]] + [it["url"] for it in data["reels"]]
    bad = [url for url in links if not url.startswith(INSTAGRAM_PREFIX)]
    if bad:
        sys.exit(f"[build] Link Instagram tidak valid di instagram.json: {', '.join(bad)}")

    out = []
    for it in data["reels"]:
        caption = escape(it["caption"])
        w, h = webp_size(it["poster"])
        out.append(
            '<li class="video video--ig">'
            f'<a class="video__link" href="{escape(it["url"])}" target="_blank" rel="noopener" '
            f'aria-label="Tonton di Instagram: {caption} (tab baru)">'
            f'<img src="{it["poster"]}" alt="" width="{w}" height="{h}" loading="lazy">'
            '<span class="video__badge" aria-hidden="true">'
            '<svg class="icon"><use href="#i-ig"/></svg>Instagram</span>'
            '<span class="video__icon" aria-hidden="true"></span></a>'
            f'<p class="video__cap">{caption}</p></li>'
        )
    handle = escape(data["handle"])
    out.append(
        '<li class="video video--profile">'
        f'<a class="ig-tile" href="{escape(data["profile"])}" target="_blank" rel="noopener">'
        '<svg class="icon ig-tile__icon" aria-hidden="true"><use href="#i-ig"/></svg>'
        f'<span class="ig-tile__handle">{handle}</span>'
        '<span class="ig-tile__text">Video dan foto acara terbaru kami ada di Instagram.</span>'
        '<span class="ig-tile__cta">Lihat Profil<span class="visually-hidden"> Instagram (tab baru)</span></span>'
        '</a></li>'
    )
    return "\n".join(out)


def render_faq(items: list[dict], variant: str) -> str:
    """Render FAQ: 'list' (details/summary) atau 'schema' (JSON-LD FAQPage)."""
    if variant == "list":
        return "\n".join(
            f'        <details class="faq__item">\n'
            f'          <summary>{escape(it["q"])}</summary>\n'
            f'          <p>{it["a"]}</p>\n'
            f'        </details>'
            for it in items
        )
    if variant == "schema":
        data = {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": it["q"],
                 "acceptedAnswer": {"@type": "Answer", "text": TAG_RE.sub("", it["a"])}}
                for it in items
            ],
        }
        return '<script type="application/ld+json">\n' + json.dumps(data, ensure_ascii=False, indent=2) + "\n</script>"
    sys.exit(f"[build] Varian FAQ tidak dikenal: {variant}")


# ---------- File pendukung ----------

def asset_version(rel_path: str) -> str:
    """Hash pendek isi file, dipakai sebagai ?v= agar browser HP tidak memakai CSS/JS lama dari cache."""
    file = ROOT / rel_path
    if not file.is_file():
        sys.exit(f"[build] File aset tidak ditemukan: {rel_path}")
    return hashlib.sha1(file.read_bytes()).hexdigest()[:8]


def write_seo_files(paths: list[str]) -> None:
    """Tulis sitemap.xml & robots.txt untuk domain asli."""
    today = dt.date.today().isoformat()
    urls = "\n".join(
        f"  <url><loc>{SITE_URL}{p}</loc><lastmod>{today}</lastmod></url>" for p in paths
    )
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n</urlset>\n",
        encoding="utf-8",
    )
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}sitemap.xml\n", encoding="utf-8"
    )


def build(preview: bool = False) -> None:
    """Bangun seluruh halaman dari src/pages ke root project.

    preview=True menambahkan meta robots noindex agar link preview
    tidak diindeks Google dan tidak bersaing dengan domain asli.
    """
    if f'whatsapp: "{WHATSAPP}"' not in read(ROOT / "js" / "main.js"):
        sys.exit("[build] Nomor WhatsApp di tools/build.py dan js/main.js (CONFIG.whatsapp) berbeda")
    head, header, footer = (read(PARTIALS / f) for f in ("head.html", "header.html", "footer.html"))
    head = head.replace("{{v_css}}", asset_version("css/style.css"))
    footer = footer.replace("{{v_js}}", asset_version("js/main.js"))
    faq_all = load_json("faq.json")
    drafts = [it["q"] for it in faq_all if it.get("draft")]
    # Jawaban draft belum dikonfirmasi pemilik: hanya boleh tampil di preview,
    # jangan sampai ikut ke situs final maupun data FAQPage untuk Google.
    faq = faq_all if preview else [it for it in faq_all if not it.get("draft")]
    if not faq:
        sys.exit("[build] Tidak ada jawaban FAQ yang siap tayang di faq.json")
    renderers = {
        "catalog": lambda v: render_catalog(load_json("katalog.json"), v),
        "gallery": lambda v: render_gallery(load_json("portofolio.json"), v),
        "video": lambda v: render_videos(load_json("video.json"), v),
        "instagram": lambda v: render_instagram(load_json("instagram.json"), v),
        "faq": lambda v: render_faq(faq, v),
    }

    pages = sorted(PAGES.glob("*.html"))
    if not pages:
        sys.exit("[build] Tidak ada halaman di src/pages")

    sitemap_paths = []
    for page in pages:
        meta, body = parse_meta(read(page))
        body = INCLUDE_RE.sub(lambda m: read(PARTIALS / f"{m.group(1)}.html"), body)
        body = TOKEN_RE.sub(lambda m: renderers[m.group(1)](m.group(2)), body)
        body = add_srcset(body)

        page_robots = "noindex, nofollow" if preview else meta.get("robots", "")
        robots = f'\n  <meta name="robots" content="{page_robots}">' if page_robots else ""
        if meta.get("base") == "site":
            robots += f'\n  <base href="{PREVIEW_BASE if preview else "/"}">'

        path = "" if page.name == "index.html" else page.name
        if "noindex" not in meta.get("robots", ""):
            sitemap_paths.append(path)
        page_head = (
            head.replace("{{title}}", escape(meta.get("title", "H. Jusuf Alat Pesta")))
            .replace("{{description}}", escape(meta.get("description", "")))
            .replace("{{path}}", path)
            .replace("{{preload}}", preload_link(body, meta.get("preload", DEFAULT_PRELOAD)))
            .replace("{{robots}}", robots)
        )

        page_header = header
        nav = meta.get("nav", "")
        if nav:
            marker = f'data-nav="{nav}"'
            if marker not in header:
                sys.exit(f"[build] Menu '{nav}' tidak ada di header ({page.name})")
            page_header = header.replace(marker, f'{marker} aria-current="page"')

        html = add_wa_links(page_head + add_srcset(page_header) + body.strip() + "\n" + add_srcset(footer))
        leftover = re.findall(r"\{\{[^}]+\}\}", html)
        if leftover:
            sys.exit(f"[build] Placeholder belum terisi di {page.name}: {leftover}")

        (ROOT / page.name).write_text(html, encoding="utf-8")
        print(f"[build] {page.name:<16} OK")

    write_seo_files(sitemap_paths)
    print(f"[build] sitemap.xml      {len(sitemap_paths)} halaman")
    if drafts:
        status = "ikut tampil (preview)" if preview else "DISEMBUNYIKAN dari situs final"
        print(f"[build] Catatan: {len(drafts)} jawaban FAQ masih draft, {status}. Perlu konfirmasi pemilik:")
        for q in drafts:
            print(f"          - {q}")
    print("[build] Mode:", "PREVIEW (noindex)" if preview else "FINAL")


if __name__ == "__main__":
    build(preview="--preview" in sys.argv[1:])
