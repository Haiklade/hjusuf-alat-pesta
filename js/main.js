/* =========================================================
   H. Jusuf Alat Pesta — interaksi halaman
   Tanpa library; semua modul berdiri sendiri & aman bila elemen tidak ada.
   ========================================================= */
(function () {
  "use strict";

  /* ---------- KONFIGURASI (ubah di sini) ---------- */
  const CONFIG = {
    brand: "H. Jusuf Alat Pesta",
    // Nomor WhatsApp format internasional tanpa "+". Link statis [data-wa-link] diisi saat
    // build oleh tools/build.py (WHATSAPP); build gagal bila nomor di sana berbeda.
    whatsapp: "6281574900798",
    email: "hjusuf.tenda@gmail.com",
    // Isi URL akun bila sudah ada. Yang kosong tidak ditampilkan (tidak ada link mati).
    social: {
      instagram: "https://instagram.com/hjusufalatpesta",
      facebook: "",
      tiktok: "",
    },
    galleryPage: 18, // foto per "halaman" galeri (kelipatan 3 kolom)
    videoPage: 8,    // video per "halaman" (kelipatan 4 kolom)
    storageKey: "hj-wishlist",
    colorKey: "hj-warna",
  };

  /** Akses localStorage yang aman (mode privat / storage diblokir tidak membuat error). */
  const store = {
    get(key) { try { return localStorage.getItem(key); } catch (err) { return null; } },
    set(key, value) { try { localStorage.setItem(key, value); } catch (err) { /* abaikan */ } },
  };

  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  /** Membuat URL WhatsApp dengan pesan yang sudah di-encode. */
  function waUrl(message) {
    return `https://wa.me/${CONFIG.whatsapp}?text=${encodeURIComponent(message)}`;
  }

  /** Menampilkan notifikasi singkat di bawah layar. */
  let toastTimer;
  function toast(message) {
    const el = $("[data-toast]");
    if (!el) return;
    el.textContent = message;
    el.classList.add("is-visible");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove("is-visible"), 2400);
  }

  /**
   * Kirim event ke Google Tag Manager (dipakai sebagai konversi Google Ads).
   * Aman bila GTM diblokir ad-blocker: dataLayer tetap array biasa.
   */
  function track(event, params = {}) {
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push({ event, ...params });
  }

  /* ---------- Ikon sosial (hanya yang punya URL) ---------- */
  function initSocial() {
    const icons = { instagram: "i-ig", facebook: "i-fb", tiktok: "i-tt" };
    const labels = { instagram: "Instagram", facebook: "Facebook", tiktok: "TikTok" };
    const entries = Object.entries(CONFIG.social).filter(([, url]) => url);
    $$("[data-social-list]").forEach((container) => {
      if (!entries.length) { container.hidden = true; return; }
      container.innerHTML = entries.map(([key, url]) =>
        `<a href="${url}" target="_blank" rel="noopener" aria-label="${labels[key]}"><svg class="icon" aria-hidden="true"><use href="#${icons[key]}"/></svg></a>`
      ).join("");
    });
  }

  /* ---------- Header: garis saat scroll + menu mobile ---------- */
  function initHeader() {
    const header = $("[data-header]");
    const toggle = $("[data-nav-toggle]");
    const nav = $("#nav");
    if (!header) return;

    const onScroll = () => header.classList.toggle("is-scrolled", window.scrollY > 40);
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();

    if (!toggle || !nav) return;
    const setOpen = (open) => {
      nav.classList.toggle("is-open", open);
      toggle.setAttribute("aria-expanded", String(open));
      toggle.setAttribute("aria-label", open ? "Tutup menu" : "Buka menu");
      toggle.querySelector("use").setAttribute("href", open ? "#i-x" : "#i-menu");
    };
    toggle.addEventListener("click", () => setOpen(!nav.classList.contains("is-open")));
    $$(".nav__link", nav).forEach((link) => link.addEventListener("click", () => setOpen(false)));
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") setOpen(false); });
  }

  /* ---------- Hero slideshow (crossfade) ---------- */
  function initHero() {
    const slides = $$("[data-hero-slides] .hero__slide");
    if (slides.length < 2) return;
    // Poster tetap berganti walau "kurangi animasi" aktif (permintaan Eda): efek fade sudah
    // dimatikan oleh CSS prefers-reduced-motion, jadi pergantiannya instan tanpa gerakan.
    // Tanpa tombol jeda (permintaan Eda); sebagai gantinya slide berhenti saat kursor
    // berada di atas poster, agar teks poster sempat dibaca.
    const media = $("[data-hero-slides]");
    let index = 0;
    let paused = false;
    media.addEventListener("mouseenter", () => { paused = true; });
    media.addEventListener("mouseleave", () => { paused = false; });
    setInterval(() => {
      if (document.hidden || paused) return;
      slides[index].classList.remove("is-active");
      index = (index + 1) % slides.length;
      slides[index].classList.add("is-active");
    }, 6500);
  }

  /* ---------- Carousel berbasis scroll-snap ---------- */
  function initCarousels() {
    $$("[data-carousel]").forEach((carousel) => {
      const track = $("[data-carousel-track]", carousel);
      const prev = $("[data-carousel-prev]", carousel);
      const next = $("[data-carousel-next]", carousel);
      if (!track) return;

      const step = () => {
        const item = track.firstElementChild;
        const gap = parseFloat(getComputedStyle(track).columnGap) || 0;
        return item ? item.getBoundingClientRect().width + gap : track.clientWidth;
      };
      const update = () => {
        const max = track.scrollWidth - track.clientWidth - 2;
        if (prev) prev.disabled = track.scrollLeft <= 2;
        if (next) next.disabled = track.scrollLeft >= max;
      };
      prev && prev.addEventListener("click", () => track.scrollBy({ left: -step(), behavior: "smooth" }));
      next && next.addEventListener("click", () => track.scrollBy({ left: step(), behavior: "smooth" }));
      track.addEventListener("scroll", update, { passive: true });
      window.addEventListener("resize", update);
      update();
    });
  }

  /* ---------- Wishlist (localStorage) ---------- */
  const wishlist = {
    items: [],

    /** Memuat data tersimpan; data rusak diabaikan. */
    load() {
      try {
        const raw = JSON.parse(store.get(CONFIG.storageKey) || "[]");
        this.items = Array.isArray(raw) ? raw.filter((i) => i && i.id && i.name) : [];
      } catch (err) {
        this.items = [];
      }
    },
    save() { store.set(CONFIG.storageKey, JSON.stringify(this.items)); },
    has(id) { return this.items.some((i) => i.id === id); },
    toggle(item) {
      if (this.has(item.id)) {
        this.items = this.items.filter((i) => i.id !== item.id);
        toast(`${item.name} dihapus dari wishlist`);
      } else {
        this.items.push(item);
        toast(`${item.name} ditambahkan ke wishlist`);
      }
      this.save();
      render();
    },
    remove(id) {
      this.items = this.items.filter((i) => i.id !== id);
      this.save();
      render();
    },
  };

  /** Menyinkronkan semua tampilan yang bergantung pada wishlist. */
  function render() {
    const count = wishlist.items.length;
    $$("[data-wishlist-count]").forEach((el) => { el.textContent = count; });

    $$(".card[data-item]").forEach((card) => {
      const btn = $("[data-wishlist-toggle]", card);
      if (btn) btn.setAttribute("aria-pressed", String(wishlist.has(card.dataset.item)));
    });

    const list = $("[data-drawer-list]");
    const empty = $("[data-drawer-empty]");
    if (list) {
      list.innerHTML = "";
      wishlist.items.forEach((item) => {
        const li = document.createElement("li");
        li.className = "drawer__item";
        const img = document.createElement("img");
        img.src = item.img; img.alt = ""; img.width = 64; img.height = 64;
        const name = document.createElement("span");
        name.className = "drawer__item-name";
        name.textContent = item.name;
        const del = document.createElement("button");
        del.type = "button";
        del.className = "icon-btn";
        del.setAttribute("aria-label", `Hapus ${item.name}`);
        del.innerHTML = '<svg class="icon" aria-hidden="true"><use href="#i-trash"/></svg>';
        del.addEventListener("click", () => wishlist.remove(item.id));
        li.append(img, name, del);
        list.appendChild(li);
      });
    }
    if (empty) empty.hidden = count > 0;
    const send = $("[data-wishlist-send]");
    if (send) {
      send.hidden = count === 0;
      // link wa.me sungguhan (bukan window.open) agar klik terbaca trigger klik link GTM
      const lines = wishlist.items.map((i) => `- ${i.name}`).join("\n");
      send.href = waUrl(`Halo admin ${CONFIG.brand}, saya tertarik menyewa:\n${lines}\n\nMohon info harga dan ketersediaannya.`);
    }

    const formBox = $("[data-form-wishlist]");
    const formList = $("[data-form-wishlist-list]");
    if (formBox && formList) {
      formBox.hidden = count === 0;
      formList.innerHTML = "";
      wishlist.items.forEach((item) => {
        const li = document.createElement("li");
        li.textContent = item.name;
        formList.appendChild(li);
      });
    }
  }

  function initWishlist() {
    wishlist.load();

    $$(".card[data-item]").forEach((card) => {
      const btn = $("[data-wishlist-toggle]", card);
      const img = $("img", card);
      if (!btn) return;
      btn.addEventListener("click", () => wishlist.toggle({
        id: card.dataset.item,
        name: card.dataset.name,
        img: img ? img.getAttribute("src") : "",
      }));
    });

    render();
  }

  /* ---------- Drawer wishlist ---------- */
  function initDrawer() {
    const drawer = $("[data-drawer]");
    if (!drawer) return;
    let lastFocus = null;

    const open = () => {
      lastFocus = document.activeElement;
      drawer.hidden = false;
      document.body.style.overflow = "hidden";
      const closeBtn = $(".drawer__head [data-drawer-close]", drawer);
      closeBtn && closeBtn.focus();
    };
    const close = () => {
      drawer.hidden = true;
      document.body.style.overflow = "";
      lastFocus && lastFocus.focus && lastFocus.focus();
    };

    $$("[data-wishlist-open]").forEach((btn) => btn.addEventListener("click", open));
    $$("[data-drawer-close]", drawer).forEach((el) => el.addEventListener("click", close));
    document.addEventListener("keydown", (e) => { if (e.key === "Escape" && !drawer.hidden) close(); });
  }

  /* ---------- Pilihan warna → disimpan & diisi otomatis di form cek tanggal ---------- */
  function initColorPick() {
    const select = $("#f-warna");
    const saved = store.get(CONFIG.colorKey);
    const swatches = $$("[data-color-pick]");

    const mark = (value) => swatches.forEach((b) => {
      const active = b.dataset.colorPick === value;
      b.classList.toggle("is-selected", active);
      b.setAttribute("aria-pressed", String(active));
    });

    if (saved) {
      mark(saved);
      if (select && Array.from(select.options).some((o) => o.value === saved || o.text === saved)) select.value = saved;
    }
    swatches.forEach((btn) => {
      btn.setAttribute("aria-pressed", String(btn.classList.contains("is-selected")));
      btn.addEventListener("click", () => {
        const value = btn.dataset.colorPick;
        store.set(CONFIG.colorKey, value);
        mark(value);
        if (select) select.value = value;
        toast(`Warna ${value} dipilih. Otomatis terisi di formulir Cek Tanggal.`);
      });
    });
  }

  /**
   * Tombol "Tampilkan lebih banyak": hanya `pageSize` item pertama yang tampil,
   * setiap klik menambah satu halaman. Tanpa JS semua item tetap tampil.
   * @returns {function} reset(list) untuk mengganti daftar item (mis. setelah filter)
   */
  function paginate(button, wrap, pageSize, onChange) {
    let list = [];
    let limit = pageSize;
    const apply = () => {
      list.forEach((item, i) => { item.hidden = i >= limit; });
      if (wrap) wrap.hidden = list.length <= limit;
      if (onChange) onChange();
    };
    if (button) {
      button.addEventListener("click", () => {
        const firstNew = list[limit];
        limit += pageSize;
        apply();
        // fokus ke item pertama yang baru muncul agar pengguna keyboard tidak tersesat
        const focusable = firstNew && firstNew.querySelector("button, a");
        if (focusable) focusable.focus({ preventScroll: true });
      });
    }
    return (items) => { list = items; limit = pageSize; apply(); };
  }

  /* ---------- Video galeri: muat & putar hanya saat diklik ---------- */
  function initVideos() {
    const cards = $$("[data-video]");
    const reset = paginate($("[data-video-more]"), $("[data-video-more-wrap]"), CONFIG.videoPage);
    if (cards.length) reset(cards);
    cards.forEach((card) => {
      const video = $("video", card);
      const play = $("[data-video-play]", card);
      if (!video || !play) return;
      play.addEventListener("click", () => {
        // hentikan video lain agar hanya satu yang berbunyi
        cards.forEach((other) => {
          const v = $("video", other);
          if (v && v !== video && !v.paused) v.pause();
        });
        video.controls = true;
        card.classList.add("is-playing");
        const attempt = video.play();
        if (attempt && attempt.catch) {
          attempt.catch(() => {
            card.classList.remove("is-playing");
            toast("Video gagal diputar. Coba lagi.");
          });
        }
        video.focus();
      });
    });
  }

  /* ---------- Filter portofolio + "tampilkan lebih banyak" + lightbox ---------- */
  function initGallery() {
    const items = $$("[data-gallery] .gallery__item");
    const filters = $$("[data-filter]");
    const showPage = paginate($("[data-gallery-more]"), $("[data-more-wrap]"), CONFIG.galleryPage);

    /** Terapkan filter kategori; kategori tak dikenal diabaikan. Halaman kembali ke awal. */
    const applyFilter = (cat) => {
      if (!filters.some((b) => b.dataset.filter === cat)) return;
      filters.forEach((b) => {
        const active = b.dataset.filter === cat;
        b.classList.toggle("is-active", active);
        b.setAttribute("aria-pressed", String(active));
      });
      const matched = [];
      items.forEach((item) => {
        const match = cat === "semua" || item.dataset.cat === cat;
        item.hidden = !match;
        if (match) matched.push(item);
      });
      showPage(matched);
    };
    filters.forEach((btn) => btn.addEventListener("click", () => applyFilter(btn.dataset.filter)));

    // link seperti portofolio.html#korporat langsung membuka kategori tersebut
    // (hash lain seperti #video atau #main diabaikan agar filter tidak ter-reset)
    const hashCat = () => decodeURIComponent(location.hash.slice(1));
    if (filters.length) {
      const initial = hashCat();
      applyFilter(filters.some((b) => b.dataset.filter === initial) ? initial : "semua");
      window.addEventListener("hashchange", () => applyFilter(hashCat()));
    }

    const box = $("[data-lightbox-box]");
    if (!box) return;
    const img = $("[data-lightbox-img]", box);
    const cap = $("[data-lightbox-cap]", box);
    let visible = [];
    let index = 0;
    let lastFocus = null;

    const show = (i) => {
      index = (i + visible.length) % visible.length;
      const src = $("img", visible[index]);
      img.src = src.getAttribute("src");
      img.alt = src.alt;
      cap.textContent = $(".gallery__cap", visible[index]).textContent;
    };
    const open = (btn) => {
      visible = items.filter((it) => !it.hidden).map((it) => $(".gallery__btn", it));
      lastFocus = btn;
      box.hidden = false;
      document.body.style.overflow = "hidden";
      show(visible.indexOf(btn));
      $("[data-lightbox-close]", box).focus();
    };
    const close = () => {
      box.hidden = true;
      document.body.style.overflow = "";
      lastFocus && lastFocus.focus();
    };

    $$("[data-lightbox]").forEach((btn) => btn.addEventListener("click", () => open(btn)));
    $("[data-lightbox-close]", box).addEventListener("click", close);
    $("[data-lightbox-prev]", box).addEventListener("click", () => show(index - 1));
    $("[data-lightbox-next]", box).addEventListener("click", () => show(index + 1));
    box.addEventListener("click", (e) => { if (e.target === box) close(); });
    document.addEventListener("keydown", (e) => {
      if (box.hidden) return;
      if (e.key === "Escape") close();
      if (e.key === "ArrowLeft") show(index - 1);
      if (e.key === "ArrowRight") show(index + 1);
    });
  }

  /** Menyusun isi pesan cek tanggal dari data formulir (dipakai WhatsApp & email). */
  function buildBookingMessage(data) {
    const text = (key) => String(data.get(key) || "").trim();
    const tanggal = new Date(`${text("tanggal")}T00:00:00`).toLocaleDateString("id-ID", {
      weekday: "long", day: "numeric", month: "long", year: "numeric",
    });
    const lines = [
      `Halo admin ${CONFIG.brand}, saya mau cek tanggal dan minta penawaran:`,
      "",
      `Nama: ${text("nama")}`,
    ];
    if (text("perusahaan")) lines.push(`Perusahaan / instansi: ${text("perusahaan")}`);
    lines.push(`Tanggal acara: ${tanggal}`, `Lokasi: ${text("lokasi")}`);
    if (text("jenis")) lines.push(`Jenis acara: ${text("jenis")}`);
    if (text("tempat")) lines.push(`Indoor / outdoor: ${text("tempat")}`);
    if (text("tamu")) lines.push(`Perkiraan tamu: ${text("tamu")} orang`);
    lines.push(`Warna dekor: ${text("warna") || "Minta saran"}`);
    if (data.get("penawaran")) lines.push("Mohon dibuatkan surat penawaran resmi (PDF) dan invoice.");
    if (wishlist.items.length) {
      lines.push("", "Perlengkapan yang diminati:");
      wishlist.items.forEach((i) => lines.push(`- ${i.name}`));
    }
    if (text("catatan")) lines.push("", `Kebutuhan / catatan: ${text("catatan")}`);
    return { body: lines.join("\n"), tanggal };
  }

  /* ---------- Form cek tanggal → WhatsApp / email ---------- */
  function initBookingForm() {
    const form = $("[data-booking-form]");
    if (!form) return;

    const dateInput = $("#f-tanggal", form);
    if (dateInput) {
      const today = new Date();
      today.setMinutes(today.getMinutes() - today.getTimezoneOffset());
      dateInput.min = today.toISOString().slice(0, 10);
    }

    const rules = {
      nama: (v) => (v.trim().length >= 2 ? "" : "Mohon isi nama Anda."),
      tanggal: (v) => {
        if (!v) return "Mohon pilih tanggal acara.";
        return dateInput && v < dateInput.min ? "Tanggal acara tidak boleh di masa lalu." : "";
      },
      lokasi: (v) => (v.trim().length >= 3 ? "" : "Mohon isi lokasi acara."),
    };

    /** Validasi satu field; mengembalikan true bila valid. */
    const validate = (name) => {
      const input = form.elements[name];
      const message = rules[name](input.value);
      const error = $(`#e-${name}`, form);
      input.closest(".field").classList.toggle("has-error", Boolean(message));
      input.setAttribute("aria-invalid", String(Boolean(message)));
      if (error) {
        error.textContent = message;
        input.setAttribute("aria-describedby", error.id);
      }
      return !message;
    };

    Object.keys(rules).forEach((name) => {
      form.elements[name].addEventListener("blur", () => validate(name));
    });

    /** Validasi semua field wajib; fokus ke yang pertama salah. */
    const validateAll = () => {
      const invalid = Object.keys(rules).filter((name) => !validate(name));
      if (invalid.length) form.elements[invalid[0]].focus();
      return invalid.length === 0;
    };

    form.addEventListener("submit", (e) => {
      e.preventDefault();
      if (!validateAll()) return;
      const { body } = buildBookingMessage(new FormData(form));
      // Konversi "form terkirim": hanya jalur WhatsApp (keputusan Eda 2026-12-23).
      // Tombol ini <button>, bukan link wa.me, jadi tidak ikut terhitung sebagai klik WhatsApp.
      track("cek_tanggal_terkirim", { form_method: "whatsapp" });
      window.open(waUrl(body), "_blank", "noopener");
    });

    const emailBtn = $("[data-booking-email]", form);
    if (emailBtn) {
      emailBtn.addEventListener("click", () => {
        if (!validateAll()) return;
        const data = new FormData(form);
        const { body, tanggal } = buildBookingMessage(data);
        const who = String(data.get("perusahaan") || data.get("nama") || "").trim();
        const subject = `Permintaan penawaran sewa tenda: ${tanggal}${who ? ` (${who})` : ""}`;
        window.location.href =
          `mailto:${CONFIG.email}?subject=${encodeURIComponent(subject)}&body=${encodeURIComponent(body)}`;
      });
    }
  }

  /* ---------- Tahun di footer ---------- */
  function initYear() {
    $$("[data-year]").forEach((el) => { el.textContent = new Date().getFullYear(); });
  }

  document.addEventListener("DOMContentLoaded", () => {
    initSocial();
    initHeader();
    initHero();
    initCarousels();
    initWishlist();
    initDrawer();
    initColorPick();
    initVideos();
    initGallery();
    initBookingForm();
    initYear();
  });
})();
