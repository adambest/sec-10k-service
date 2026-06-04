from pydantic import BaseModel
from typing import List, Optional


class DownloadRequest(BaseModel):
    companies: List[str]
    output_folder: Optional[str] = None


class CompanyDownloadResult(BaseModel):
    company: str
    success: bool
    pdf_path: Optional[str] = None
    filing_url: Optional[str] = None
    filing_date: Optional[str] = None
    error: Optional[str] = None