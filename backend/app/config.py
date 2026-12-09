from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
SALES_CSV_PATH = PROJECT_ROOT / "data_pipeline" / "output" / "clean_sales.csv"
CORS_ORIGINS = ["http://localhost:3000"]
