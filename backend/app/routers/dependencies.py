from fastapi import Request

from ..services.sales_service import SalesService


def get_sales_service(request: Request) -> SalesService:
    return request.app.state.sales_service
