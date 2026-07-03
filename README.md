# Umbrella Lead Engine

Production-ready Google Maps lead scraper for West Bengal HORECA businesses.

## Features
- Playwright-based browser automation
- Chrome persistent profile at ~/Library/Application Support/Google/Chrome/Default
- Non-headless execution
- Resume-safe checkpointing and CSV persistence
- Deduplication by Google Maps URL
- Concurrent listing processing with 10 workers
- Retry handling for failed listings

## Run
1. Install dependencies:
   - `pip install -r requirements.txt`
   - `playwright install chrome`
2. Start the scraper:
   - `python main.py`

The run writes CSV rows to output/master.csv and progress state to checkpoint/state.json.
