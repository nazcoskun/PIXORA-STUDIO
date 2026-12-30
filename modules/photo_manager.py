
from PIL import Image, ImageOps, ImageTk
import os


class PhotoManager:

    def __init__(self):
        self.photos = []
        self.thumbnails = []

    def add_photos(self, paths):
        added = []

        for path in paths:
            try:
                image = Image.open(path)
                image = ImageOps.exif_transpose(image).convert("RGB")

                photo = {
                    "path": os.path.abspath(path),
                    "image": image.copy(),
                    "name": os.path.basename(path)
                }

                self.photos.append(photo)
                added.append(photo)

            except Exception as error:
                print(f"Fotoğraf yüklenemedi: {path} - {error}")

        return added

    def remove_photo(self, index):
        if 0 <= index < len(self.photos):
            return self.photos.pop(index)

        return None

    def replace_photo(self, index, path):
        if 0 <= index < len(self.photos):
            try:
                image = Image.open(path)
                image = ImageOps.exif_transpose(image).convert("RGB")

                self.photos[index] = {
                    "path": os.path.abspath(path),
                    "image": image.copy(),
                    "name": os.path.basename(path)
                }

                return True

            except Exception as error:
                print("Fotoğraf değiştirme hatası:", error)

        return False

    def get_photo_count(self):
        return len(self.photos)

    def create_thumbnail(self, image, size=(100, 80)):
        thumbnail = image.copy()
        thumbnail.thumbnail(size, Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(thumbnail)
