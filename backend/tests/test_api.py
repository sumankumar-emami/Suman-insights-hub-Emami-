import pytest
from app.main import app
from fastapi.testclient import TestClient


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as test_client:
        yield test_client


def assert_error_shape(response, status_code):
    assert response.status_code == status_code
    body = response.json()
    assert set(body) == {"error"}
    assert set(body["error"]) == {"code", "message"}
    assert isinstance(body["error"]["code"], str)
    assert isinstance(body["error"]["message"], str)


def test_health_returns_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_summary_without_filters(client):
    response = client.get("/sales/summary")
    assert response.status_code == 200
    body = response.json()
    assert body["row_count"] == 5418
    assert body["net_value"] == 60984552.24
    assert body["quantity"] == 568254
    assert body["groups"] is None


def test_summary_grouped_by_region(client):
    response = client.get("/sales/summary?group_by=region")
    assert response.status_code == 200
    groups = {group["name"]: group["net_value"] for group in response.json()["groups"]}
    assert groups == {
        "East": 11979450.64,
        "North": 14621494.11,
        "South": 15657120.63,
        "West": 18726486.86,
    }


def test_kpis_without_filters_match_clean_dataset(client):
    response = client.get("/kpis")
    assert response.status_code == 200
    assert response.json() == {
        "net_sales": 60984552.24,
        "quantity": 568254,
        "gross_sales": 61173055.1,
        "returns_value": 188502.86,
        "return_pct": 0.31,
        "active_distributors": 24,
        "active_skus": 23,
        "row_count": 5418,
    }


def test_kpis_region_filter_updates_every_metric(client):
    response = client.get("/kpis?region=South")
    assert response.status_code == 200
    assert response.json() == {
        "net_sales": 15657120.63,
        "quantity": 143860,
        "gross_sales": 15710450.67,
        "returns_value": 53330.04,
        "return_pct": 0.34,
        "active_distributors": 6,
        "active_skus": 23,
        "row_count": 1376,
    }


def test_kpis_combined_filters_and_inclusive_date_range(client):
    response = client.get(
        "/kpis",
        params={
            "region": "West",
            "channel": "Modern Trade",
            "date_from": "2026-07-01",
            "date_to": "2026-09-30",
        },
    )
    assert response.status_code == 200
    assert response.json() == {
        "net_sales": 315032.97,
        "quantity": 3421,
        "gross_sales": 315032.97,
        "returns_value": 0.0,
        "return_pct": 0.0,
        "active_distributors": 6,
        "active_skus": 15,
        "row_count": 24,
    }


def test_kpis_return_filter_keeps_return_value_positive(client):
    response = client.get("/kpis?is_return=true")
    assert response.status_code == 200
    body = response.json()
    assert body["net_sales"] == -188502.86
    assert body["gross_sales"] == 0.0
    assert body["returns_value"] == 188502.86
    assert body["return_pct"] == 0.0
    assert body["row_count"] == 78


def test_kpis_no_matching_rows_returns_zero_metrics(client):
    response = client.get(
        "/kpis?date_from=2030-01-01&date_to=2030-01-31",
    )
    assert response.status_code == 200
    assert response.json() == {
        "net_sales": 0.0,
        "quantity": 0,
        "gross_sales": 0.0,
        "returns_value": 0.0,
        "return_pct": 0.0,
        "active_distributors": 0,
        "active_skus": 0,
        "row_count": 0,
    }


def test_kpis_rejects_reversed_date_range(client):
    assert_error_shape(
        client.get("/kpis?date_from=2026-01-02&date_to=2026-01-01"),
        422,
    )


def test_summary_top_skus_orders_and_limits_groups(client):
    response = client.get(
        "/sales/summary?group_by=sku&order=desc&limit=10",
    )
    assert response.status_code == 200
    groups = response.json()["groups"]
    assert len(groups) == 10
    assert groups[0]["name"] == "EM-1007"
    assert groups[0]["label"] == "Kesh King Ayurvedic Oil 200 ml"
    assert groups[0]["net_value"] == 3956206.23
    assert set(groups[0]) == {"name", "label", "net_value", "quantity", "row_count"}
    assert all(
        groups[index]["net_value"] >= groups[index + 1]["net_value"]
        for index in range(len(groups) - 1)
    )


def test_summary_region_order_and_limit(client):
    response = client.get(
        "/sales/summary?group_by=region&order=desc&limit=2",
    )
    assert response.status_code == 200
    groups = response.json()["groups"]
    assert [(group["name"], group["net_value"]) for group in groups] == [
        ("West", 18726486.86),
        ("South", 15657120.63),
    ]


def test_summary_rejects_group_options_without_group_by(client):
    assert_error_shape(client.get("/sales/summary?limit=10"), 422)


def test_summary_rejects_limit_above_supported_range(client):
    assert_error_shape(client.get("/sales/summary?group_by=sku&limit=101"), 422)


def test_summary_brand_and_date_filters(client):
    response = client.get(
        "/sales/summary",
        params={
            "brand": "Navratna",
            "date_from": "2025-12-01",
            "date_to": "2025-12-31",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["net_value"] == 462440.22


def test_sales_filters_pagination_and_total(client):
    response = client.get(
        "/sales",
        params={
            "is_return": "false",
            "date_from": "2026-09-01",
            "date_to": "2026-09-30",
            "page_size": 1,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 298
    assert body["page"] == 1
    assert body["page_size"] == 1
    assert len(body["items"]) == 1


def test_sales_second_page(client):
    first = client.get("/sales?page=1&page_size=2")
    second = client.get("/sales?page=2&page_size=2")
    assert first.status_code == 200
    assert second.status_code == 200
    assert (
        first.json()["items"][0]["invoice_no"]
        != second.json()["items"][0]["invoice_no"]
    )
    assert first.json()["total"] == 5418


def test_page_size_above_maximum_returns_422(client):
    assert_error_shape(client.get("/sales?page_size=500"), 422)


def test_page_below_one_returns_422(client):
    assert_error_shape(client.get("/sales?page=0"), 422)


def test_invalid_date_returns_422(client):
    assert_error_shape(client.get("/sales?date_from=2025-13-01"), 422)


def test_invalid_region_returns_422(client):
    assert_error_shape(client.get("/sales?region=Mars"), 422)


def test_invalid_channel_returns_422(client):
    assert_error_shape(client.get("/sales?channel=Mars"), 422)


def test_unknown_sku_returns_404_error_shape(client):
    assert_error_shape(client.get("/sales?sku_code=NOT-REAL"), 404)


def test_reversed_date_range_returns_422_error_shape(client):
    assert_error_shape(
        client.get("/sales?date_from=2026-01-02&date_to=2026-01-01"),
        422,
    )


def test_master_lists_are_distinct_and_sorted(client):
    regions = client.get("/regions")
    brands = client.get("/brands")
    skus = client.get("/skus")
    distributors = client.get("/distributors")

    assert regions.status_code == 200
    assert regions.json() == sorted(set(regions.json()))
    assert brands.status_code == 200
    assert len(brands.json()) == len(set(brands.json()))
    assert skus.status_code == 200
    assert len(skus.json()) == len(set(skus.json()))
    assert distributors.status_code == 200
    assert len(distributors.json()) == len(set(distributors.json()))


def test_cors_allows_localhost_only(client):
    allowed = client.options(
        "/sales",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )
    denied = client.options(
        "/sales",
        headers={
            "Origin": "https://example.com",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert allowed.headers.get("access-control-allow-origin") == "http://localhost:3000"
    assert "access-control-allow-origin" not in denied.headers


def test_unknown_path_uses_common_error_shape(client):
    assert_error_shape(client.get("/not-an-endpoint"), 404)
