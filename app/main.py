from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.models import DownloadRequest
from app.sec_client import SECClient

sec_client = SECClient()


@asynccontextmanager
async def lifespan(app: FastAPI):

    await sec_client.initialize()

    yield

    await sec_client.close()


app = FastAPI(
    title="SEC 10-K Downloader API",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/download-10ks")
async def download_10ks(
    request: DownloadRequest,
):

    results = await sec_client.download_multiple(
        companies=request.companies,
        output_folder=request.output_folder,
    )

    return {
        "total": len(results),
        "results": results,
    }