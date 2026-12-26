"""Sertifikat va QR plakat rasmlarini chizadi."""
from io import BytesIO
from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFont

FONTS = Path(__file__).resolve().parent
GREEN, GOLD, DARK, PAPER = "#14532d", "#b7862c", "#1f2937", "#fffdf6"


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(FONTS / name), size)


def centered(d, w, y, text, size, color, bold=False, max_w=None):
    max_w = max_w or w - 200
    f = font(size, bold)
    while d.textlength(text, font=f) > max_w and size > 16:
        size -= 2
        f = font(size, bold)
    d.text((w / 2, y), text, font=f, fill=color, anchor="mm")


def to_png(img):
    out = BytesIO()
    img.save(out, "PNG")
    return out.getvalue()


def certificate(name, level, lessons, percent, points, date, username):
    w, h = 1600, 1130
    img = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle((40, 40, w - 40, h - 40), outline=GREEN, width=14)
    d.rectangle((68, 68, w - 68, h - 68), outline=GOLD, width=4)
    centered(d, w, 190, "ESDALIK SERTIFIKATI", 78, GREEN, True)
    centered(d, w, 275, "Barcha fanlar to'garagi", 36, GOLD)
    centered(d, w, 400, "Ushbu sertifikat", 32, DARK)
    centered(d, w, 500, name, 76, DARK, True)
    d.line((350, 565, w - 350, 565), fill=GOLD, width=3)
    centered(d, w, 635, "to'garak darslarini muvaffaqiyatli o'tgani uchun berildi", 32, DARK)
    for i, (value, label) in enumerate([(str(lessons), "dars"), (f"{percent}%", "to'g'ri javob"),
                                        (str(points), "ball")]):
        x = w / 2 + (i - 1) * 380
        d.text((x, 770), value, font=font(72, True), fill=GREEN, anchor="mm")
        d.text((x, 835), label, font=font(30), fill=DARK, anchor="mm")
    centered(d, w, 935, f"Daraja: {level}", 30, DARK)
    d.text((130, 1025), date, font=font(28), fill=DARK, anchor="lm")
    d.text((w - 130, 1025), f"@{username}", font=font(28), fill=DARK, anchor="rm")
    return to_png(img)


def poster(username):
    w, h = 1240, 1754  # A4, 150 dpi
    img = Image.new("RGB", (w, h), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w, 420), fill=GREEN)
    centered(d, w, 160, "Barcha fanlar to'garagi", 78, "white", True)
    centered(d, w, 290, "Bepul darslar va testlar Telegram'da", 42, "white")
    qr = qrcode.QRCode(border=2, error_correction=qrcode.constants.ERROR_CORRECT_M)
    qr.add_data(f"https://t.me/{username}")
    qr.make(fit=True)
    code = qr.make_image().convert("RGB").resize((760, 760), Image.Resampling.NEAREST)
    img.paste(code, ((w - 760) // 2, 500))
    centered(d, w, 1340, "Telefon kamerasi bilan skanerlang", 48, DARK, True)
    centered(d, w, 1430, f"@{username}", 56, GREEN, True)
    centered(d, w, 1560, "10 ta fan  •  1-11-sinf va abituriyentlar", 40, DARK)
    centered(d, w, 1635, "Test yeching, ball yig'ing, sertifikat oling", 40, GOLD, True)
    return to_png(img)
