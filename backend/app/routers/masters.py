from fastapi import APIRouter, Depends

from .dependencies import get_sales_service

router = APIRouter(tags=["masters"])


@router.get(
    "/regions",
    response_model=list[str],
    summary="List regions",
    description="Return the distinct region names found in the sales data.",
)
def get_regions(service=Depends(get_sales_service)):
    return service.regions()


@router.get(
    "/brands",
    response_model=list[str],
    summary="List brands",
    description="Return the distinct brand names found in the sales data.",
)
def get_brands(service=Depends(get_sales_service)):
    return service.brands()


@router.get(
    "/skus",
    response_model=list[str],
    summary="List SKU codes",
    description="Return the distinct SKU codes found in the sales data.",
)
def get_skus(service=Depends(get_sales_service)):
    return service.skus()


@router.get(
    "/distributors",
    response_model=list[str],
    summary="List distributors",
    description="Return the distinct distributor names found in the sales data.",
)
def get_distributors(service=Depends(get_sales_service)):
    return service.distributors()
