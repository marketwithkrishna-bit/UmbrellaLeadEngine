import asyncio
import contextlib
import random
from typing import Any


class WorkerPool:
    def __init__(self, scraper, storage, sheet_streamer=None, max_workers: int = 10) -> None:
        self.scraper = scraper
        self.storage = storage
        self.sheet_streamer = sheet_streamer
        self.max_workers = max(1, max_workers)

    async def run(self, tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
        queue: asyncio.Queue[dict[str, Any]] = asyncio.Queue()
        for task in tasks:
            queue.put_nowait(task)

        results: list[dict[str, Any]] = []
        detail_semaphore = asyncio.Semaphore(1)

        async def worker(worker_id: int) -> None:
            while True:
                try:
                    task = await asyncio.wait_for(queue.get(), timeout=1.0)
                except asyncio.TimeoutError:
                    break

                try:
                    city = task.get("city", "")
                    keyword = task.get("keyword", "")
                    print(f"[W{worker_id}] {city} | {keyword}")

                    query = task.get("query") or f"{keyword} in {city}"
                    urls = await self.scraper.search(query)
                    if not urls:
                        print(f"[W{worker_id}] no URLs found for {query}")
                        queue.task_done()
                        await asyncio.sleep(random.uniform(0.2, 0.8))
                        continue

                    for url in urls:
                        async with detail_semaphore:
                            data = await self.scraper.scrape_listing(url, city, keyword)

                        if not data:
                            continue

                        saved = False
                        if hasattr(self.storage, "save_record"):
                            saved = self.storage.save_record(data)

                        if saved:
                            results.append(data)
                            print(f"[SAVED] {data.get('Business Name') or data.get('name') or 'unknown'}")
                            if self.sheet_streamer is not None:
                                await self.sheet_streamer.append_record(data)
                        else:
                            print(f"[DUPLICATE] {data.get('Google Maps URL', '')}")

                except Exception as exc:
                    print(f"[ERROR] {exc}")

                queue.task_done()
                await asyncio.sleep(random.uniform(0.2, 0.8))

        workers = [asyncio.create_task(worker(i)) for i in range(self.max_workers)]
        await queue.join()
        for worker_task in workers:
            worker_task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                await worker_task
        return results