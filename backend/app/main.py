from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from .config import CORS_ORIGINS, DATABASE_URL, REPOSITORY, SALES_CSV_PATH
from .database import create_database_engine
from .repositories.postgres_sales_repository import PostgresSalesRepository
from .repositories.sales_repository import SalesRepository
from .routers import router
from .schemas.models import HealthResponse
from .services.sales_service import SalesService


@asynccontextmanager
async def lifespan(application: FastAPI):
    if REPOSITORY == "file":
        repository = SalesRepository(SALES_CSV_PATH)
        engine = None
    elif REPOSITORY == "postgres":
        if not DATABASE_URL:
            raise RuntimeError("DATABASE_URL must be set when REPOSITORY=postgres")
        engine = create_database_engine(DATABASE_URL)
        repository = PostgresSalesRepository(engine)
    else:
        raise RuntimeError(
            "REPOSITORY must be either 'file' or 'postgres', got {!r}".format(
                REPOSITORY
            )
        )

    application.state.sales_service = SalesService(repository)
    try:
        yield
    finally:
        if engine is not None:
            engine.dispose()


app = FastAPI(
    title="Emami Insights Hub API",
    description="API for filtering, summarizing, and listing cleaned sales data.",
    version="1.0.0",
    lifespan=lifespan,
)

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


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exception: StarletteHTTPException):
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
    description="Return a simple status indicating that the API is responding.",
)
def health():
    return {"status": "ok"}


app.include_router(router)
