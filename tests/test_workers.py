import asyncio

from modules.workers import WorkerPool


class DummyStorage:
    def __init__(self) -> None:
        self.saved: list[dict] = []

    def save_record(self, record: dict) -> bool:
        self.saved.append(record)
        return True


class DummyScraper:
    def __init__(self) -> None:
        self.search_calls: list[str] = []
        self.scraped: list[tuple[str, str, str]] = []

    async def search(self, query: str) -> list[str]:
        self.search_calls.append(query)
        return [f"https://maps.example/{query}"]

    async def scrape_listing(self, url: str, city: str, category: str) -> dict:
        self.scraped.append((url, city, category))
        return {
            "Business Name": f"{category} in {city}",
            "Phone": "1234567890",
            "Whatsapp": "https://wa.me/1234567890",
            "Website": "",
            "Address": "Test address",
            "City": city,
            "Category": category,
            "Google Maps URL": url,
        }


def test_worker_pool_uses_search_and_saves_leads() -> None:
    scraper = DummyScraper()
    storage = DummyStorage()
    pool = WorkerPool(scraper=scraper, storage=storage, max_workers=1)

    results = asyncio.run(pool.run([
        {"city": "Kolkata", "keyword": "Hotels", "query": "Hotels in Kolkata"}
    ]))

    assert len(results) == 1
    assert scraper.search_calls == ["Hotels in Kolkata"]
    assert len(storage.saved) == 1
    assert storage.saved[0]["Business Name"] == "Hotels in Kolkata"
