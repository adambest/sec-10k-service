from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

CACHE_DIR = BASE_DIR / "cache"
CACHE_DIR.mkdir(exist_ok=True)

DEFAULT_OUTPUT_DIR = BASE_DIR / "reports"
DEFAULT_OUTPUT_DIR.mkdir(exist_ok=True)

SEC_TICKER_CACHE = CACHE_DIR / "company_tickers.json"

SEC_HEADERS = {
    "User-Agent": "Adam Best adam.r.best@gmail.com",
    "Accept-Encoding": "gzip, deflate",
    "Accept": "application/json,text/html",
}

SEC_RATE_LIMIT_SECONDS = 0.15