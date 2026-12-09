from fastapi import APIRouter, Depends

from .dependencies import get_sales_service

router = APIRouter(tags=["masters"])


@router.get("/regions", summary="List regions")
def get_regions(service=Depends(get_sales_service)):
    return service.regions()


@router.get("/brands", summary="List brands")
def get_brands(service=Depends(get_sales_service)):
    return service.brands()


@router.get("/skus", summary="List SKU codes")
def get_skus(service=Depends(get_sales_service)):
    return service.skus()


@router.get("/distributors", summary="List distributors")
def get_distributors(service=Depends(get_sales_service)):
    return service.distributors()
