
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
import numpy as np


class ImageEditor:

    def __init__(self):
        self.original_image = None
        self.current_image = None

    def load_image(self, image):
        self.original_image = image.copy().convert("RGB")
        self.current_image = self.original_image.copy()
        return self.current_image.copy()

    def reset(self):
        if self.original_image is None:
            raise ValueError("Önce fotoğraf yüklemelisiniz.")

        self.current_image = self.original_image.copy()
        return self.current_image.copy()

    def check_image(self):
        if self.current_image is None:
            raise ValueError("Düzenlenecek fotoğraf bulunamadı.")

    def brightness(self, value):
        self.check_image()
        enhancer = ImageEnhance.Brightness(self.current_image)
        self.current_image = enhancer.enhance(value)
        return self.current_image.copy()

    def contrast(self, value):
        self.check_image()
        enhancer = ImageEnhance.Contrast(self.current_image)
        self.current_image = enhancer.enhance(value)
        return self.current_image.copy()

    def saturation(self, value):
        self.check_image()
        enhancer = ImageEnhance.Color(self.current_image)
        self.current_image = enhancer.enhance(value)
        return self.current_image.copy()

    def sharpness(self, value):
        self.check_image()
        enhancer = ImageEnhance.Sharpness(self.current_image)
        self.current_image = enhancer.enhance(value)
        return self.current_image.copy()

    def black_white(self):
        self.check_image()
        self.current_image = ImageOps.grayscale(
            self.current_image
        ).convert("RGB")
        return self.current_image.copy()

    def sepia(self):
        self.check_image()

        image_array = np.array(
            self.current_image,
            dtype=np.float32
        )

        matrix = np.array([
            [0.393, 0.769, 0.189],
            [0.349, 0.686, 0.168],
            [0.272, 0.534, 0.131]
        ])

        sepia_array = image_array @ matrix.T
        sepia_array = np.clip(sepia_array, 0, 255)

        self.current_image = Image.fromarray(
            sepia_array.astype(np.uint8)
        )

        return self.current_image.copy()

    def blur(self, radius=2):
        self.check_image()
        self.current_image = self.current_image.filter(
            ImageFilter.GaussianBlur(radius)
        )
        return self.current_image.copy()

    def crop(self, left, top, right, bottom):
        self.check_image()

        width, height = self.current_image.size

        if not (
            0 <= left < right <= width
            and 0 <= top < bottom <= height
        ):
            raise ValueError("Kırpma koordinatları geçersiz.")

        self.current_image = self.current_image.crop(
            (left, top, right, bottom)
        )

        return self.current_image.copy()

    def apply_filter(self, filter_name):
        self.check_image()

        if filter_name == "black_white":
            return self.black_white()

        elif filter_name == "sepia":
            return self.sepia()

        elif filter_name == "blur":
            return self.blur()

        elif filter_name == "sharpen":
            self.current_image = self.current_image.filter(
                ImageFilter.SHARPEN
            )

        elif filter_name == "smooth":
            self.current_image = self.current_image.filter(
                ImageFilter.SMOOTH
            )

        else:
            raise ValueError("Bilinmeyen filtre.")

        return self.current_image.copy()

    def get_image(self):
        self.check_image()
        return self.current_image.copy()
