from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import CORS_ORIGINS, SALES_CSV_PATH
from .repositories.sales_repository import SalesRepository
from .routers import router
from .schemas.models import HealthResponse
from .services.sales_service import SalesService


@asynccontextmanager
async def lifespan(application: FastAPI):
    if not hasattr(application.state, "sales_service"):
        repository = SalesRepository(SALES_CSV_PATH)
        application.state.sales_service = SalesService(repository)
    yield


app = FastAPI(
    title="Emami Insights Hub API",
    description="API for filtering, summarizing, and listing cleaned sales data.",
    version="1.0.0",
    lifespan=lifespan,
)

startup_repository = SalesRepository(SALES_CSV_PATH)
app.state.sales_service = SalesService(startup_repository)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exception: RequestValidationError
):
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Invalid input.",
            }
        },
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exception: HTTPException):
    detail = exception.detail
    if isinstance(detail, dict) and "code" in detail and "message" in detail:
        content = {"error": detail}
    else:
        content = {
            "error": {
                "code": "HTTP_ERROR",
                "message": str(detail),
            }
        }
    return JSONResponse(status_code=exception.status_code, content=content)


@app.get(
    "/health",
    response_model=HealthResponse,
    summary="Check API health",
)
def health():
    return {"status": "ok"}


app.include_router(router)
