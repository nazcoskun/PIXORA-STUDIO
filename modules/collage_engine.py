
from PIL import Image, ImageOps, ImageDraw


class CollageEngine:

    def __init__(self):
        self.templates = {
            2: [
                (0, 0, 0.5, 1),
                (0.5, 0, 0.5, 1)
            ],

            3: [
                (0, 0, 0.65, 1),
                (0.65, 0, 0.35, 0.5),
                (0.65, 0.5, 0.35, 0.5)
            ],

            4: [
                (0, 0, 0.5, 0.5),
                (0.5, 0, 0.5, 0.5),
                (0, 0.5, 0.5, 0.5),
                (0.5, 0.5, 0.5, 0.5)
            ],

            6: [
                (0, 0, 1/3, 0.5),
                (1/3, 0, 1/3, 0.5),
                (2/3, 0, 1/3, 0.5),
                (0, 0.5, 1/3, 0.5),
                (1/3, 0.5, 1/3, 0.5),
                (2/3, 0.5, 1/3, 0.5)
            ],

            9: [
                (col/3, row/3, 1/3, 1/3)
                for row in range(3)
                for col in range(3)
            ],

            12: [
                (col/4, row/3, 1/4, 1/3)
                for row in range(3)
                for col in range(4)
            ]
        }

    def get_templates(self):
        return list(self.templates.keys())

    def create_collage(
        self,
        photos,
        template_count=4,
        width=1600,
        height=1200,
        gap=12,
        background="#201D2B",
        border=0,
        border_color="#A78BFA"
    ):

        if template_count not in self.templates:
            raise ValueError("Geçersiz kolaj şablonu.")

        if not photos:
            raise ValueError("Önce fotoğraf yüklemelisiniz.")

        if width <= 0 or height <= 0:
            raise ValueError("Görsel boyutları geçersiz.")

        if gap < 0 or border < 0:
            raise ValueError("Boşluk ve kenarlık negatif olamaz.")

        layout = self.templates[template_count]

        canvas = Image.new(
            "RGB",
            (width, height),
            background
        )

        draw = ImageDraw.Draw(canvas)

        for index, (x, y, w, h) in enumerate(layout):

            if index >= len(photos):
                break

            photo = photos[index]

            if isinstance(photo, dict):
                image = photo["image"]
            else:
                image = photo

            image = image.copy().convert("RGB")

            left = round(x * width) + gap
            top = round(y * height) + gap
            right = round((x + w) * width) - gap
            bottom = round((y + h) * height) - gap

            if right <= left or bottom <= top:
                continue

            if border > 0:
                draw.rectangle(
                    (left, top, right - 1, bottom - 1),
                    fill=border_color
                )

                left += border
                top += border
                right -= border
                bottom -= border

            if right <= left or bottom <= top:
                continue

            cell_width = right - left
            cell_height = bottom - top

            fitted = ImageOps.fit(
                image,
                (cell_width, cell_height),
                method=Image.Resampling.LANCZOS,
                centering=(0.5, 0.5)
            )

            canvas.paste(fitted, (left, top))

        return canvas

    def save_collage(self, image, path, quality=95):
        extension = path.lower()

        if extension.endswith(".jpg") or extension.endswith(".jpeg"):
            image.save(
                path,
                "JPEG",
                quality=quality,
                optimize=True
            )
        else:
            image.save(
                path,
                "PNG",
                optimize=True
            )
