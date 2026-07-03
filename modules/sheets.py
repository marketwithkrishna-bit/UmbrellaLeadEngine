from __future__ import annotations

import os
from typing import Any

from config.settings import GOOGLE_SHEETS_CREDENTIALS_JSON, GOOGLE_SHEETS_SPREADSHEET_ID, GOOGLE_SHEETS_WORKSHEET_NAME


class GoogleSheetsStreamer:
    def __init__(self) -> None:
        self.enabled = bool(GOOGLE_SHEETS_CREDENTIALS_JSON and GOOGLE_SHEETS_SPREADSHEET_ID)
        self.spreadsheet_id = GOOGLE_SHEETS_SPREADSHEET_ID
        self.worksheet_name = GOOGLE_SHEETS_WORKSHEET_NAME
        self.client = None

    async def append_record(self, record: dict[str, Any]) -> None:
        if not self.enabled:
            return
        try:
            import gspread
            from google.auth import default

            if self.client is None:
                creds, _ = default()
                self.client = gspread.authorize(creds)
            sheet = self.client.open_by_key(self.spreadsheet_id).worksheet(self.worksheet_name)
            sheet.append_row([
                record.get("Business Name", ""),
                record.get("Phone", ""),
                record.get("Whatsapp", ""),
                record.get("Website", ""),
                record.get("Address", ""),
                record.get("City", ""),
                record.get("Category", ""),
                record.get("Google Maps URL", ""),
            ])
            print("[SHEETS] appended lead")
        except Exception as exc:
            print(f"[ERROR] sheets append failed: {exc}")
