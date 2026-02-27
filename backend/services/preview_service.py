# backend/services/preview_service.py

import shutil
import subprocess
import socket
import os
from pathlib import Path
import re
import time


class PreviewService:

    @staticmethod
    def find_frontend_root(base_dir: Path) -> Path:
        """
        Find directory containing package.json
        """
        for path in base_dir.rglob("package.json"):
            return path.parent

        raise RuntimeError("Could not find package.json in uploaded project")

    @staticmethod
    def prepare_preview(original_dir: Path, modified_dir: Path, preview_dir: Path):
        """
        Create preview by copying the REAL frontend root
        and overlaying modified files.
        """

        if preview_dir.exists():
            shutil.rmtree(preview_dir)

        # 1. Find actual frontend root (where package.json lives)
        frontend_root = PreviewService.find_frontend_root(original_dir)

        # 2. Copy frontend root → preview
        shutil.copytree(frontend_root, preview_dir)

        # 3. Overlay modified files
        for modified_file in modified_dir.rglob("*"):
            if modified_file.is_file():
                relative_path = modified_file.relative_to(modified_dir)
                target_path = preview_dir / relative_path
                target_path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(modified_file, target_path)


    @staticmethod
    def get_free_port() -> int:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.bind(("", 0))
            return s.getsockname()[1]
        

    @staticmethod
    def install_dependencies(project_root: Path):
        subprocess.run(
            "npm install --legacy-peer-deps",
            cwd=project_root,
            shell=True,
            check=True,
            capture_output=True,
            text=True
        )

    @staticmethod
    def start_dev_server(project_root: Path):
        env = os.environ.copy()
        env["HOST"] = "0.0.0.0"

        package_json = project_root / "package.json"
        pkg = package_json.read_text(encoding="utf-8").lower()

        if "next" in pkg:
            cmd = "npm run dev"
        elif '"dev"' in pkg:
            cmd = "npm run dev"
        elif '"start"' in pkg:
            cmd = "npm start"
        else:
            raise RuntimeError("No dev/start script found")

        process = subprocess.Popen(
            cmd,
            cwd=project_root,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            shell=True,
            text=True,
            bufsize=1
        )

        return process
    


    @staticmethod
    def wait_for_dev_server(process, timeout=30) -> int:
        """
        Wait for Next.js / dev server to print its running port.
        """
        start = time.time()
        port = None

        while time.time() - start < timeout:
            line = process.stdout.readline()
            if not line:
                continue

            print("[PREVIEW]", line.strip())

            # Match Next.js / Vite output
            match = re.search(r"localhost:(\d+)", line)
            if match:
                port = int(match.group(1))
                break

        if not port:
            raise RuntimeError("Dev server did not expose a port")

        return port