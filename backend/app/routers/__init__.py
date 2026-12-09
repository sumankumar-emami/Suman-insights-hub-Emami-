from fastapi import APIRouter

from . import masters, sales

router = APIRouter()
router.include_router(sales.router)
router.include_router(masters.router)
