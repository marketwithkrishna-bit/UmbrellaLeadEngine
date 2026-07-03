from pathlib import Path

from modules.storage import Storage


def test_storage_deduplicates_urls(tmp_path: Path) -> None:
    storage = Storage(tmp_path)
    assert storage.save_record({
        "Business Name": "Sample",
        "Phone": "1234567890",
        "Whatsapp": "https://wa.me/1234567890",
        "Website": "",
        "Address": "Test",
        "City": "Kolkata",
        "Category": "Hotels",
        "Google Maps URL": "https://maps.google.com/place/sample",
    }) is True
    assert storage.save_record({
        "Business Name": "Sample",
        "Phone": "1234567890",
        "Whatsapp": "https://wa.me/1234567890",
        "Website": "",
        "Address": "Test",
        "City": "Kolkata",
        "Category": "Hotels",
        "Google Maps URL": "https://maps.google.com/place/sample",
    }) is False
