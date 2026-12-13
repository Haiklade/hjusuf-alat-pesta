"""
Build website statis Haji Jusuf Alat Pesta.

Menggabungkan src/partials + src/pages + src/data menjadi file .html siap upload
di folder root project. Jalankan dari mana saja:

    python tools/build.py             # versi final (untuk domain asli)
    python tools/build.py --preview   # versi preview: disembunyikan dari Google (noindex)

Sintaks di dalam src/pages/*.html:
    <!-- meta
    title: Judul halaman
    description: Deskripsi untuk Google
    nav: tentang            (menu yang aktif; kosongkan untuk beranda)
    preload: assets/img/x.webp
    -->
    {{> nama-partial}}      sisipkan src/partials/nama-partial.html
    {{catalog:carousel}}    kartu katalog untuk carousel beranda
    {{catalog:grid}}        kartu katalog lengkap dengan deskripsi
    {{gallery:all}}         seluruh foto portofolio (dengan lightbox)
    {{gallery:teaser}}      3 foto pilihan untuk beranda
    {{video:all}}           seluruh video galeri (diputar saat diklik)
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
PARTIALS = SRC / "partials"
PAGES = SRC / "pages"
DATA = SRC / "data"

DEFAULT_PRELOAD = "assets/img/tenda-dekor-gold-putih.webp"
TEASER_INDEXES = (0, 1, 3)  # foto portofolio yang tampil di beranda

META_RE = re.compile(r"\A\s*<!--\s*meta\s*(.*?)-->", re.S)
INCLUDE_RE = re.compile(r"\{\{>\s*([\w-]+)\s*\}\}")
TOKEN_RE = re.compile(r"\{\{(catalog|gallery|video):(\w+)\}\}")


def read(path: Path) -> str:
    """Baca file teks UTF-8; hentikan build dengan pesan jelas bila tidak ada."""
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        sys.exit(f"[build] File tidak ditemukan: {path.relative_to(ROOT)}")


def load_json(name: str) -> list[dict]:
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


def heart_button(item: dict) -> str:
    """Tombol simpan ke wishlist (dipakai semua kartu katalog)."""
    return (
        '<button type="button" class="card__heart" data-wishlist-toggle aria-pressed="false" '
        f'aria-label="Simpan {escape(item["name"])} ke wishlist">'
        '<svg class="icon" aria-hidden="true"><use href="#i-heart"/></svg></button>'
    )


def render_catalog(items: list[dict], variant: str) -> str:
    """Render kartu katalog: 'carousel' (beranda) atau 'grid' (halaman katalog)."""
    cards = []
    for item in items:
        name = escape(item["name"])
        img = (
            f'<img src="{item["img"]}" alt="{escape(item["alt"])}" '
            f'width="{item["w"]}" height="{item["h"]}" loading="lazy">'
        )
        if variant == "carousel":
            label = (
                f'<a href="katalog.html#{item["id"]}" class="card__label">'
                f'<h3 class="card__title">{name}</h3>'
                f'<p class="card__price">{escape(item["price"])}</p></a>'
            )
            cards.append(
                f'<li class="card" data-item="{item["id"]}" data-name="{name}">'
                f'<div class="card__media">{img}{heart_button(item)}</div>{label}</li>'
            )
        elif variant == "grid":
            cards.append(
                f'<li class="card card--grid" id="{item["id"]}" data-item="{item["id"]}" data-name="{name}">'
                f'<div class="card__media">{img}{heart_button(item)}</div>'
                f'<div class="card__label"><h3 class="card__title">{name}</h3>'
                f'<p class="card__price">{escape(item["price"])}</p></div>'
                f'<p class="card__desc">{escape(item["desc"])}</p></li>'
            )
        else:
            sys.exit(f"[build] Varian katalog tidak dikenal: {variant}")
    return "\n".join(cards)


def render_gallery(items: list[dict], variant: str) -> str:
    """Render foto portofolio: 'all' (dengan lightbox) atau 'teaser' (link ke portofolio)."""
    out = []
    if variant == "all":
        for it in items:
            out.append(
                f'<li class="gallery__item" data-cat="{it["cat"]}">'
                '<button type="button" class="gallery__btn" data-lightbox>'
                f'<img src="{it["img"]}" alt="{escape(it["alt"])}" width="{it["w"]}" height="{it["h"]}" loading="lazy">'
                f'<span class="gallery__cap">{escape(it["caption"])}</span></button></li>'
            )
    elif variant == "teaser":
        for index in TEASER_INDEXES:
            it = items[index]
            out.append(
                f'<li class="teaser__item"><a href="portofolio.html#{it["cat"]}" class="teaser__link">'
                f'<img src="{it["img"]}" alt="{escape(it["alt"])}" width="{it["w"]}" height="{it["h"]}" loading="lazy">'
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


def asset_version(rel_path: str) -> str:
    """Hash pendek isi file, dipakai sebagai ?v= agar browser HP tidak memakai CSS/JS lama dari cache."""
    file = ROOT / rel_path
    if not file.is_file():
        sys.exit(f"[build] File aset tidak ditemukan: {rel_path}")
    return hashlib.sha1(file.read_bytes()).hexdigest()[:8]


def build(preview: bool = False) -> None:
    """Bangun seluruh halaman dari src/pages ke root project.

    preview=True menambahkan meta robots noindex agar link preview
    tidak diindeks Google dan tidak bersaing dengan domain asli.
    """
    robots = '\n  <meta name="robots" content="noindex, nofollow">' if preview else ""
    head, header, footer = (read(PARTIALS / f) for f in ("head.html", "header.html", "footer.html"))
    head = head.replace("{{v_css}}", asset_version("css/style.css"))
    footer = footer.replace("{{v_js}}", asset_version("js/main.js"))
    renderers = {
        "catalog": lambda v: render_catalog(load_json("katalog.json"), v),
        "gallery": lambda v: render_gallery(load_json("portofolio.json"), v),
        "video": lambda v: render_videos(load_json("video.json"), v),
    }

    pages = sorted(PAGES.glob("*.html"))
    if not pages:
        sys.exit("[build] Tidak ada halaman di src/pages")

    for page in pages:
        meta, body = parse_meta(read(page))
        body = INCLUDE_RE.sub(lambda m: read(PARTIALS / f"{m.group(1)}.html"), body)
        body = TOKEN_RE.sub(lambda m: renderers[m.group(1)](m.group(2)), body)

        path = "" if page.name == "index.html" else page.name
        page_head = (
            head.replace("{{title}}", escape(meta.get("title", "Haji Jusuf Alat Pesta")))
            .replace("{{description}}", escape(meta.get("description", "")))
            .replace("{{path}}", path)
            .replace("{{preload}}", meta.get("preload", DEFAULT_PRELOAD))
            .replace("{{robots}}", robots)
        )

        page_header = header
        nav = meta.get("nav", "")
        if nav:
            marker = f'data-nav="{nav}"'
            if marker not in header:
                sys.exit(f"[build] Menu '{nav}' tidak ada di header ({page.name})")
            page_header = header.replace(marker, f'{marker} aria-current="page"')

        html = page_head + page_header + body.strip() + "\n" + footer
        leftover = re.findall(r"\{\{[^}]+\}\}", html)
        if leftover:
            sys.exit(f"[build] Placeholder belum terisi di {page.name}: {leftover}")

        (ROOT / page.name).write_text(html, encoding="utf-8")
        print(f"[build] {page.name:<16} OK")
    print("[build] Mode:", "PREVIEW (noindex)" if preview else "FINAL")


if __name__ == "__main__":
    build(preview="--preview" in sys.argv[1:])
