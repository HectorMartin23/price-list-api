"""API tests using FastAPI TestClient with fictional data."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health() -> None:
    """Health."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_validate_reports_row_errors() -> None:
    """Validate reports row errors."""
    response = client.post(
        "/price-lists/validate",
        json={
            "rows": [
                {"sku": "A-1", "price": 10.0, "currency": "EUR"},
                {"sku": "", "price": 5.0},
                {"sku": "B-2", "price": 0},
                {"sku": "A-1", "price": 11.0},
                {"sku": "C-3", "price": 7.5, "currency": "JPY"},
            ]
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["total_rows"] == 5
    assert body["valid_rows"] == 1
    assert len(body["errors"]) == 4


def test_compare_flags_increase_new_and_discontinued() -> None:
    """Compare flags increase new and discontinued."""
    response = client.post(
        "/price-lists/compare",
        json={
            "threshold_percent": 5,
            "previous": [
                {"sku": "A-1", "price": 100.0},
                {"sku": "B-2", "price": 50.0},
                {"sku": "OLD-9", "price": 20.0},
            ],
            "current": [
                {"sku": "A-1", "price": 108.0},
                {"sku": "B-2", "price": 51.0},
                {"sku": "NEW-1", "price": 30.0},
            ],
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert [item["sku"] for item in body["flagged_increases"]] == ["A-1"]
    assert body["flagged_increases"][0]["change_percent"] == 8.0
    assert body["new_skus"] == ["NEW-1"]
    assert body["discontinued_skus"] == ["OLD-9"]


def test_compare_price_drop_is_not_flagged() -> None:
    """Compare price drop is not flagged."""
    response = client.post(
        "/price-lists/compare",
        json={
            "previous": [{"sku": "A-1", "price": 100.0}],
            "current": [{"sku": "A-1", "price": 90.0}],
        },
    )
    body = response.json()
    assert body["changes"][0]["change_percent"] == -10.0
    assert body["flagged_increases"] == []
