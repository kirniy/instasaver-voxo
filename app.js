(() => {
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const hasIO = "IntersectionObserver" in window;

  // Header: transparent over the hero, solid after the first scroll.
  const header = document.getElementById("siteHeader");
  if (header && !header.hasAttribute("data-solid")) {
    const onScroll = () => header.classList.toggle("is-scrolled", window.scrollY > 12);
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  // Sticky mobile CTA: hidden while another primary CTA is on screen.
  const sticky = document.getElementById("stickyCta");
  if (sticky && hasIO) {
    const watched = document.querySelectorAll(".hero-action, .guide-cta, .closing");
    const visible = new Set();
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => (e.isIntersecting ? visible.add(e.target) : visible.delete(e.target)));
      sticky.classList.toggle("is-away", visible.size > 0);
    });
    watched.forEach((el) => io.observe(el));
  }

  // Scroll reveal. Only elements below the fold are hidden, and only when JS runs.
  if (hasIO && !reduceMotion) {
    const groups = [
      [".section-head, .demo-head, .faq-head, .workbench, .closing-inner, .guide-section h2, .check-list, .legal-note, .quick-more", false],
      [".visual-card, .quick-card, .guide-grid > li, .step-card, .faq-item", true],
    ];
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => {
          if (!e.isIntersecting) return;
          e.target.classList.add("is-in");
          io.unobserve(e.target);
        });
      },
      { rootMargin: "0px 0px -8% 0px" }
    );
    const fold = window.innerHeight;
    groups.forEach(([selector, stagger]) => {
      const perParent = new Map();
      document.querySelectorAll(selector).forEach((el) => {
        if (el.getBoundingClientRect().top < fold) return;
        if (stagger) {
          const n = perParent.get(el.parentElement) || 0;
          perParent.set(el.parentElement, n + 1);
          el.style.setProperty("--i", Math.min(n, 5));
        }
        el.classList.add("reveal");
        io.observe(el);
      });
    });
  }

  // Demo chat
  const bodyEl = document.getElementById("demoChatBody");
  if (!bodyEl) return;

  const SAMPLES = {
    reels: {
      url: "https://instagram.com/reel/C9xK2pTokyo/",
      video: "assets/reel-tokyo.mp4",
      img: "assets/card-reels.webp",
      badge: "Чистое видео · без подписи",
      file: "tokyo.frames — Shibuya Rain.mp4",
      size: "24.8 МБ · Оригинал без сжатия",
      zip: "tokyo.frames — Shibuya Rain.zip",
      zipMeta: "25.0 МБ · MP4 + caption.txt",
      mp3: "tokyo.frames — Shibuya Rain.mp3",
      mp3Meta: "1.9 МБ · 320 kbps · с тегами",
      author: "@tokyo.frames · 184K просмотров",
      speed: "~0.4 сек",
    },
    tiktok: {
      url: "https://vm.tiktok.com/ZMh9k2Q/",
      img: "assets/card-tiktok.webp",
      badge: "TikTok HD · без водяного знака",
      file: "skate.bcn — Yellow Wall Line.mp4",
      size: "18.6 МБ · HD без логотипа",
      zip: "skate.bcn — Yellow Wall Line.zip",
      zipMeta: "18.8 МБ · HD MP4 + caption.txt",
      mp3: "skate.bcn — Yellow Wall Line.mp3",
      mp3Meta: "1.3 МБ · чистый звук",
      author: "@skate.bcn · 420K просмотров",
      speed: "~0.6 сек",
    },
    carousel: {
      url: "https://pin.it/4k8InteriorPack",
      img: "assets/card-pinterest.webp",
      badge: "Альбом 14 фото · исходники",
      file: "arch.mood — Living Room (14).zip",
      size: "41.2 МБ · 14 оригиналов + caption.txt",
      zip: "arch.mood — Living Room (14).zip",
      zipMeta: "41.2 МБ · 14 оригиналов + caption.txt",
      mp3: "arch.mood — ambient.mp3",
      mp3Meta: "0.9 МБ · звук из видеослайдов",
      author: "@arch.mood · 14 слайдов",
      speed: "~0.9 сек",
    },
    youtube: {
      url: "https://youtube.com/shorts/9xSynthLive",
      img: "assets/card-youtube.webp",
      badge: "YouTube · 1080p60 + mp3",
      file: "Analog Lab — Studio Session.mp4",
      size: "32.4 МБ · 1080p60 оригинал",
      zip: "Analog Lab — Studio Session.zip",
      zipMeta: "32.6 МБ · MP4 + caption.txt",
      mp3: "Analog Lab — Studio Session.mp3",
      mp3Meta: "2.4 МБ · 320 kbps · теги канала",
      author: "Analog Lab · 95K просмотров",
      speed: "~0.8 сек",
    },
  };

  const MODE_COPY = {
    video: "<strong>Видео:</strong> просмотр в чате и непережатый оригинал файлом.",
    document: "<strong>Оригинал:</strong> только исходник документом, без сжатия Telegram.",
    zip: "<strong>ZIP:</strong> вся карусель и <code>caption.txt</code> в одном архиве.",
    audio: "<strong>Звук:</strong> чистый <code>mp3</code> с тегами автора и трека.",
  };

  let curSample = "reels";
  let curMode = "video";
  let demoInView = !hasIO;
  const speedEl = document.getElementById("demoSpeed");
  const explainEl = document.getElementById("modeExplain");

  const doc = (tag, name, meta) =>
    `<div class="demo-doc"><div class="demo-doc-ic">${tag}</div><div><div class="demo-doc-name">${name}</div><div class="demo-doc-meta">${meta}</div></div></div>`;

  // The clip is fetched only once the demo is on screen, and never with reduced motion.
  const startVideo = () => {
    if (!demoInView || reduceMotion) return;
    const v = bodyEl.querySelector("video[data-src]");
    if (!v) return;
    v.src = v.dataset.src;
    v.removeAttribute("data-src");
    const p = v.play();
    if (p && p.catch) p.catch(() => {});
  };

  const renderDemo = () => {
    const s = SAMPLES[curSample];
    if (speedEl) speedEl.textContent = s.speed;
    if (explainEl) explainEl.innerHTML = MODE_COPY[curMode];

    let mediaHtml;
    if (curMode === "video") {
      const visual =
        s.video && !reduceMotion
          ? `<video data-src="${s.video}" poster="${s.img}" muted loop playsinline preload="none" aria-hidden="true"></video>`
          : `<img src="${s.img}" alt="" decoding="async">`;
      mediaHtml = `<div class="demo-vid">${visual}<div class="demo-vid-badge">${s.badge}</div></div>` + doc("MP4", s.file, s.size);
    } else if (curMode === "document") {
      mediaHtml = doc("RAW", s.file, s.size);
    } else if (curMode === "zip") {
      mediaHtml = doc("ZIP", s.zip, s.zipMeta);
    } else {
      mediaHtml = doc("MP3", s.mp3, s.mp3Meta);
    }

    bodyEl.innerHTML = `
      <div class="demo-msg-out">${s.url}</div>
      ${mediaHtml}
      <div class="demo-card">
        <div class="demo-card-author">${s.author}</div>
        <div class="demo-kb">
          <button type="button" data-open-tip>Открыть пост</button>
          <button type="button" class="pri" data-mp3-btn>Звук mp3</button>
        </div>
      </div>
      <div class="demo-mp3-toast" hidden></div>
    `;
    startVideo();
  };

  bodyEl.addEventListener("click", (e) => {
    const btn = e.target.closest("button");
    const toast = bodyEl.querySelector(".demo-mp3-toast");
    if (!btn || !toast) return;
    const s = SAMPLES[curSample];
    toast.textContent = btn.hasAttribute("data-mp3-btn") ? `✓ Готово: ${s.mp3} (${s.mp3Meta})` : "↗ Открывает оригинальный пост";
    toast.hidden = false;
  });

  const bindGroup = (attr, apply) => {
    const buttons = Array.from(document.querySelectorAll(`[data-${attr}]`));
    const select = (btn, focus) => {
      buttons.forEach((b) => {
        const on = b === btn;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-checked", on ? "true" : "false");
        b.tabIndex = on ? 0 : -1;
      });
      if (focus) btn.focus();
      apply(btn.dataset[attr]);
      renderDemo();
    };
    buttons.forEach((btn, i) => {
      btn.tabIndex = btn.classList.contains("is-active") ? 0 : -1;
      btn.addEventListener("click", () => select(btn, false));
      btn.addEventListener("keydown", (e) => {
        const step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
        if (!step) return;
        e.preventDefault();
        select(buttons[(i + step + buttons.length) % buttons.length], true);
      });
    });
  };
  bindGroup("sample", (v) => (curSample = v));
  bindGroup("mode", (v) => (curMode = v));

  if (hasIO) {
    const io = new IntersectionObserver(
      (entries) => {
        if (!entries.some((e) => e.isIntersecting)) return;
        demoInView = true;
        io.disconnect();
        startVideo();
      },
      { rootMargin: "200px 0px" }
    );
    io.observe(bodyEl);
  }

  renderDemo();
})();
