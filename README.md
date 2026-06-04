# SEC 10-K Downloader API

A production-ready FastAPI service for downloading the latest SEC 10-K filings and converting them to PDF.

## Features

* SEC EDGAR API integration
* Async concurrent downloads
* HTML → PDF conversion
* Dockerized deployment
* FastAPI Swagger docs
* Company name → CIK resolution
* SEC-compliant rate limiting
* Retry handling

---

# Requirements

* Docker Desktop
* Docker Compose

---

# Quick Start

## Clone Repository

```bash
git clone https://github.com/your-org/sec-10k-service.git

cd sec-10k-service
```

---

## Build Container

```bash
docker compose build
```

---

## Start API

```bash
docker compose up
```

API available at:

```text
http://localhost:8000
```

Swagger docs:

```text
http://localhost:8000/docs
```

---

# Example Request

```bash
curl -X POST \
  'http://localhost:8000/download-10ks' \
  -H 'Content-Type: application/json' \
  -d '{
    "companies": [
      "Alphabet Inc.",
      "Microsoft Corporation"
    ],
    "output_folder": "reports"
  }'
```

---

# Output

Generated PDFs are saved to:

```text
./reports
```

---

# Development

## Local Python Setup

```bash
python3.12 -m venv .venv

source .venv/bin/activate

pip install -r requirements.txt
```

---

# License

MIT
