from fastapi import APIRouter, Depends, HTTPException

from ..schemas.models import (
    AggregatedSummary,
    KpiSummary,
    PaginatedSales,
    PaginationParams,
    SalesFilters,
    SummaryFilters,
)
from ..services.sales_service import InvalidDateRangeError
from .dependencies import get_sales_service

router = APIRouter(tags=["sales"])


@router.get(
    "/sales",
    response_model=PaginatedSales,
    summary="List sales",
    description="Filter and paginate the cleaned sales records.",
)
def list_sales(
    filters: SalesFilters = Depends(),
    pagination: PaginationParams = Depends(),
    service=Depends(get_sales_service),
):
    try:
        items, total = service.filter_sales(filters, pagination)
    except InvalidDateRangeError as error:
        raise HTTPException(
            status_code=422,
            detail={
                "code": "VALIDATION_ERROR",
                "message": str(error),
            },
        ) from error
    except LookupError as error:
        raise HTTPException(
            status_code=404,
            detail={"code": "SKU_NOT_FOUND", "message": f"Unknown sku_code: {error}"},
        ) from error
    return {
        "items": items,
        "page": pagination.page,
        "page_size": pagination.page_size,
        "total": total,
    }


@router.get(
    "/sales/summary",
    response_model=AggregatedSummary,
    summary="Summarize sales",
    description="Calculate net value, quantity, and row count, optionally by a group.",
)
def summarize_sales(
    filters: SummaryFilters = Depends(),
    service=Depends(get_sales_service),
):
    if filters.group_by is None and (
        filters.order is not None or filters.limit is not None
    ):
        raise HTTPException(
            status_code=422,
            detail={
                "code": "VALIDATION_ERROR",
                "message": "order and limit require group_by",
            },
        )
    try:
        return service.summarize(filters)
    except InvalidDateRangeError as error:
        raise HTTPException(
            status_code=422,
            detail={
                "code": "VALIDATION_ERROR",
                "message": str(error),
            },
        ) from error
    except LookupError as error:
        raise HTTPException(
            status_code=404,
            detail={"code": "SKU_NOT_FOUND", "message": f"Unknown sku_code: {error}"},
        ) from error


@router.get(
    "/kpis",
    response_model=KpiSummary,
    summary="Calculate sales KPIs",
    description="Calculate filtered sales, return, quantity, and active-item metrics.",
)
def sales_kpis(
    filters: SalesFilters = Depends(),
    service=Depends(get_sales_service),
):
    try:
        return service.kpis(filters)
    except InvalidDateRangeError as error:
        raise HTTPException(
            status_code=422,
            detail={
                "code": "VALIDATION_ERROR",
                "message": str(error),
            },
        ) from error
    except LookupError as error:
        raise HTTPException(
            status_code=404,
            detail={"code": "SKU_NOT_FOUND", "message": f"Unknown sku_code: {error}"},
        ) from error
