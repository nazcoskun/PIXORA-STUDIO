
import json
import os


class ProjectManager:

    def save_project(self, project_data, path):
        try:
            with open(path, "w", encoding="utf-8") as file:
                json.dump(
                    project_data,
                    file,
                    ensure_ascii=False,
                    indent=4
                )

            return True

        except (OSError, TypeError, ValueError) as error:
            raise RuntimeError(
                f"Proje kaydedilemedi: {error}"
            )

    def load_project(self, path):
        if not os.path.isfile(path):
            raise FileNotFoundError("Proje dosyası bulunamadı.")

        try:
            with open(path, "r", encoding="utf-8") as file:
                data = json.load(file)

            if not isinstance(data, dict):
                raise ValueError("Geçersiz proje dosyası.")

            return data

        except (OSError, json.JSONDecodeError) as error:
            raise RuntimeError(
                f"Proje açılamadı: {error}"
            )
