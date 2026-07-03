import asyncio
import json
from pathlib import Path
from typing import Any

from playwright.async_api import async_playwright

from config.settings import HEADLESS, MAX_WORKERS, ROOT, STATE
from .scraper import MapsScraper
from .sheets import GoogleSheetsStreamer
from .storage import LeadStorage
from .workers import WorkerPool


class LeadLauncher:
    def __init__(self, root: Path | None = None) -> None:
        self.root = root or ROOT
        self.state = STATE
        self.storage = LeadStorage(root_dir=self.root)
        self.sheets = GoogleSheetsStreamer()
        self.max_workers = MAX_WORKERS
        self.headless = HEADLESS

    def _load_json(self, path: Path) -> list[dict[str, Any]] | list[str]:
        if not path.exists():
            return []
        return json.loads(path.read_text(encoding="utf-8"))

    def _build_tasks(self) -> list[dict[str, Any]]:
        cities = self._load_json(self.root / "config" / "cities.json")
        keywords = self._load_json(self.root / "config" / "keywords.json")
        tasks: list[dict[str, Any]] = []
        for city in cities:
            for keyword in keywords:
                tasks.append({
                    "city": city,
                    "keyword": keyword,
                    "category": keyword,
                    "query": f"{keyword} in {city}, {self.state}",
                })
        return tasks

    async def run(self) -> None:
        tasks = self._build_tasks()
        print(f"[LAUNCHER] total search tasks: {len(tasks)}")

        async with async_playwright() as playwright:
            profile_dir = self.root / "chrome_profile_maps"
            profile_dir.mkdir(parents=True, exist_ok=True)
            context = await playwright.chromium.launch_persistent_context(
                user_data_dir=str(profile_dir),
                channel="chrome",
                headless=self.headless,
                viewport={"width": 1440, "height": 1200},
                args=[
                    "--no-first-run",
                    "--no-default-browser-check",
                    "--disable-blink-features=AutomationControlled",
                    "--disable-extensions",
                    "--disable-dev-shm-usage",
                ],
            )
            try:
                scraper = MapsScraper(context)
                pool = WorkerPool(
                    scraper=scraper,
                    storage=self.storage,
                    sheet_streamer=self.sheets,
                    max_workers=self.max_workers,
                )
                results = await pool.run(tasks)
                print(f"[LAUNCHER] completed {len(results)} leads")
                print(f"[LAUNCHER] CSV backup: {self.storage.output_path}")
                print(f"[LAUNCHER] Google Sheets: {'enabled' if self.sheets.enabled else 'disabled'}")
            finally:
                try:
                    await context.close()
                except Exception as exc:
                    print(f"[WARN] failed to close browser context cleanly: {exc}")


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    asyncio.run(LeadLauncher(root).run())