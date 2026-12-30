
from PIL import Image
import os


class ExportManager:

    def export_image(
        self,
        image,
        path,
        width=None,
        height=None,
        quality=95
    ):

        if image is None:
            raise ValueError("Dışa aktarılacak görsel bulunamadı.")

        if not 1 <= quality <= 100:
            raise ValueError("Kalite 1 ile 100 arasında olmalıdır.")

        result = image.copy()

        if width is not None or height is not None:
            if width is None or height is None:
                raise ValueError("Genişlik ve yükseklik birlikte girilmelidir.")

            if width <= 0 or height <= 0:
                raise ValueError("Çözünürlük pozitif olmalıdır.")

            result.thumbnail(
                (width, height),
                Image.Resampling.LANCZOS
            )

        extension = os.path.splitext(path)[1].lower()

        if extension in [".jpg", ".jpeg"]:
            result.convert("RGB").save(
                path,
                "JPEG",
                quality=quality,
                optimize=True
            )

        elif extension == ".png":
            result.save(
                path,
                "PNG",
                optimize=True
            )

        else:
            raise ValueError("Yalnızca PNG ve JPG desteklenmektedir.")

        return True
