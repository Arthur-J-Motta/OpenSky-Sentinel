
from pathlib import Path


class DataIngestion:
    SUPPORTED_FORMATS = {
        "dataset": {".csv"},
        "image": {".png", ".jpg", ".jpeg", ".bmp", ".tiff"},
        "audio": {".wav", ".mp3", ".flac", ".ogg", ".m4a"},
    }

    def __init__(self, file_path):
        self.file_path = Path(file_path)

    def validate(self):
        if not self.file_path.exists():
            raise FileNotFoundError(
                f"File not found: {self.file_path}"
            )

        if not self.file_path.is_file():
            raise ValueError(
                "The provided path is not a file."
            )

        category = self.identify_category()

        if category is None:
            raise ValueError(
                f"Unsupported file format: {self.file_path.suffix}"
            )

        return {
            "file": self.file_path.name,
            "path": str(self.file_path.resolve()),
            "extension": self.file_path.suffix.lower(),
            "category": category,
            "size_bytes": self.file_path.stat().st_size,
        }

    def identify_category(self):
        extension = self.file_path.suffix.lower()

        for category, extensions in self.SUPPORTED_FORMATS.items():
            if extension in extensions:
                return category

        return None
