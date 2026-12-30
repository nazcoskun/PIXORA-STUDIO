
from PIL import Image, ImageDraw, ImageFont
import math
import os


class DesignTools:

    def add_text(
        self,
        image,
        text,
        position=(50, 50),
        font_size=40,
        color="#FFFFFF",
        font_path=None
    ):
        result = image.copy().convert("RGB")
        draw = ImageDraw.Draw(result)

        try:
            if font_path and os.path.isfile(font_path):
                font = ImageFont.truetype(font_path, font_size)
            else:
                font = ImageFont.truetype(
                    "arial.ttf", font_size
                )
        except OSError:
            font = ImageFont.load_default()

        draw.text(
            position,
            text,
            fill=color,
            font=font,
            stroke_width=1,
            stroke_fill="#333333"
        )

        return result

    def add_polaroid(self, image, padding=25, bottom_padding=90):
        image = image.convert("RGB")

        width, height = image.size

        frame = Image.new(
            "RGB",
            (
                width + padding * 2,
                height + padding + bottom_padding
            ),
            "#FFFFFF"
        )

        frame.paste(image, (padding, padding))

        return frame

    def add_sticker(self, image, sticker="star", position=(100, 100), size=60):
        result = image.copy().convert("RGB")
        draw = ImageDraw.Draw(result)

        x, y = position

        if sticker == "star":
            points = []

            for i in range(10):
                angle = math.radians(i * 36 - 90)
                radius = size if i % 2 == 0 else size * 0.42

                px = x + math.cos(angle) * radius
                py = y + math.sin(angle) * radius

                points.append((px, py))

            draw.polygon(points, fill="#FFD166")

        elif sticker == "heart":
            draw.ellipse(
                (x - size, y - size // 2, x, y + size // 2),
                fill="#FF6B9A"
            )
            draw.ellipse(
                (x, y - size // 2, x + size, y + size // 2),
                fill="#FF6B9A"
            )
            draw.polygon(
                [
                    (x - size, y),
                    (x + size, y),
                    (x, y + size)
                ],
                fill="#FF6B9A"
            )

        elif sticker == "circle":
            draw.ellipse(
                (x - size, y - size, x + size, y + size),
                fill="#A78BFA"
            )

        else:
            raise ValueError("Bilinmeyen çıkartma.")

        return result

    def change_background(self, width, height, color="#201D2B"):
        if width <= 0 or height <= 0:
            raise ValueError("Boyutlar pozitif olmalıdır.")

        return Image.new(
            "RGB",
            (width, height),
            color
        )
