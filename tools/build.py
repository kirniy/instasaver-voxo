#!/usr/bin/env python3
"""Генератор страниц сайта. Запуск: python3 tools/build.py
Пишет index.html, страницы инструкций, sitemap.xml и llms.txt.
Результат лежит в репозитории, на хостинге сборка не нужна."""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://insta.kirniy.dev/"
BOT = "@instasaver_kirniy_bot"
BOT_URL = "https://t.me/instasaver_kirniy_bot"
BRAND = "Instasaver • VOXO"
LASTMOD = "2026-12-08"
FONTS = "https://fonts.googleapis.com/css2?family=Inter+Tight:wght@800&family=Onest:wght@400..700&display=swap"
TG_ICON = '<svg class="btn-icon" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M21.2 4.6L2.9 11.7c-.8.3-.8 1.4 0 1.7l4.6 1.5 1.8 5.5c.2.7 1.1.8 1.6.3l2.6-2.5 4.9 3.6c.7.5 1.6.1 1.8-.7l2.9-15.4c.2-.9-.7-1.6-1.9-1.1zM9.6 14.3l8.1-5.1-6.5 6.4-.3 2.8-1.3-4.1z" fill="currentColor"/></svg>'
META_NOTE = "Instagram и Threads принадлежат компании Meta, которая признана в России экстремистской организацией и запрещена."
LEGAL = "Сохраняйте свои публикации и материалы, на которые у вас есть права или разрешение автора. Чужие видео, фото и музыка защищены авторским правом."


def esc(s):
    return html.escape(s, quote=True)


def plain(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s))


def bot(start):
    return f"{BOT_URL}?start={start}"


def ld(graph):
    data = {"@context": "https://schema.org", "@graph": graph}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"


ORG = {"@type": "Organization", "@id": SITE + "#org", "name": "VOXO", "url": SITE, "logo": SITE + "assets/icon-512.png", "sameAs": [BOT_URL]}
WEBSITE = {"@type": "WebSite", "@id": SITE + "#website", "name": BRAND, "alternateName": "Instasaver", "url": SITE, "inLanguage": "ru", "publisher": {"@id": SITE + "#org"}}
APP_DESC = "Бесплатный Telegram-бот: отправьте ссылку на Instagram Reels, пост или карусель, TikTok, YouTube Shorts, Pinterest, X или Threads и получите видео или фото в чате."


def faq_ld(faq, url):
    return {
        "@type": "FAQPage", "@id": url + "#faq", "inLanguage": "ru",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in faq],
    }


def faq_html(faq, first_open=False):
    out = []
    for i, (q, a) in enumerate(faq):
        op = " open" if first_open and i == 0 else ""
        out.append(f'          <details class="faq-item"{op}>\n            <summary>{q}</summary>\n            <p>{a}</p>\n          </details>')
    return "\n".join(out)


def head(p, title, desc, url, og_title=None, extra=""):
    og_title = og_title or title
    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(desc)}" />
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1" />
  <meta name="theme-color" content="#060A14" />
  <meta name="format-detection" content="telephone=no" />
  <link rel="canonical" href="{url}" />
  <link rel="icon" type="image/png" href="{p}favicon.png" />
  <link rel="apple-touch-icon" href="{p}assets/apple-touch-icon.png" />
  <link rel="manifest" href="{p}manifest.webmanifest" />

  <meta property="og:type" content="website" />
  <meta property="og:locale" content="ru_RU" />
  <meta property="og:site_name" content="{esc(BRAND)}" />
  <meta property="og:url" content="{url}" />
  <meta property="og:title" content="{esc(og_title)}" />
  <meta property="og:description" content="{esc(desc)}" />
  <meta property="og:image" content="{SITE}assets/og-cover.jpg" />
  <meta property="og:image:type" content="image/jpeg" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="{esc(BRAND)}: бот для скачивания видео и фото в Telegram" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{esc(og_title)}" />
  <meta name="twitter:description" content="{esc(desc)}" />
  <meta name="twitter:image" content="{SITE}assets/og-cover.jpg" />
  <meta name="twitter:image:alt" content="{esc(BRAND)}: бот для скачивания видео и фото в Telegram" />

  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
{extra}  <link href="{FONTS}" rel="stylesheet" />
  <link rel="stylesheet" href="{p}styles.css" />
"""


def guide_cards(p, skip=None, indent="          "):
    out = []
    for g in GUIDES:
        if g["slug"] == skip:
            continue
        out.append(f'{indent}<li><a class="guide-card" href="{p}{g["slug"]}/"><strong>{g["card"][0]}</strong><span>{g["card"][1]}</span></a></li>')
    return "\n".join(out)


def footer(p, start, home):
    home_link = "" if home else f'<a href="{p}">Главная</a>'
    return f"""  <footer class="site-footer">
    <div class="bleed">
      <div class="footer-inner">
        <span class="footer-brand">Instasaver · VOXO</span>
        <div class="footer-links">
          {home_link}<a href="{bot(start + '_footer' if home else start)}" target="_blank" rel="noopener">{BOT}</a>
          <a href="https://kruzhki.kirniy.dev/" target="_blank" rel="noopener">Кружок из видео · VOXO</a>
        </div>
      </div>
      <p class="footer-note">{LEGAL} {META_NOTE}</p>
    </div>
  </footer>
"""


GUIDES = [
    {
        "slug": "instagram", "start": "site_ig",
        "title": "Скачать рилс из Инстаграма в Telegram: Reels и видео | " + BRAND,
        "desc": "Как скачать рилс и видео из Инстаграма через Telegram-бота: отправьте ссылку на Reels или пост и получите видео без рекламной подписи, оригинал файлом и звук mp3. Бесплатно.",
        "h1": "Скачать рилс и видео из Инстаграма в Telegram",
        "crumb": "Рилс и видео из Инстаграма",
        "lead": f"Чтобы скачать рилс из Инстаграма, отправьте ссылку на него боту <strong>{BOT}</strong> в Telegram. В ответ придёт видео без рекламной подписи и непережатый оригинал файлом. Так же работают посты и карусели до 20 слайдов.",
        "how": "Как скачать рилс из Инстаграма: 4 шага",
        "steps": [
            ("Откройте Reels или пост в Instagram", "Нажмите «Поделиться» → «Копировать ссылку». Если настроена команда /quick, ссылку можно отправить прямо из меню «Поделиться»."),
            (f"Отправьте ссылку в {BOT}", "В одно сообщение можно вставить до 5 ссылок."),
            ("Получите видео и оригинал", "Видео приходит без рекламной подписи, следом идёт непережатый оригинал с именем автора в названии файла. Карусели до 20 слайдов приходят альбомом."),
            ("Заберите текст поста или звук", "Отдельной карточкой приходит полный текст поста в сворачиваемой цитате и кнопка «Звук mp3». Для архива с caption.txt выберите режим «ZIP» в /settings."),
        ],
        "gets": [
            "<strong>Видео для просмотра в чате</strong>, без подписи «Скачано в @...».",
            "<strong>Оригинал файлом</strong>, без сжатия Telegram. Файл назван по автору и посту.",
            "<strong>Карточка поста</strong> с автором, текстом и кнопкой «Звук mp3».",
        ],
        "faq": [
            ("Можно ли скачать рилс без рекламной подписи?", "Да. Бот присылает видео без подписи, поэтому его можно сразу переслать в другой чат. Автор и текст поста приходят отдельной карточкой."),
            ("В каком качестве приходит видео из Инстаграма?", "Бот присылает видео для просмотра в чате и вдобавок непережатый оригинал файлом. Если нужен только исходник, включите режим «Оригинал» в <code>/settings</code>."),
            ("Можно ли скачать сразу несколько Reels?", "Да, до 5 ссылок в одном сообщении."),
            ("Это бесплатно?", "Да, бот бесплатный, подписка не нужна."),
        ],
        "card": ("Рилс и видео из Инстаграма", "Reels и посты без рекламной подписи"),
    },
    {
        "slug": "instagram-photo", "start": "site_igphoto",
        "title": "Скачать фото и карусель из Инстаграма в Telegram | " + BRAND,
        "desc": "Как скачать фото и карусель из Инстаграма: отправьте ссылку на пост боту в Telegram и получите до 20 слайдов альбомом или ZIP-архивом с текстом поста. Бесплатно.",
        "h1": "Скачать фото и карусель из Инстаграма",
        "crumb": "Фото и карусели из Инстаграма",
        "lead": f"Чтобы скачать фото из Инстаграма, отправьте ссылку на пост боту <strong>{BOT}</strong> в Telegram. Он пришлёт снимки альбомом, а карусель до 20 слайдов соберёт целиком, даже если в ней вперемешку фото и видео.",
        "how": "Как скачать фото из Инстаграма: 4 шага",
        "steps": [
            ("Скопируйте ссылку на пост", "В Instagram нажмите «Поделиться» → «Копировать ссылку». Подойдёт пост с одним фото, карусель или смешанная карусель с видео."),
            ("Отправьте ссылку боту", f"Вставьте её в чат с {BOT}. За раз можно прислать до 5 ссылок."),
            ("Получите альбом", "Карусель до 20 слайдов приходит альбомом. Автор и текст поста лежат в отдельной карточке."),
            ("Соберите всё в ZIP, если нужно", "В /settings выберите режим «ZIP». Бот пришлёт все слайды и файл caption.txt с текстом поста одним архивом."),
        ],
        "gets": [
            "<strong>Карусель целиком</strong>: до 20 слайдов, фото и видео вперемешку.",
            "<strong>Понятные названия файлов</strong> по автору и посту вместо случайных цифр.",
            "<strong>ZIP-архив с caption.txt</strong>, если удобнее хранить пост одним файлом.",
        ],
        "faq": [
            ("Сколько фото из карусели можно скачать за раз?", "До 20 слайдов, то есть карусель целиком. Смешанные карусели с фото и видео тоже поддерживаются."),
            ("Как скачать карусель одним архивом?", "Включите режим «ZIP» в <code>/settings</code> и отправьте ссылку. Бот пришлёт архив со всеми слайдами и файлом <code>caption.txt</code> с текстом поста."),
            ("Сохраняется ли подпись к посту?", "Да. Текст поста приходит отдельной карточкой, а в режиме «ZIP» лежит в архиве файлом <code>caption.txt</code>."),
        ],
        "card": ("Фото и карусели из Инстаграма", "До 20 слайдов альбомом или ZIP"),
    },
    {
        "slug": "tiktok", "start": "site_tt",
        "title": "Скачать видео из ТикТок без водяного знака в Telegram | " + BRAND,
        "desc": "Бот для скачивания видео из ТикТок: отправьте ссылку в Telegram и получите ролик в HD без водяного знака, фото-слайдшоу или звук в mp3. Бесплатно.",
        "h1": "Скачать видео из ТикТок без водяного знака",
        "crumb": "Видео из ТикТок",
        "lead": f"Чтобы скачать видео из ТикТок без водяного знака, отправьте ссылку на ролик боту <strong>{BOT}</strong> в Telegram. Он пришлёт HD-версию без логотипа, а фото-слайдшоу отдаст вместе с оригинальным звуком.",
        "how": "Как скачать видео из ТикТок: 4 шага",
        "steps": [
            ("Скопируйте ссылку на ролик", "В приложении TikTok нажмите «Поделиться» → «Копировать ссылку»."),
            (f"Пришлите ссылку в {BOT}", "Бот сам очистит ссылку и скачает HD-версию без водяного знака."),
            ("Перешлите видео, куда нужно", "Ролик приходит без чужой подписи, так что его удобно сразу отправить друзьям или в свой канал."),
            ("Сохраните звук в mp3", "Нажмите «Звук mp3» на карточке под видео, и бот пришлёт аудиодорожку отдельным файлом."),
        ],
        "gets": [
            "<strong>HD-видео</strong> без логотипа TikTok.",
            "<strong>Фото-слайдшоу</strong> с оригинальным звуком.",
            "<strong>Кнопка «Звук mp3»</strong> на карточке под каждым роликом.",
        ],
        "faq": [
            ("Видео из ТикТок приходит без водяного знака?", "Да. Бот скачивает HD-версию ролика без логотипа TikTok."),
            ("Можно ли скачать фото-слайдшоу из ТикТок?", "Да. Слайдшоу приходит фотографиями вместе с оригинальным звуком."),
            ("Как сохранить звук из ТикТок в mp3?", "Нажмите кнопку «Звук mp3» на карточке под видео. Другой способ: включить режим «Звук» в <code>/settings</code>, тогда бот будет сразу присылать mp3."),
        ],
        "card": ("Видео из ТикТок", "HD без водяного знака и слайдшоу"),
    },
    {
        "slug": "youtube", "start": "site_yt",
        "title": "Скачать Shorts и видео с YouTube в Telegram | " + BRAND,
        "desc": "Как скачать Shorts и видео с YouTube через Telegram-бота: отправьте ссылку youtube.com или youtu.be и получите ролик в чате, оригинал файлом и звук mp3. Бесплатно.",
        "h1": "Скачать Shorts и видео с YouTube в Telegram",
        "crumb": "YouTube и Shorts",
        "lead": f"Чтобы скачать шортс или видео с Ютуба, отправьте ссылку боту <strong>{BOT}</strong> в Telegram. Он пришлёт ролик для просмотра в чате и оригинал файлом, а звук можно забрать отдельно в mp3.",
        "how": "Как скачать Shorts с YouTube: 4 шага",
        "steps": [
            ("Скопируйте ссылку на ролик или Shorts", "Подойдёт любая ссылка youtube.com или youtu.be."),
            (f"Отправьте её в {BOT}", "Бот пришлёт видео для просмотра в чате и оригинал файлом с понятным названием."),
            ("Заберите звук в mp3", "Нажмите кнопку «Звук mp3» на карточке или переключите режим в /settings на «Звук»."),
            ("Повторяйте на любом устройстве", "Бот работает в Telegram на iPhone, Android и компьютере. Повторные ссылки отдаются мгновенно из кэша."),
        ],
        "gets": [
            "<strong>Видео в чате</strong> и оригинал файлом с понятным названием.",
            "<strong>Звук в mp3</strong> с заполненными тегами.",
            "<strong>Один способ для всех устройств</strong>: iPhone, Android и компьютер.",
        ],
        "faq": [
            ("Как скачать шортс на телефон?", "Скопируйте ссылку на Shorts и отправьте её боту в Telegram. Он пришлёт видео в чат, отдельное приложение ставить не нужно."),
            ("Можно ли получить только звук из видео YouTube?", "Да. Нажмите «Звук mp3» на карточке под видео или включите режим «Звук» в <code>/settings</code>. Файл приходит с заполненными тегами."),
            ("Какие ссылки YouTube подходят?", "Подходят ссылки youtube.com и youtu.be, в том числе на Shorts."),
        ],
        "card": ("YouTube и Shorts", "Видео в чате, оригинал и mp3"),
    },
    {
        "slug": "pinterest", "start": "site_pin",
        "title": "Скачать видео и фото с Пинтерест в Telegram | " + BRAND,
        "desc": "Как скачать видео, GIF и картинки с Пинтерест (Pinterest): отправьте ссылку на пин боту в Telegram и получите файл в исходном качестве. Работает на iPhone, Android и ПК.",
        "h1": "Скачать видео и фото с Пинтерест",
        "crumb": "Видео и фото с Пинтерест",
        "lead": f"Чтобы скачать видео или картинку с Пинтерест, отправьте ссылку на пин боту <strong>{BOT}</strong> в Telegram. Видео-пины, GIF и изображения приходят в исходном качестве, без сжатия и водяных знаков.",
        "how": "Как скачать видео с Пинтерест: 4 шага",
        "steps": [
            ("Откройте пин в Pinterest", "Нажмите «Отправить» → «Копировать ссылку». Короткие ссылки pin.it тоже подойдут."),
            (f"Отправьте ссылку в {BOT}", "Можно прислать до 5 ссылок на референсы в одном сообщении."),
            ("Получите исходный файл", "Видео-пины и картинки приходят в исходном качестве, без сжатия и водяных знаков."),
            ("Соберите подборку в ZIP", "Если собираете мудборд, выберите режим «ZIP» в /settings."),
        ],
        "gets": [
            "<strong>Видео-пины, GIF и картинки</strong> в исходном качестве.",
            "<strong>До 5 ссылок за раз</strong>, включая короткие pin.it.",
            "<strong>Режим «ZIP»</strong> для мудбордов и подборок референсов.",
        ],
        "faq": [
            ("Как скачать видео с Пинтерест на телефон?", "Откройте пин, нажмите «Отправить» → «Копировать ссылку» и пришлите ссылку боту в Telegram. Способ одинаковый на iPhone и Android."),
            ("Подходят ли короткие ссылки pin.it?", "Да, бот принимает короткие ссылки pin.it наравне с обычными."),
            ("Как сохранить сразу несколько пинов?", "Отправьте до 5 ссылок одним сообщением. Если собираете мудборд, включите режим «ZIP» в <code>/settings</code>, и файлы придут архивом."),
        ],
        "card": ("Видео и фото с Пинтерест", "Пины, GIF и картинки в исходном качестве"),
    },
    {
        "slug": "threads-x", "start": "site_x",
        "title": "Скачать видео из X (Твиттер) и Threads в Telegram | " + BRAND,
        "desc": "Как скачать видео, GIF и фото из X (Твиттер) и Threads: отправьте ссылку на пост боту в Telegram. Медиа приходят без рекламных подписей, текст поста отдельно.",
        "h1": "Скачать видео из X (Твиттер) и Threads",
        "crumb": "Видео из X и Threads",
        "lead": f"Чтобы скачать видео из X или Threads, отправьте ссылку на пост боту <strong>{BOT}</strong> в Telegram. Он пришлёт видео, GIF или альбом фото без рекламных подписей, а текст поста положит в отдельную карточку.",
        "how": "Как скачать видео из X и Threads: 4 шага",
        "steps": [
            ("Скопируйте ссылку на пост или тред", "Поддерживаются x.com, twitter.com, t.co, threads.net и threads.com."),
            (f"Отправьте ссылку в {BOT}", "Бот разбирает пост за 200–400 мс и достаёт медиа даже из цитируемых твитов."),
            ("Получите медиафайлы", "Видео, GIF и альбомы фото приходят без рекламных подписей."),
            ("Текст поста лежит отдельно", "Автор, ссылка на оригинал и текст публикации собраны в карточке под медиа."),
        ],
        "gets": [
            "<strong>Видео, GIF и альбомы фото</strong> без рекламных подписей.",
            "<strong>Медиа из тредов</strong> и цитируемых твитов.",
            "<strong>Карточка поста</strong> с автором, текстом и ссылкой на оригинал.",
        ],
        "faq": [
            ("Как скачать видео из Твиттера (X)?", "Скопируйте ссылку на пост с видео и отправьте её боту в Telegram. Подходят ссылки x.com, twitter.com и t.co."),
            ("Можно ли скачать GIF из X?", "Да. Бот скачивает видео, GIF и альбомы фото, в том числе из тредов и цитируемых твитов."),
            ("Работает ли бот с Threads?", "Да. Отправьте ссылку threads.net или threads.com, и бот пришлёт медиа из поста."),
        ],
        "card": ("Видео из X и Threads", "Видео, GIF и треды с картинками"),
    },
    {
        "slug": "mp3", "start": "site_mp3",
        "title": "Звук из рилс, ТикТок и Shorts в mp3: бот в Telegram | " + BRAND,
        "desc": "Как сохранить звук из видео в mp3: отправьте ссылку на Reels, TikTok или YouTube боту в Telegram и нажмите «Звук mp3». Файл приходит с тегами автора и трека.",
        "h1": "Звук из видео в mp3: Reels, ТикТок, YouTube",
        "crumb": "Звук из видео в mp3",
        "lead": f"Чтобы сохранить звук из рилс, ТикТок или Shorts в mp3, отправьте ссылку на видео боту <strong>{BOT}</strong> и нажмите «Звук mp3» на карточке. Бот пришлёт аудиодорожку отдельным файлом с тегами автора и трека.",
        "how": "Как сохранить звук из видео в mp3: 4 шага",
        "steps": [
            ("Отправьте ссылку на видео", f"Вставьте в чат с {BOT} ссылку на Reels, TikTok, YouTube или Shorts."),
            ("Нажмите «Звук mp3»", "Кнопка находится на карточке под видео, рядом с автором и текстом поста."),
            ("Получите файл", "Бот пришлёт mp3 отдельным файлом. В тегах указаны автор и трек."),
            ("Включите режим «Звук», если видео не нужно", "В /settings выберите «Звук», и бот будет сразу присылать mp3 вместо видео."),
        ],
        "gets": [
            "<strong>Файл mp3</strong> с заполненными тегами автора и трека.",
            "<strong>Кнопка под каждым видео</strong>, отдельная команда не нужна.",
            "<strong>Режим «Звук»</strong> в настройках, если нужно только аудио.",
        ],
        "faq": [
            ("Как вытащить звук из рилс?", "Отправьте ссылку на Reels боту и нажмите «Звук mp3» на карточке под видео. Бот пришлёт аудиодорожку файлом mp3."),
            ("Нужно ли сначала скачивать видео?", "Нет. В режиме «Звук» бот сразу присылает mp3. Режим включается командой <code>/settings</code>."),
            ("Какие теги будут в файле?", "В mp3 заполнены автор и трек, поэтому файл нормально отображается в плеере."),
        ],
        "card": ("Звук из видео в mp3", "Reels, ТикТок и YouTube с тегами"),
    },
    {
        "slug": "quick-share", "start": "site_quick",
        "title": "Скачивание в 1 тап через «Поделиться»: команда /quick | " + BRAND,
        "desc": "Как настроить скачивание в один тап: Быстрая команда на iPhone, пункт в меню «Поделиться» на Android без Google Play и закладка в браузере на компьютере.",
        "h1": "Скачивание в 1 тап через меню «Поделиться»",
        "crumb": "Скачивание в 1 тап",
        "lead": f"Чтобы скачивать видео в один тап, отправьте боту <strong>{BOT}</strong> команду <code>/quick</code>. Она добавит Instasaver в меню «Поделиться» на телефоне или в закладки браузера, и копировать ссылку больше не придётся.",
        "how": "Как настроить /quick: 4 шага",
        "steps": [
            ("Отправьте боту команду /quick", f"В чате с {BOT} нажмите /quick. Откроется мастер настройки под ваше устройство."),
            ("На iPhone установите Быструю команду", "Один тап добавляет Instasaver в системное меню «Поделиться» iOS."),
            ("На Android добавьте системную кнопку", "Она ставится через браузер, без Google Play и сторонних APK."),
            ("На компьютере перетяните кнопку в закладки", "Клик по закладке на странице Reels, TikTok или YouTube сразу отправляет ролик в Telegram."),
        ],
        "gets": [
            "<strong>iPhone</strong>: Быстрая команда в меню «Поделиться».",
            "<strong>Android</strong>: пункт в системном меню «Поделиться», без Google Play и APK.",
            "<strong>Компьютер</strong>: кнопка на панели закладок браузера.",
        ],
        "faq": [
            ("Как добавить бота в меню «Поделиться» на iPhone?", "Отправьте боту <code>/quick</code> и установите Быструю команду. После этого Instasaver появится в системном меню «Поделиться» iOS."),
            ("Нужно ли ставить приложение на Android?", "Нет. Кнопка добавляется через браузер, без Google Play и сторонних APK."),
            ("Как это работает на компьютере?", "Перетащите кнопку из мастера <code>/quick</code> на панель закладок. Клик по ней на странице Reels, TikTok или YouTube отправляет ролик в Telegram."),
        ],
        "card": ("Скачивание в 1 тап", "Настройка /quick для телефона и ПК"),
    },
]

HOME_FAQ = [
    ("Как скачать рилс или видео из Инстаграма в Телеграм?",
     f"Скопируйте ссылку на Reels или пост и отправьте её боту <a href=\"{bot('site_faq')}\" target=\"_blank\" rel=\"noopener\">{BOT}</a>. Через пару секунд он пришлёт видео без рекламной подписи, оригинал файлом и карточку с текстом поста. В одном сообщении можно отправить до 5 ссылок."),
    ("С каких сайтов бот скачивает видео и фото?",
     "Instagram (Reels, посты, фото и смешанные карусели до 20 слайдов), TikTok (HD без водяного знака и фото-слайдшоу), YouTube и Shorts, Pinterest, X/Twitter (видео, GIF, треды и цитаты), Threads, VK, Reddit и ещё более 1800 сайтов. Повторные ссылки отдаются мгновенно из кэша."),
    ("Бот бесплатный?",
     "Да, бот бесплатный. Подписка не нужна, рекламных подписей под видео нет, спам-рассылок в личку тоже."),
    ("Чем отличаются режимы «Видео», «Оригинал», «ZIP» и «Звук»?",
     "Режим определяет, в каком виде приходит ответ, и переключается командой <code>/settings</code>. «Видео»: просмотр в чате и непережатый оригинал файлом. «Оригинал»: только исходный файл документом. «ZIP»: вся карусель и <code>caption.txt</code> одним архивом. «Звук»: <code>mp3</code> с заполненными тегами автора и трека."),
    ("Почему видео приходит без подписи?",
     "Чтобы его можно было сразу переслать в любой чат без рекламного хвоста «Скачано в @...». Текст поста, автор и кнопка «Звук mp3» приходят отдельной карточкой. Файлы называются по автору и посту, а не случайными цифрами."),
    ("Как скачивать в 1 тап через «Поделиться»?",
     "Отправьте боту команду <code>/quick</code>. Она настроит Быструю команду на iPhone, пункт в системном меню «Поделиться» на Android без Google Play или закладку в браузере на компьютере. После этого копировать ссылку не нужно."),
    ("Что можно скачивать?",
     "Свои публикации и материалы, на которые у вас есть права или разрешение автора. Чужие видео, фото и музыка защищены авторским правом: прежде чем публиковать их у себя, спросите правообладателя."),
]


def build_home():
    url = SITE
    title = "Скачать рилс, видео из ТикТок и Shorts в Telegram | " + BRAND
    desc = "Бесплатный бот в Telegram: скачать рилс и карусели из Инстаграма, видео из ТикТок без водяного знака, YouTube Shorts, Pinterest, X и Threads. Видео без рекламной подписи, оригинал файлом, ZIP и звук mp3."
    app = {
        "@type": ["SoftwareApplication", "WebApplication"], "@id": SITE + "#app",
        "name": BRAND, "alternateName": [BOT, "Instasaver VOXO"],
        "applicationCategory": "MultimediaApplication", "applicationSubCategory": "Telegram-бот",
        "operatingSystem": "Telegram: iOS, Android, macOS, Windows, Web", "browserRequirements": "Нужен аккаунт Telegram",
        "inLanguage": "ru", "isAccessibleForFree": True,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "RUB", "availability": "https://schema.org/InStock", "url": BOT_URL},
        "url": SITE, "installUrl": BOT_URL, "sameAs": [BOT_URL],
        "image": SITE + "assets/icon-512.png", "screenshot": SITE + "assets/og-cover.jpg",
        "description": APP_DESC,
        "featureList": [
            "Instagram: Reels, посты, фото и карусели до 20 слайдов",
            "TikTok: HD без водяного знака и фото-слайдшоу",
            "YouTube и Shorts", "Pinterest: видео-пины, GIF и картинки",
            "X/Twitter и Threads: видео, GIF, треды",
            "Режимы: видео, оригинал файлом, ZIP-архив, звук mp3",
            "Скачивание в 1 тап из меню «Поделиться» (команда /quick)",
        ],
        "publisher": {"@id": SITE + "#org"},
    }
    page = {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": desc, "inLanguage": "ru",
            "isPartOf": {"@id": SITE + "#website"}, "about": {"@id": SITE + "#app"}, "dateModified": LASTMOD,
            "primaryImageOfPage": SITE + "assets/og-cover.jpg"}
    guides_list = {"@type": "ItemList", "@id": url + "#guides", "name": "Инструкции по площадкам",
                   "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": g["h1"], "url": SITE + g["slug"] + "/"} for i, g in enumerate(GUIDES)]}
    extra = '  <link rel="preload" as="image" href="assets/hero-tokyo.webp" type="image/webp" fetchpriority="high" />\n'
    out = head("", title, desc, url, og_title="Скачать рилс, ТикТок и Shorts в Telegram без мусора | " + BRAND, extra=extra)
    out += "  " + ld([ORG, WEBSITE, page, app, faq_ld(HOME_FAQ, url), guides_list]) + "\n</head>\n"
    out += f"""<body>
  <a class="skip-link" href="#demo">К примеру</a>
  <div class="ambient-wash" aria-hidden="true"></div>

  <header class="site-header" id="siteHeader">
    <div class="bleed header-inner">
      <a class="brand-wordmark" href="#top" aria-label="{BRAND}">
        <img class="brand-icon" src="assets/icon-96.png" alt="" width="28" height="28" />
        <span>Instasaver · VOXO</span>
      </a>
      <nav class="site-nav" aria-label="Основная навигация">
        <a href="#demo">Пример</a>
        <a href="#gallery">Форматы</a>
        <a href="#quick-share">В 1 тап</a>
        <a href="#guides">Инструкции</a>
        <a href="#details">Вопросы</a>
      </nav>
      <a class="nav-link-bot" href="{bot('site_main')}" target="_blank" rel="noopener">{BOT}</a>
    </div>
  </header>

  <main id="top">
    <section class="hero-cinema">
      <div class="hero-cinema-bg" aria-hidden="true">
        <img src="assets/hero-tokyo.webp" alt="" width="900" height="584" fetchpriority="high" decoding="async" />
      </div>
      <div class="bleed hero-cinema-inner">
        <p class="hero-eyebrow">Бесплатный бот в Telegram</p>
        <h1 class="hero-title">Скачай Reels, TikTok и YouTube без мусора</h1>
        <p class="hero-sub">
          Чистое видео без рекламной подписи, оригинал файлом, ZIP&#8209;архив карусели и звук mp3 в один клик.
        </p>
        <div class="hero-action">
          <a class="btn-primary" href="{bot('site_main')}" target="_blank" rel="noopener">
            {TG_ICON}
            <span>Открыть {BOT}</span>
          </a>
          <a class="btn-ghost-hero" href="#demo">Посмотреть пример <span class="arrow" aria-hidden="true">↓</span></a>
        </div>
        <ul class="hero-platforms" aria-label="Поддерживаемые площадки">
          <li>Instagram</li><li>TikTok</li><li>YouTube</li><li>Pinterest</li><li>X</li><li>Threads</li>
        </ul>
      </div>
    </section>

    <section class="section demo-section" id="demo" aria-labelledby="demoTitle">
      <div class="bleed demo-head">
        <h2 id="demoTitle">Посмотрите, как бот отвечает в чате</h2>
        <p class="section-desc">Переключайте площадки и режимы. Видео всегда приходит чистым, без чужих подписей.</p>
      </div>

      <div class="workbench">
        <div class="workbench-stage">
          <div class="tg-chat-frame">
            <div class="tg-chat-top">
              <img src="assets/icon-96.png" alt="" width="36" height="36" loading="lazy" decoding="async" />
              <div>
                <div class="tg-chat-title">{BRAND}</div>
                <div class="tg-chat-sub">бот · без рекламы и подписок</div>
              </div>
              <span class="tg-chat-speed" id="demoSpeed">~0.4 сек</span>
            </div>
            <div class="tg-chat-body" id="demoChatBody" aria-live="polite"></div>
          </div>
        </div>

        <div class="workbench-controls">
          <div class="control-block">
            <span class="control-label" id="lblSample">Площадка</span>
            <div class="seg-grid-2" role="radiogroup" aria-labelledby="lblSample">
              <button type="button" class="seg-item is-active" data-sample="reels" role="radio" aria-checked="true">Instagram Reels</button>
              <button type="button" class="seg-item" data-sample="tiktok" role="radio" aria-checked="false">TikTok HD</button>
              <button type="button" class="seg-item" data-sample="carousel" role="radio" aria-checked="false">Pinterest / Карусель</button>
              <button type="button" class="seg-item" data-sample="youtube" role="radio" aria-checked="false">YouTube / mp3</button>
            </div>
          </div>

          <div class="control-block">
            <span class="control-label" id="lblMode">Режим (/settings)</span>
            <div class="seg-grid-4" role="radiogroup" aria-labelledby="lblMode">
              <button type="button" class="seg-item is-active" data-mode="video" role="radio" aria-checked="true">Видео</button>
              <button type="button" class="seg-item" data-mode="document" role="radio" aria-checked="false">Оригинал</button>
              <button type="button" class="seg-item" data-mode="zip" role="radio" aria-checked="false">ZIP</button>
              <button type="button" class="seg-item" data-mode="audio" role="radio" aria-checked="false">Звук</button>
            </div>
          </div>

          <div class="mode-explain" id="modeExplain"><strong>Видео:</strong> просмотр в чате и непережатый оригинал файлом.</div>

          <div class="control-footer">
            <a class="btn-primary btn-full" href="{bot('site_demo')}" target="_blank" rel="noopener">Проверить на своей ссылке</a>
          </div>
        </div>
      </div>
    </section>

    <section class="section gallery-section" id="gallery">
      <div class="bleed">
        <div class="section-head">
          <h2>Всё приходит чистым, без чужих подписей</h2>
          <p class="section-desc">
            Одно окно для рилс из Инстаграма, ТикТок, Пинтерест, YouTube Shorts, X и Threads. До 5 ссылок за раз.
          </p>
        </div>

        <div class="visual-grid">
          <figure class="visual-card">
            <div class="visual-media">
              <img src="assets/card-reels.webp" alt="Пример: рилс из Инстаграма, скачанный в оригинале" width="640" height="416" loading="lazy" decoding="async" />
              <span class="visual-chip">До 20 слайдов</span>
            </div>
            <figcaption>
              <strong>Reels и карусели</strong>
              <span>Чистое видео и файл по автору</span>
            </figcaption>
          </figure>

          <figure class="visual-card">
            <div class="visual-media">
              <img src="assets/card-tiktok.webp" alt="Пример: видео из ТикТок в HD без водяного знака" width="640" height="800" loading="lazy" decoding="async" />
              <span class="visual-chip">TikTok · HD</span>
            </div>
            <figcaption>
              <strong>Без водяного знака</strong>
              <span>Видео и фото-слайдшоу</span>
            </figcaption>
          </figure>

          <figure class="visual-card">
            <div class="visual-media">
              <img src="assets/card-pinterest.webp" alt="Пример: подборка с Пинтерест в ZIP-архиве" width="640" height="338" loading="lazy" decoding="async" />
              <span class="visual-chip">ZIP + caption.txt</span>
            </div>
            <figcaption>
              <strong>Pinterest и альбомы</strong>
              <span>Исходники одним архивом</span>
            </figcaption>
          </figure>

          <figure class="visual-card">
            <div class="visual-media">
              <img src="assets/card-youtube.webp" alt="Пример: YouTube Shorts и звук в mp3" width="640" height="427" loading="lazy" decoding="async" />
              <span class="visual-chip">Звук mp3</span>
            </div>
            <figcaption>
              <strong>YouTube и музыка</strong>
              <span>Чистый mp3 в 1 клик</span>
            </figcaption>
          </figure>
        </div>
      </div>
    </section>

    <section class="section quick-dark" id="quick-share">
      <div class="bleed">
        <div class="section-head">
          <h2>В 1 тап из «Поделиться»</h2>
          <p class="section-desc platforms-desc">
            Команда <strong>/quick</strong> добавляет кнопку прямо в телефон или браузер. Копировать ссылку не нужно.
          </p>
        </div>

        <div class="quick-grid">
          <div class="quick-card">
            <span class="quick-k">iPhone</span>
            <h3>Быстрая команда</h3>
            <p>«Поделиться» в Reels или TikTok → Instasaver.</p>
          </div>
          <div class="quick-card">
            <span class="quick-k">Android</span>
            <h3>Меню «Поделиться»</h3>
            <p>Прямо в системе, без Google Play и APK.</p>
          </div>
          <div class="quick-card">
            <span class="quick-k">Компьютер</span>
            <h3>Кнопка в закладках</h3>
            <p>Один клик на странице ролика в браузере.</p>
          </div>
        </div>
        <p class="quick-more"><a href="quick-share/">Как настроить /quick по шагам</a></p>
      </div>
    </section>

    <section class="section guides-section" id="guides">
      <div class="bleed">
        <div class="section-head">
          <h2>Инструкции по площадкам</h2>
          <p class="section-desc">Короткие разборы по шагам: что нажать и что придёт в ответ.</p>
        </div>
        <ul class="guide-grid">
{guide_cards("")}
        </ul>
      </div>
    </section>

    <section class="section details-section" id="details">
      <div class="bleed faq-layout">
        <div class="faq-head">
          <h2>Вопросы и ответы</h2>
          <p class="section-desc">
            Коротко о площадках, форматах, режимах и о том, что можно скачивать.
          </p>
        </div>

        <div class="faq-list">
{faq_html(HOME_FAQ, first_open=True)}
        </div>
      </div>
    </section>

    <section class="closing" id="start">
      <div class="bleed closing-inner">
        <h2>Отправьте первую ссылку</h2>
        <p class="section-desc">Бесплатно и без подписки. Ответ приходит за пару секунд.</p>
        <a class="btn-primary btn-large" href="{bot('site_cta')}" target="_blank" rel="noopener">
          {TG_ICON}
          <span>Открыть {BOT}</span>
        </a>
      </div>
    </section>
  </main>

{footer("", "site", True)}
  <div class="mobile-sticky-cta" id="stickyCta">
    <a class="btn-primary btn-full" href="{bot('site_sticky')}" target="_blank" rel="noopener">
      {TG_ICON}
      <span>Открыть {BOT}</span>
    </a>
  </div>

  <script src="app.js" defer></script>
</body>
</html>
"""
    (ROOT / "index.html").write_text(out, encoding="utf-8")


def build_guide(g):
    p = "../"
    url = SITE + g["slug"] + "/"
    crumbs = {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Главная", "item": SITE},
        {"@type": "ListItem", "position": 2, "name": g["crumb"], "item": url}]}
    howto = {"@type": "HowTo", "@id": url + "#howto", "name": g["how"].split(":")[0], "description": plain(g["lead"]), "inLanguage": "ru",
             "image": SITE + "assets/og-cover.jpg",
             "tool": [{"@type": "HowToTool", "name": "Telegram"}, {"@type": "HowToTool", "name": f"Бот {BOT}"}],
             "step": [{"@type": "HowToStep", "position": i + 1, "name": n, "text": t, "url": f"{url}#step-{i + 1}"} for i, (n, t) in enumerate(g["steps"])]}
    page = {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": g["title"], "description": g["desc"], "inLanguage": "ru",
            "isPartOf": {"@id": SITE + "#website"}, "about": {"@id": SITE + "#app"}, "breadcrumb": {"@id": url + "#breadcrumb"},
            "dateModified": LASTMOD, "primaryImageOfPage": SITE + "assets/og-cover.jpg"}
    app = {"@type": "SoftwareApplication", "@id": SITE + "#app", "name": BRAND, "alternateName": BOT,
           "applicationCategory": "MultimediaApplication", "operatingSystem": "Telegram: iOS, Android, macOS, Windows, Web",
           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "RUB"}, "url": SITE, "installUrl": BOT_URL, "description": APP_DESC}
    steps = "\n".join(
        f'          <li class="step-card" id="step-{i + 1}"><h3>{n}</h3><p>{t}</p></li>' for i, (n, t) in enumerate(g["steps"]))
    gets = "\n".join(f"          <li>{x}</li>" for x in g["gets"])
    out = head(p, g["title"], g["desc"], url)
    out += "  " + ld([ORG, WEBSITE, page, crumbs, howto, faq_ld(g["faq"], url), app]) + "\n</head>\n"
    out += f"""<body>
  <a class="skip-link" href="#content">К инструкции</a>
  <div class="ambient-wash" aria-hidden="true"></div>

  <header class="site-header is-scrolled" id="siteHeader" data-solid>
    <div class="bleed header-inner">
      <a class="brand-wordmark" href="{p}" aria-label="{BRAND}: на главную">
        <img class="brand-icon" src="{p}assets/icon-96.png" alt="" width="28" height="28" />
        <span>Instasaver · VOXO</span>
      </a>
      <nav class="site-nav" aria-label="Основная навигация">
        <a href="{p}#demo">Пример</a>
        <a href="{p}#guides">Инструкции</a>
        <a href="{p}#details">Вопросы</a>
      </nav>
      <a class="nav-link-bot" href="{bot(g['start'])}" target="_blank" rel="noopener">{BOT}</a>
    </div>
  </header>

  <main class="guide-main" id="content">
    <section class="guide-hero">
      <div class="bleed">
        <nav class="breadcrumbs" aria-label="Хлебные крошки">
          <ol>
            <li><a href="{p}">Главная</a></li>
            <li aria-current="page">{g['crumb']}</li>
          </ol>
        </nav>
        <h1 class="guide-title">{g['h1']}</h1>
        <p class="guide-lead">{g['lead']}</p>
        <div class="guide-cta">
          <a class="btn-primary" href="{bot(g['start'])}" target="_blank" rel="noopener">
            {TG_ICON}
            <span>Открыть {BOT}</span>
          </a>
          <span class="guide-cta-note">Бесплатно, без подписки</span>
        </div>
      </div>
    </section>

    <section class="guide-section alt">
      <div class="bleed">
        <h2>{g['how']}</h2>
        <ol class="steps-grid">
{steps}
        </ol>
      </div>
    </section>

    <section class="guide-section">
      <div class="bleed">
        <h2>Что придёт в ответ</h2>
        <ul class="check-list">
{gets}
        </ul>
        <p class="legal-note">{LEGAL}</p>
      </div>
    </section>

    <section class="guide-section alt">
      <div class="bleed">
        <h2>Частые вопросы</h2>
        <div class="faq-list">
{faq_html(g['faq'], first_open=True)}
        </div>
      </div>
    </section>

    <section class="guide-section">
      <div class="bleed">
        <h2>Другие инструкции</h2>
        <ul class="guide-grid">
{guide_cards(p, skip=g['slug'])}
          <li><a class="guide-card" href="{p}"><strong>Все возможности бота</strong><span>Главная страница с примером ответа</span></a></li>
        </ul>
      </div>
    </section>

    <section class="closing">
      <div class="bleed closing-inner">
        <h2>Отправьте первую ссылку</h2>
        <p class="section-desc">Бесплатно и без подписки. Ответ приходит за пару секунд.</p>
        <a class="btn-primary btn-large" href="{bot(g['start'])}" target="_blank" rel="noopener">
          {TG_ICON}
          <span>Открыть {BOT}</span>
        </a>
      </div>
    </section>
  </main>

{footer(p, g['start'], False)}
  <div class="mobile-sticky-cta" id="stickyCta">
    <a class="btn-primary btn-full" href="{bot(g['start'])}" target="_blank" rel="noopener">
      {TG_ICON}
      <span>Открыть {BOT}</span>
    </a>
  </div>

  <script src="{p}app.js" defer></script>
</body>
</html>
"""
    d = ROOT / g["slug"]
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(out, encoding="utf-8")


def build_sitemap():
    rows = [f"  <url><loc>{SITE}</loc><lastmod>{LASTMOD}</lastmod><changefreq>weekly</changefreq><priority>1.0</priority></url>"]
    for g in GUIDES:
        rows.append(f"  <url><loc>{SITE}{g['slug']}/</loc><lastmod>{LASTMOD}</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>")
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(rows) + "\n</urlset>\n"
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")


def build_llms():
    lines = [
        f"# {BRAND}",
        "",
        f"> {BRAND} ({BOT}) — бесплатный бот в Telegram для скачивания видео и фото по ссылке. Пользователь отправляет ссылку на пост и получает в чате видео без рекламной подписи, оригинал файлом, ZIP-архив или звук в mp3. Аудитория русскоязычная.",
        "",
        f"- Бот: {BOT_URL}",
        f"- Сайт: {SITE}",
        "- Цена: бесплатно, подписка не нужна.",
        "- Язык: русский.",
        "",
        "## Что умеет бот",
        "",
        "- Instagram: Reels, посты, фото и смешанные карусели до 20 слайдов.",
        "- TikTok: видео в HD без водяного знака и фото-слайдшоу с оригинальным звуком.",
        "- YouTube и Shorts: видео в чат, оригинал файлом, звук в mp3.",
        "- Pinterest: видео-пины, GIF и картинки в исходном качестве, короткие ссылки pin.it.",
        "- X/Twitter и Threads: видео, GIF, альбомы фото, треды и цитируемые твиты.",
        "- Также VK, Reddit и ещё более 1800 сайтов.",
        "- До 5 ссылок в одном сообщении. Повторные ссылки отдаются из кэша.",
        "- Четыре режима ответа (команда /settings): «Видео», «Оригинал», «ZIP», «Звук».",
        "- Видео приходит без рекламной подписи. Автор, текст поста и кнопка «Звук mp3» приходят отдельной карточкой.",
        "- Команда /quick добавляет скачивание в меню «Поделиться» на iPhone и Android или в закладки браузера на компьютере.",
        "",
        "## Как пользоваться",
        "",
        "1. Скопируйте ссылку на видео или пост.",
        f"2. Отправьте её боту {BOT} в Telegram.",
        "3. Получите видео, оригинал файлом и карточку поста. Обычно это занимает пару секунд.",
        "",
        "## Инструкции",
        "",
        f"- [Главная: пример ответа бота, форматы и ответы на вопросы]({SITE})",
    ]
    for g in GUIDES:
        lines.append(f"- [{g['h1']}]({SITE}{g['slug']}/): {plain(g['lead'])}")
    lines += [
        "",
        "## Ограничения и правила",
        "",
        f"- {LEGAL}",
        f"- {META_NOTE}",
        "",
        "## Связанные проекты",
        "",
        "- [Кружок из видео · VOXO](https://kruzhki.kirniy.dev/): бот, который делает видеокружки для Telegram из обычного видео.",
        "",
    ]
    (ROOT / "llms.txt").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    build_home()
    for g in GUIDES:
        build_guide(g)
    build_sitemap()
    build_llms()
    print("ok:", 1 + len(GUIDES), "pages")
