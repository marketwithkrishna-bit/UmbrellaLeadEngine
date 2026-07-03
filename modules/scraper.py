from __future__ import annotations

import asyncio
import random
import re
from typing import Any
from urllib.parse import urlparse

from playwright.async_api import BrowserContext, Page

from .selectors import (
    ADDRESS_SELECTORS,
    CATEGORY_SELECTORS,
    COOKIE_ACCEPT_SELECTORS,
    PHONE_SELECTORS,
    RESULT_LINK_SELECTORS,
    RESULT_PANEL_SELECTORS,
    SEARCH_BOX_SELECTORS,
    TITLE_SELECTORS,
    WEBSITE_SELECTORS,
)


class MapsScraper:
    def __init__(self, context: BrowserContext, delay_min: float = 0.2, delay_max: float = 1.0) -> None:
        self.context = context
        self.delay_min = delay_min
        self.delay_max = delay_max

    async def search(self, query: str) -> list[str]:
        last_error: Exception | None = None
        for attempt in range(1, 4):
            page = await self.context.new_page()
            try:
                print(f"[SEARCH] {query} (attempt {attempt}/3)")
                await self._sleep()
                await page.goto("https://www.google.com/maps", wait_until="domcontentloaded", timeout=120000)
                await self._wait_for_search_box(page)
                await self._accept_cookies(page)
                await self._sleep()
                await self._type_query(page, query)
                print(f"[SEARCH] typed: {query}")
                await self._sleep()
                await page.keyboard.press("Enter")
                await self._wait_for_results(page)
                await self._scroll_results(page)
                urls = await self._collect_links(page)
                print(f"[SEARCH] found {len(urls)} listing URLs")
                return urls
            except Exception as exc:
                last_error = exc
                print(f"[ERROR] search attempt {attempt}/3 failed: {exc}")
            finally:
                await page.close()
        raise RuntimeError(f"search failed after 3 attempts: {last_error}")

    async def scrape_listing(self, url: str, city: str, category: str) -> dict[str, Any]:
        page = await self.context.new_page()
        try:
            await self._sleep()
            await page.goto(url, wait_until="domcontentloaded", timeout=120000)
            await self._sleep()
            await page.wait_for_selector("h1, [role='heading']", state="visible", timeout=30000)
            title = await self._extract_text(page, TITLE_SELECTORS)
            address = await self._extract_text(page, ADDRESS_SELECTORS)
            phone = await self._extract_phone(page)
            website = await self._extract_website(page)
            category_name = await self._extract_text(page, CATEGORY_SELECTORS) or category
            whatsapp = f"https://wa.me/{phone}" if phone else ""
            return {
                "Business Name": title,
                "Phone": phone,
                "Whatsapp": whatsapp,
                "Website": website,
                "Address": address,
                "City": city,
                "Category": category_name,
                "Google Maps URL": self._normalize_url(url),
            }
        except Exception as exc:
            raise RuntimeError(f"detail scrape failed for {url}: {exc}") from exc
        finally:
            await page.close()

    async def _wait_for_search_box(self, page: Page) -> None:
        for selector in SEARCH_BOX_SELECTORS:
            try:
                await page.wait_for_selector(selector, state="visible", timeout=60000)
                return
            except Exception:
                continue
        raise RuntimeError("Google Maps search box did not appear")

    async def _accept_cookies(self, page: Page) -> None:
        for selector in COOKIE_ACCEPT_SELECTORS:
            try:
                button = page.locator(selector)
                if await button.count():
                    await button.first.click(timeout=5000)
                    await self._sleep()
                    print("[SEARCH] consent handled")
                    return
            except Exception:
                continue

    async def _sleep(self) -> None:
        await asyncio.sleep(random.uniform(self.delay_min, self.delay_max))

    async def _type_query(self, page: Page, query: str) -> None:
        for selector in SEARCH_BOX_SELECTORS:
            try:
                search_box = page.locator(selector)
                if await search_box.count():
                    await search_box.first.click(timeout=10000)
                    await search_box.first.clear()
                    for char in query:
                        await search_box.first.type(char, delay=70)
                    return
            except Exception:
                continue
        raise RuntimeError("Unable to locate Google Maps search input")

    async def _wait_for_results(self, page: Page) -> None:
        for selector in RESULT_PANEL_SELECTORS:
            try:
                await page.wait_for_selector(selector, state="visible", timeout=30000)
                return
            except Exception:
                continue
        await page.wait_for_function(
            "() => document.querySelectorAll('a[href*=\"/maps/place/\"]').length > 0",
            timeout=30000,
        )

    async def _scroll_results(self, page: Page) -> None:
        for _ in range(20):
            await page.mouse.wheel(0, 3000)
            await self._sleep()
            current_links = await self._collect_links(page)
            if len(current_links) >= 10:
                break

    async def _collect_links(self, page: Page) -> list[str]:
        seen: set[str] = set()
        for selector in RESULT_LINK_SELECTORS:
            try:
                elements = await page.locator(selector).element_handles()
                for handle in elements:
                    href = await handle.get_attribute("href")
                    if not href:
                        continue
                    normalized = self._normalize_url(href)
                    if normalized and "maps/place/" in normalized:
                        seen.add(normalized)
            except Exception:
                continue
        return sorted(seen)

    async def _extract_text(self, page: Page, selectors: list[str]) -> str:
        for selector in selectors:
            try:
                locator = page.locator(selector)
                if await locator.count():
                    text = (await locator.first.text_content()) or ""
                    cleaned = re.sub(r"\s+", " ", text).strip()
                    if cleaned:
                        return cleaned
            except Exception:
                continue
        try:
            body = await page.locator("body").inner_text()
            return re.sub(r"\s+", " ", body).strip()
        except Exception:
            return ""

    async def _extract_phone(self, page: Page) -> str:
        for selector in PHONE_SELECTORS:
            try:
                locator = page.locator(selector)
                if await locator.count():
                    text = (await locator.first.text_content()) or ""
                    number = self._extract_number(text)
                    if number:
                        return number
            except Exception:
                continue
        try:
            body = await page.locator("body").inner_text()
            return self._extract_number(body)
        except Exception:
            return ""

    async def _extract_website(self, page: Page) -> str:
        for selector in WEBSITE_SELECTORS:
            try:
                locator = page.locator(selector)
                if await locator.count():
                    for index in range(min(6, await locator.count())):
                        href = await locator.nth(index).get_attribute("href")
                        if not href:
                            continue
                        if href.startswith("http") and "google" not in href.lower() and "maps" not in href.lower():
                            return href
            except Exception:
                continue
        return ""

    def _extract_number(self, text: str) -> str:
        numbers = re.findall(r"\+?\d[\d\s().-]{7,}\d", text)
        for match in numbers:
            digits = re.sub(r"\D", "", match)
            if len(digits) >= 10:
                return digits
        return ""

    def _normalize_url(self, raw_url: str) -> str:
        if not raw_url:
            return ""
        if raw_url.startswith("http"):
            parsed = urlparse(raw_url)
            return f"https://{parsed.netloc}{parsed.path}" if parsed.netloc else ""
        if raw_url.startswith("/"):
            return f"https://www.google.com{raw_url}"
        return raw_url
