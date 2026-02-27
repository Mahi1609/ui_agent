# backend/agents/analyzer.py

from pathlib import Path


class ProjectAnalyzer:
    """
    Analyzes a frontend project structure and extracts
    framework, build tool, components, and styling info.
    Handles ZIPs with nested root folders.
    """

    def __init__(self, extracted_root: Path):
        self.extracted_root = extracted_root
        self.project_root = self._detect_project_root()
        self.src_dir = self.project_root / "src"

    # -------------------------
    # Root detection
    # -------------------------
    def _detect_project_root(self) -> Path:
        """
        If the extracted folder contains exactly one directory
        and that directory contains package.json,
        treat it as the project root.
        """
        items = list(self.extracted_root.iterdir())

        if (
            len(items) == 1
            and items[0].is_dir()
            and (items[0] / "package.json").exists()
        ):
            return items[0]

        return self.extracted_root

    # -------------------------
    # Main analysis
    # -------------------------
    def analyze(self) -> dict:
        analysis = {
            "framework": None,
            "build_tool": None,
            "entry_file": None,
            "app_file": None,
            "components": [],
            "styling": [],
            "possible_targets": [],
            "project_root": str(self.project_root.name),
        }

        self._detect_framework_and_tool(analysis)
        self._detect_entry_and_app_files(analysis)
        self._detect_components(analysis)
        self._detect_styling(analysis)

        return analysis

    # -------------------------
    # Detection helpers
    # -------------------------
    def _detect_framework_and_tool(self, analysis: dict):
        if (self.project_root / "package.json").exists():
            analysis["framework"] = "react"

            if (self.project_root / "vite.config.js").exists():
                analysis["build_tool"] = "vite"
            else:
                analysis["build_tool"] = "cra"

    def _detect_entry_and_app_files(self, analysis: dict):
        possible_entries = [
            "main.jsx",
            "main.tsx",
            "index.jsx",
            "index.js",
            "index.tsx",
        ]

        for entry in possible_entries:
            entry_path = self.src_dir / entry
            if entry_path.exists():
                analysis["entry_file"] = str(entry_path.relative_to(self.project_root))
                break

        app_path = self.src_dir / "App.jsx"
        if app_path.exists():
            analysis["app_file"] = str(app_path.relative_to(self.project_root))

    def _detect_components(self, analysis: dict):
        components_dir = self.src_dir / "components"

        if not components_dir.exists():
            return

        for file in components_dir.rglob("*"):
            if file.suffix in {".jsx", ".tsx"}:
                rel_path = str(file.relative_to(self.project_root))
                analysis["components"].append(rel_path)
                analysis["possible_targets"].append(file.name)

    def _detect_styling(self, analysis: dict):
        if (self.project_root / "tailwind.config.js").exists():
            analysis["styling"].append("tailwind")

        for file in self.src_dir.rglob("*"):
            if file.suffix == ".css":
                analysis["styling"].append("css")
                break
            if file.suffix in {".scss", ".sass"}:
                analysis["styling"].append("scss")
                break