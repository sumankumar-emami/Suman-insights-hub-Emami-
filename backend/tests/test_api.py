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
