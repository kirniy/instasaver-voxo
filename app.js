(() => {
  const header = document.getElementById("siteHeader");
  const onScroll = () => {
    if (header) header.classList.toggle("is-scrolled", window.scrollY > 12);
  };
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  const SAMPLES = {
    reels: {
      url: "https://instagram.com/reel/C9xK2pTokyo/",
      video: "assets/reel-tokyo.mp4",
      img: "assets/reel-tokyo.jpg",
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
      img: "assets/tiktok-skate.jpg",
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
      img: "assets/pinterest-interior.jpg",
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
      img: "assets/youtube-studio.jpg",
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
    video: "<strong>Видео:</strong> просмотр в чате + непережатый оригинал файлом.",
    document: "<strong>Оригинал:</strong> только исходник документом, без сжатия Telegram.",
    zip: "<strong>ZIP:</strong> вся карусель + <code>caption.txt</code> в одном архиве.",
    audio: "<strong>Звук:</strong> чистый <code>mp3</code> с тегами автора и трека.",
  };

  let curSample = "reels";
  let curMode = "video";
  const bodyEl = document.getElementById("demoChatBody");
  const speedEl = document.getElementById("demoSpeed");
  const explainEl = document.getElementById("modeExplain");

  const renderDemo = () => {
    if (!bodyEl) return;
    const s = SAMPLES[curSample];
    if (speedEl) speedEl.textContent = s.speed;
    if (explainEl) explainEl.innerHTML = MODE_COPY[curMode];

    let mediaHtml = "";
    if (curMode === "video") {
      const visual = s.video
        ? `<video src="${s.video}" poster="${s.img}" autoplay muted loop playsinline></video>`
        : `<img src="${s.img}" alt="">`;
      mediaHtml = `
        <div class="demo-vid">${visual}<div class="demo-vid-badge">${s.badge}</div></div>
        <div class="demo-doc"><div class="demo-doc-ic">MP4</div><div><div class="demo-doc-name">${s.file}</div><div class="demo-doc-meta">${s.size}</div></div></div>
      `;
    } else if (curMode === "document") {
      mediaHtml = `<div class="demo-doc"><div class="demo-doc-ic">RAW</div><div><div class="demo-doc-name">${s.file}</div><div class="demo-doc-meta">${s.size}</div></div></div>`;
    } else if (curMode === "zip") {
      mediaHtml = `<div class="demo-doc"><div class="demo-doc-ic">ZIP</div><div><div class="demo-doc-name">${s.zip}</div><div class="demo-doc-meta">${s.zipMeta}</div></div></div>`;
    } else {
      mediaHtml = `<div class="demo-doc"><div class="demo-doc-ic">MP3</div><div><div class="demo-doc-name">${s.mp3}</div><div class="demo-doc-meta">${s.mp3Meta}</div></div></div>`;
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
      <div class="demo-mp3-toast" id="demoToast" hidden></div>
    `;

    const toast = document.getElementById("demoToast");
    bodyEl.querySelector("[data-mp3-btn]")?.addEventListener("click", () => {
      if (!toast) return;
      toast.hidden = false;
      toast.textContent = `✓ Готово: ${s.mp3} (${s.mp3Meta})`;
    });
    bodyEl.querySelector("[data-open-tip]")?.addEventListener("click", () => {
      if (!toast) return;
      toast.hidden = false;
      toast.textContent = `↗ Открывает оригинальный пост`;
    });
  };

  document.querySelectorAll("[data-sample]").forEach((btn) => {
    btn.addEventListener("click", () => {
      curSample = btn.dataset.sample;
      document.querySelectorAll("[data-sample]").forEach((b) => {
        const on = b === btn;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-checked", on ? "true" : "false");
      });
      renderDemo();
    });
  });

  document.querySelectorAll("[data-mode]").forEach((btn) => {
    btn.addEventListener("click", () => {
      curMode = btn.dataset.mode;
      document.querySelectorAll("[data-mode]").forEach((b) => {
        const on = b === btn;
        b.classList.toggle("is-active", on);
        b.setAttribute("aria-checked", on ? "true" : "false");
      });
      renderDemo();
    });
  });

  renderDemo();
})();
