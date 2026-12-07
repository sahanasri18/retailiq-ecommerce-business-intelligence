"""Launch the Streamlit app in CI and capture a full-page browser screenshot."""
from __future__ import annotations

import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ARTIFACT_DIR = ROOT / "artifacts"
APP_URL = "http://127.0.0.1:8501"


def wait_for_streamlit(process: subprocess.Popen, timeout: int = 60) -> None:
    deadline = time.time() + timeout
    health_url = f"{APP_URL}/_stcore/health"
    while time.time() < deadline:
        if process.poll() is not None:
            raise RuntimeError("Streamlit exited before becoming healthy")
        try:
            with urllib.request.urlopen(health_url, timeout=2) as response:
                if response.status == 200:
                    return
        except (urllib.error.URLError, TimeoutError):
            time.sleep(1)
    raise TimeoutError("Streamlit did not become healthy within 60 seconds")


def main() -> None:
    ARTIFACT_DIR.mkdir(exist_ok=True)
    environment = os.environ.copy()
    environment.setdefault("STREAMLIT_BROWSER_GATHER_USAGE_STATS", "false")
    process = subprocess.Popen(
        [
            sys.executable, "-m", "streamlit", "run", str(ROOT / "app.py"),
            "--server.headless=true", "--server.address=127.0.0.1",
            "--server.port=8501",
        ],
        cwd=ROOT,
        env=environment,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.STDOUT,
    )
    try:
        wait_for_streamlit(process)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page(viewport={"width": 1440, "height": 1100},
                                    device_scale_factor=1)
            page.goto(APP_URL, wait_until="networkidle", timeout=60000)
            page.get_by_text("Business overview").wait_for(timeout=30000)
            page.screenshot(
                path=str(ARTIFACT_DIR / "retailiq-dashboard.png"),
                full_page=True,
            )
            browser.close()
        print(f"Dashboard screenshot saved to {ARTIFACT_DIR / 'retailiq-dashboard.png'}")
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


if __name__ == "__main__":
    main()
