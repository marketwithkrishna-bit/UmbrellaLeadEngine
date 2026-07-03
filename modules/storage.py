from __future__ import annotations

import csv
import os
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

from config.settings import ROOT


class LeadStorage:
    def __init__(self, root_dir: str | Path | None = None, output_path: str | Path | None = None) -> None:
        self.root_dir = Path(root_dir or ROOT)
        self.checkpoint_dir = self.root_dir / "checkpoint"
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = self.checkpoint_dir / "leads.sqlite3"
        configured_output = output_path or os.getenv("LEADS_OUTPUT_PATH")
        if configured_output:
            self.output_path = Path(configured_output)
        else:
            self.output_path = self.root_dir / "output" / "master.csv"
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self._initialize()
        self._ensure_csv_header()

    def _initialize(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS leads (
                url TEXT PRIMARY KEY,
                business_name TEXT,
                phone TEXT,
                whatsapp TEXT,
                website TEXT,
                address TEXT,
                city TEXT,
                category TEXT,
                created_at TEXT
            )
            """
        )
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS checkpoints (
                task_key TEXT PRIMARY KEY,
                status TEXT NOT NULL,
                error TEXT,
                updated_at TEXT
            )
            """
        )
        self.conn.commit()

    def _ensure_csv_header(self) -> None:
        if self.output_path.exists() and self.output_path.stat().st_size > 0:
            return
        with self.output_path.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(
                fh,
                fieldnames=[
                    "Business Name",
                    "Phone",
                    "Whatsapp",
                    "Website",
                    "Address",
                    "City",
                    "Category",
                    "Google Maps URL",
                ],
            )
            writer.writeheader()

    def save_record(self, record: dict[str, Any]) -> bool:
        url = (record.get("Google Maps URL") or "").strip()
        if not url:
            return False
        existing = self.conn.execute("SELECT 1 FROM leads WHERE url = ?", (url,)).fetchone()
        if existing:
            return False
        self.conn.execute(
            """
            INSERT INTO leads (url, business_name, phone, whatsapp, website, address, city, category, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                url,
                record.get("Business Name", ""),
                record.get("Phone", ""),
                record.get("Whatsapp", ""),
                record.get("Website", ""),
                record.get("Address", ""),
                record.get("City", ""),
                record.get("Category", ""),
                datetime.utcnow().isoformat(),
            ),
        )
        self.conn.commit()
        with self.output_path.open("a", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(
                fh,
                fieldnames=[
                    "Business Name",
                    "Phone",
                    "Whatsapp",
                    "Website",
                    "Address",
                    "City",
                    "Category",
                    "Google Maps URL",
                ],
            )
            writer.writerow({
                "Business Name": record.get("Business Name", ""),
                "Phone": record.get("Phone", ""),
                "Whatsapp": record.get("Whatsapp", ""),
                "Website": record.get("Website", ""),
                "Address": record.get("Address", ""),
                "City": record.get("City", ""),
                "Category": record.get("Category", ""),
                "Google Maps URL": url,
            })
        return True

    def is_task_completed(self, task_key: str) -> bool:
        row = self.conn.execute("SELECT 1 FROM checkpoints WHERE task_key = ? AND status = 'done'", (task_key,)).fetchone()
        return row is not None

    def mark_task_completed(self, task_key: str) -> None:
        self.conn.execute(
            "INSERT OR REPLACE INTO checkpoints (task_key, status, error, updated_at) VALUES (?, 'done', NULL, ?)",
            (task_key, datetime.utcnow().isoformat()),
        )
        self.conn.commit()

    def mark_task_failed(self, task_key: str, error: str) -> None:
        self.conn.execute(
            "INSERT OR REPLACE INTO checkpoints (task_key, status, error, updated_at) VALUES (?, 'failed', ?, ?)",
            (task_key, error, datetime.utcnow().isoformat()),
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()


Storage = LeadStorage