from ..repositories.sales_repository import SalesRepository, UnknownSkuCodeError


class InvalidDateRangeError(ValueError):
    pass


class SalesService:
    def __init__(self, repository: SalesRepository):
        self.repository = repository

    @staticmethod
    def _validate_date_range(filters):
        if (
            filters.date_from
            and filters.date_to
            and filters.date_from > filters.date_to
        ):
            raise InvalidDateRangeError("date_from must be on or before date_to")

    def filter_sales(self, filters, pagination):
        self._validate_date_range(filters)
        try:
            items, total = self.repository.filter(
                region=filters.region,
                state=filters.state,
                brand=filters.brand,
                sku_code=filters.sku_code,
                channel=filters.channel,
                date_from=filters.date_from,
                date_to=filters.date_to,
                is_return=filters.is_return,
                page=pagination.page,
                page_size=pagination.page_size,
            )
        except UnknownSkuCodeError as error:
            raise LookupError(str(error)) from error
        return items, total

    def summarize(self, filters):
        self._validate_date_range(filters)
        try:
            return self.repository.aggregate(
                region=filters.region,
                state=filters.state,
                brand=filters.brand,
                sku_code=filters.sku_code,
                channel=filters.channel,
                date_from=filters.date_from,
                date_to=filters.date_to,
                is_return=filters.is_return,
                group_by=filters.group_by,
                order=filters.order,
                limit=filters.limit,
            )
        except UnknownSkuCodeError as error:
            raise LookupError(str(error)) from error

    def kpis(self, filters):
        self._validate_date_range(filters)
        try:
            return self.repository.kpis(
                region=filters.region,
                state=filters.state,
                brand=filters.brand,
                sku_code=filters.sku_code,
                channel=filters.channel,
                date_from=filters.date_from,
                date_to=filters.date_to,
                is_return=filters.is_return,
            )
        except UnknownSkuCodeError as error:
            raise LookupError(str(error)) from error

    def regions(self):
        return self.repository.distinct_regions()

    def brands(self):
        return self.repository.distinct_brands()

    def skus(self):
        return self.repository.distinct_skus()

    def distributors(self):
        return self.repository.distinct_distributors()
