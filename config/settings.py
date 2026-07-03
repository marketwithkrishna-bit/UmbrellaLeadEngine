import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

OUTPUT_DIR = ROOT / "output"
CHECKPOINT_DIR = ROOT / "checkpoint"
LOG_DIR = ROOT / "logs"

MASTER_CSV = OUTPUT_DIR / "master.csv"

HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"
MAX_WORKERS = int(os.getenv("MAX_WORKERS", "10"))
STATE = os.getenv("STATE", "West Bengal")

RESUME_MODE = os.getenv("RESUME_MODE", "false").lower() == "true"
GOOGLE_SHEETS_CREDENTIALS_JSON = os.getenv("GOOGLE_SHEETS_CREDENTIALS_JSON", "")
GOOGLE_SHEETS_SPREADSHEET_ID = os.getenv("GOOGLE_SHEETS_SPREADSHEET_ID", "")
GOOGLE_SHEETS_WORKSHEET_NAME = os.getenv("GOOGLE_SHEETS_WORKSHEET_NAME", "Leads")


