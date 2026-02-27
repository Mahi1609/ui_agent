# backend/services/zip_service.py

import zipfile
import shutil
from pathlib import Path

from config import ALLOWED_EXTENSIONS


class ZipService:

    @staticmethod
    def validate_zip(file_name: str):
        if not file_name.lower().endswith(tuple(ALLOWED_EXTENSIONS)):
            raise ValueError("Only ZIP files are allowed")

    @staticmethod
    def extract_zip(zip_path: Path, extract_to: Path):
        if extract_to.exists():
            shutil.rmtree(extract_to)

        extract_to.mkdir(parents=True, exist_ok=True)

        with zipfile.ZipFile(zip_path, "r") as zip_ref:
            zip_ref.extractall(extract_to)

    @staticmethod
    def create_zip(source_dir: Path, output_zip: Path):
        shutil.make_archive(
            base_name=str(output_zip.with_suffix("")),
            format="zip",
            root_dir=source_dir
        )