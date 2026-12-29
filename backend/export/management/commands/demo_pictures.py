"""Simple drawn photos for the demonstration items: the item, a ruler and a yellow label."""

import io

from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image, ImageDraw

DARK, GREY, SCREEN = "#22272b", "#8b959c", "#3d6f91"


def draw_item(draw: ImageDraw.ImageDraw, kind: str) -> None:
    if kind == "Laptop":
        draw.rounded_rectangle((190, 90, 450, 260), 10, fill=DARK)
        draw.rectangle((202, 102, 438, 248), fill=SCREEN)
        draw.polygon([(160, 330), (480, 330), (450, 262), (190, 262)], fill=GREY)
    elif kind == "Computer":
        draw.rounded_rectangle((250, 70, 390, 340), 8, fill=DARK)
        draw.rectangle((268, 92, 372, 112), fill=GREY)
        draw.ellipse((308, 150, 332, 174), outline=SCREEN, width=4)
    elif kind == "Mobile device":
        draw.rounded_rectangle((255, 60, 385, 340), 18, fill=DARK)
        draw.rounded_rectangle((264, 72, 376, 328), 10, fill=SCREEN)
    elif kind == "Hard drive":
        draw.rounded_rectangle((210, 80, 430, 340), 10, fill=GREY)
        draw.ellipse((235, 100, 405, 270), fill="#c4ccd1", outline=DARK, width=3)
        draw.ellipse((305, 170, 335, 200), fill=DARK)
    elif kind in ("USB storage", "Memory card"):
        draw.rounded_rectangle((230, 170, 380, 240), 10, fill=DARK)
        draw.rectangle((380, 184, 430, 226), fill="#c4ccd1")
    elif kind in ("Digital document", "Network data", "Image"):
        draw.rectangle((235, 70, 405, 330), fill="#f4f4ef", outline=GREY)
        for line in range(95, 310, 22):
            draw.line((255, line, 385, line), fill=GREY, width=4)
    else:
        draw.rounded_rectangle((190, 160, 450, 270), 12, fill=DARK)
        for light in range(215, 330, 28):
            draw.ellipse((light, 208, light + 12, 220), fill="#6fd08c")


def item_photo(kind: str = "Other", seal: str = "") -> SimpleUploadedFile:
    picture = Image.new("RGB", (640, 480), "#cfd3cf")
    draw = ImageDraw.Draw(picture)
    draw.rectangle((0, 360, 640, 480), fill="#b9beb9")
    draw_item(draw, kind)
    draw.rectangle((40, 400, 340, 428), fill="#f7f7f2", outline=DARK)
    for mark in range(11):
        draw.line((50 + mark * 28, 400, 50 + mark * 28, 412), fill=DARK, width=2)
    draw.rectangle((430, 376, 610, 452), fill="#f2b705", outline=DARK)
    draw.text((444, 386), "EVIDENCE", fill=DARK, font_size=18)
    draw.text((444, 416), seal, fill=DARK, font_size=22)
    file = io.BytesIO()
    picture.save(file, "PNG", optimize=True)
    return SimpleUploadedFile("item_photo.png", file.getvalue())
