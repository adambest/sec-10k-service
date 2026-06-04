import asyncio
import json
from pathlib import Path
from typing import Dict, Optional

import aiofiles
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential
from weasyprint import HTML

from app.config import (
    DEFAULT_OUTPUT_DIR,
    SEC_HEADERS,
    SEC_RATE_LIMIT_SECONDS,
    SEC_TICKER_CACHE,
)
from app.models import CompanyDownloadResult
from app.utils import sanitize_filename


class SECClient:

    COMPANY_TICKERS_URL = (
        "https://www.sec.gov/files/company_tickers.json"
    )

    def __init__(self):
        self.client = httpx.AsyncClient(
            headers=SEC_HEADERS,
            timeout=60.0,
            follow_redirects=True,
        )

        self.company_lookup = {}

    async def initialize(self):
        self.company_lookup = await self._load_company_lookup()

    async def close(self):
        await self.client.aclose()

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=1, max=10),
    )
    async def _fetch_json(self, url: str):
        response = await self.client.get(url)

        print(f"STATUS: {response.status_code}")
        print(f"URL: {url}")

        response.raise_for_status()

        await asyncio.sleep(SEC_RATE_LIMIT_SECONDS)

        return response.json()

    @retry(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1, min=1, max=10),
    )
    async def _fetch_text(self, url: str):
        response = await self.client.get(url)

        response.raise_for_status()

        await asyncio.sleep(SEC_RATE_LIMIT_SECONDS)

        return response.text

    async def _load_company_lookup(self):

        if SEC_TICKER_CACHE.exists():
            async with aiofiles.open(
                SEC_TICKER_CACHE,
                "r",
            ) as f:
                cached = await f.read()

            raw = json.loads(cached)

        else:
            raw = await self._fetch_json(
                self.COMPANY_TICKERS_URL
            )

            async with aiofiles.open(
                SEC_TICKER_CACHE,
                "w",
            ) as f:
                await f.write(json.dumps(raw))

        lookup = {}

        for _, company in raw.items():
            lookup[company["title"].upper()] = {
                "cik": str(company["cik_str"]).zfill(10),
                "ticker": company["ticker"],
            }

        return lookup

    def _find_company(self, company_name: str):

        normalized = company_name.upper()

        if normalized in self.company_lookup:
            return self.company_lookup[normalized]

        for name, value in self.company_lookup.items():
            if normalized in name:
                return value

        raise ValueError(
            f"Company not found: {company_name}"
        )

    async def _get_latest_10k(self, cik: str):

        url = (
            f"https://data.sec.gov/submissions/"
            f"CIK{cik}.json"
        )

        data = await self._fetch_json(url)

        recent = data["filings"]["recent"]

        for (
            form,
            accession,
            primary_doc,
            filing_date,
        ) in zip(
            recent["form"],
            recent["accessionNumber"],
            recent["primaryDocument"],
            recent["filingDate"],
        ):

            if form in ("10-K", "10-K/A"):

                return {
                    "form": form,
                    "accession": accession,
                    "primary_document": primary_doc,
                    "filing_date": filing_date,
                }

        return None

    def _build_filing_url(
        self,
        cik: str,
        accession: str,
        primary_document: str,
    ):

        accession_no_dash = accession.replace("-", "")
        cik_no_zero = str(int(cik))

        return (
            "https://www.sec.gov/Archives/edgar/data/"
            f"{cik_no_zero}/"
            f"{accession_no_dash}/"
            f"{primary_document}"
        )

    async def _save_pdf(
        self,
        html_content: str,
        output_path: Path,
    ):

        HTML(string=html_content).write_pdf(
            str(output_path)
        )

    async def download_company_10k(
        self,
        company_name: str,
        output_folder: Optional[str] = None,
    ) -> CompanyDownloadResult:

        try:

            folder = (
                Path(output_folder)
                if output_folder
                else DEFAULT_OUTPUT_DIR
            )

            folder.mkdir(
                parents=True,
                exist_ok=True,
            )

            company = self._find_company(company_name)

            filing = await self._get_latest_10k(
                company["cik"]
            )

            if not filing:
                return CompanyDownloadResult(
                    company=company_name,
                    success=False,
                    error="No 10-K found",
                )

            filing_url = self._build_filing_url(
                company["cik"],
                filing["accession"],
                filing["primary_document"],
            )

            html = await self._fetch_text(
                filing_url
            )

            filename = (
                f"{sanitize_filename(company_name)}_"
                f"{filing['filing_date']}_"
                f"{filing['form']}.pdf"
            )

            output_path = folder / filename

            await self._save_pdf(
                html,
                output_path,
            )

            return CompanyDownloadResult(
                company=company_name,
                success=True,
                pdf_path=str(output_path),
                filing_url=filing_url,
                filing_date=filing["filing_date"],
            )

        except Exception as e:
            import traceback
            traceback.print_exc()

            return CompanyDownloadResult(
                company=company_name,
                success=False,
                error=f"{type(e).__name__}: {str(e)}",
            )

    async def download_multiple(
        self,
        companies,
        output_folder=None,
    ):

        tasks = [
            self.download_company_10k(
                company,
                output_folder,
            )
            for company in companies
        ]

        return await asyncio.gather(*tasks)