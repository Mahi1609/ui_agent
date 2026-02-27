# backend/services/file_service.py

from pathlib import Path


class FileService:

    @staticmethod
    def read_file(file_path: Path) -> str:
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        return file_path.read_text(encoding="utf-8")

    @staticmethod
    def write_file(file_path: Path, content: str):
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")

    @staticmethod
    def find_file(root_dir: Path, filename: str) -> Path:
        """
        Recursively search for a file inside root_dir.
        Returns the first match.
        """
        matches = list(root_dir.rglob(filename))
        if not matches:
            raise FileNotFoundError(
                f"Could not locate {filename} inside {root_dir}"
            )
        return matches[0]