import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SALES_CSV_PATH = PROJECT_ROOT / "data_pipeline" / "output" / "clean_sales.csv"
CORS_ORIGINS = ["http://localhost:3000"]

load_dotenv(PROJECT_ROOT / ".env")

REPOSITORY = os.getenv("REPOSITORY", "file").strip().lower()
DATABASE_URL = os.getenv("DATABASE_URL")
