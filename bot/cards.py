"""
Generated image cards (Pillow): the weekly stats card and the
"profile ready" welcome card.

Uses the bundled DejaVu Sans fonts (Latin + Cyrillic, free licence, see
bot/assets/fonts/DejaVu-LICENSE.txt). No emoji: they don't render in
standard fonts. No names or IDs on the cards — they're made to be shared.
"""
import io
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont

from bot.stats import WeeklyStats

FONT_DIR = Path(__file__).resolve().parent / "assets" / "fonts"
SIZE = (1080, 1080)

BG_TOP = (31, 41, 91)       # deep indigo
BG_BOTTOM = (17, 94, 89)    # teal
WHITE = (255, 255, 255)
MUTED = (203, 213, 225)
ACCENT = (250, 204, 21)     # warm yellow
TILE = (255, 255, 255, 28)

LABELS: Dict[str, Dict[str, str]] = {
    "title":     {"en": "My week of practice", "ru": "Моя неделя практики", "uz": "Mening amaliyot haftam"},
    "minutes":   {"en": "minutes speaking", "ru": "минут общения", "uz": "daqiqa suhbat"},
    "chats":     {"en": "partners met", "ru": "собеседников", "uz": "suhbatdosh"},
    "messages":  {"en": "messages sent", "ru": "сообщений", "uz": "xabar yuborildi"},
    "ai":        {"en": "AI practice messages", "ru": "сообщений с ИИ", "uz": "AI bilan xabar"},
    "streak":    {"en": "day streak", "ru": "дней подряд", "uz": "kun ketma-ket"},
    "footer":    {"en": "Practise with real people on LingoMatch",
                  "ru": "Практикуйся с живыми людьми в LingoMatch",
                  "uz": "LingoMatch'da haqiqiy odamlar bilan mashq qiling"},
    "ready":     {"en": "You're all set!", "ru": "Всё готово!", "uz": "Hammasi tayyor!"},
    "learning":  {"en": "Learning", "ru": "Изучаю", "uz": "O'rganyapman"},
    "level":     {"en": "Level", "ru": "Уровень", "uz": "Daraja"},
    "next_step": {"en": "Tap «Find Partner» to start your first chat",
                  "ru": "Нажми «Найти партнёра» и начни первый чат",
                  "uz": "Birinchi suhbat uchun «Partner topish»ni bosing"},
}


def _label(key: str, lang: str) -> str:
    entry = LABELS[key]
    return entry.get(lang) or entry["en"]


@lru_cache(maxsize=16)
def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(FONT_DIR / name), size)


def _background() -> Image.Image:
    img = Image.new("RGB", SIZE, BG_TOP)
    draw = ImageDraw.Draw(img)
    w, h = SIZE
    for y in range(h):
        t = y / (h - 1)
        color = tuple(int(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t) for i in range(3))
        draw.line([(0, y), (w, y)], fill=color)
    # soft decorative circles
    overlay = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    od.ellipse([w - 360, -180, w + 180, 360], fill=(255, 255, 255, 18))
    od.ellipse([-220, h - 300, 320, h + 240], fill=(255, 255, 255, 14))
    return Image.alpha_composite(img.convert("RGBA"), overlay)


def _fit(draw: ImageDraw.ImageDraw, text: str, max_width: int, size: int, bold: bool) -> ImageFont.FreeTypeFont:
    """Largest font <= size that fits max_width."""
    while size > 14:
        font = _font(size, bold)
        if draw.textlength(text, font=font) <= max_width:
            return font
        size -= 2
    return _font(size, bold)


def _brand(draw: ImageDraw.ImageDraw) -> None:
    draw.text((80, 70), "LingoMatch", font=_font(40, True), fill=ACCENT)


def _to_png(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.convert("RGB").save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def render_stats_card(stats: WeeklyStats, lang: str, week: Tuple[date, date]) -> bytes:
    img = _background()
    overlay = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    draw = ImageDraw.Draw(img)
    w, _ = SIZE

    _brand(draw)
    title = _label("title", lang)
    draw.text((80, 140), title, font=_fit(draw, title, w - 160, 64, True), fill=WHITE)
    draw.text((80, 225), f"{week[0]:%d.%m} – {week[1]:%d.%m.%Y}", font=_font(32), fill=MUTED)

    # Hero number: minutes
    draw.text((80, 300), str(stats.minutes), font=_font(200, True), fill=ACCENT)
    hero = _label("minutes", lang)
    draw.text((80, 520), hero, font=_fit(draw, hero, w - 160, 48, False), fill=WHITE)

    tiles: List[Tuple[str, int]] = [
        ("chats", stats.chats),
        ("streak", stats.streak),
        ("messages", stats.messages),
        ("ai", stats.ai_messages),
    ]
    tile_w, tile_h, gap = (w - 160 - 30) // 2, 150, 30
    for i, (key, value) in enumerate(tiles):
        x = 80 + (i % 2) * (tile_w + gap)
        y = 610 + (i // 2) * (tile_h + gap)
        od.rounded_rectangle([x, y, x + tile_w, y + tile_h], radius=28, fill=TILE)
    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img)
    for i, (key, value) in enumerate(tiles):
        x = 80 + (i % 2) * (tile_w + gap)
        y = 610 + (i // 2) * (tile_h + gap)
        draw.text((x + 30, y + 18), str(value), font=_font(68, True), fill=WHITE)
        label = _label(key, lang)
        draw.text((x + 30, y + 100), label, font=_fit(draw, label, tile_w - 60, 28, False), fill=MUTED)

    footer = _label("footer", lang)
    draw.text((80, 990), footer, font=_fit(draw, footer, w - 160, 30, False), fill=MUTED)
    return _to_png(img)


def render_welcome_card(lang: str, learning: str, level: str) -> bytes:
    img = _background()
    draw = ImageDraw.Draw(img)
    w, _ = SIZE

    _brand(draw)
    ready = _label("ready", lang)
    draw.text((80, 300), ready, font=_fit(draw, ready, w - 160, 110, True), fill=WHITE)

    rows = [(_label("learning", lang), learning or "-"), (_label("level", lang), level or "-")]
    y = 480
    for label, value in rows:
        draw.text((80, y), label, font=_font(36), fill=MUTED)
        draw.text((80, y + 48), value, font=_fit(draw, value, w - 160, 72, True), fill=ACCENT)
        y += 170

    nxt = _label("next_step", lang)
    draw.text((80, 940), nxt, font=_fit(draw, nxt, w - 160, 34, False), fill=WHITE)
    return _to_png(img)
