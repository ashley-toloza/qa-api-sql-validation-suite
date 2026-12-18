import pytest
import requests


def _create_customer(base_url: str, email: str) -> dict:
    response = requests.post(
        f"{base_url}/customers",
        json={"email": email, "name": "Usuario Prueba"},
        timeout=5,
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_get_nonexistent_order_returns_404(api_base_url: str):
    response = requests.get(f"{api_base_url}/orders/999999", timeout=5)
    assert response.status_code == 404


def test_create_order_for_missing_customer_returns_404(api_base_url: str):
    response = requests.post(
        f"{api_base_url}/orders",
        json={"customer_id": 888888, "amount": 5000.0},
        timeout=5,
    )
    assert response.status_code == 404


@pytest.mark.parametrize(
    "payload",
    [
        {"customer_id": 1, "amount": 0},
        {"customer_id": 1, "amount": -1500.0},
        {"customer_id": 0, "amount": 1000.0},
        {"customer_id": -5, "amount": 1000.0},
        {"customer_id": "abc", "amount": 1000.0},
        {"amount": 1000.0},
    ],
)
def test_create_order_invalid_payloads_return_422(api_base_url: str, payload: dict):
    customer = _create_customer(api_base_url, f"neg_{abs(hash(str(payload)))}@ejemplo.cl")
    body = dict(payload)
    if "customer_id" in body and isinstance(body["customer_id"], int) and body["customer_id"] == 1:
        body["customer_id"] = customer["id"]

    response = requests.post(f"{api_base_url}/orders", json=body, timeout=5)
    assert response.status_code == 422


def test_malformed_json_body_returns_422(api_base_url: str):
    response = requests.post(
        f"{api_base_url}/orders",
        data="{json-invalido",
        headers={"Content-Type": "application/json"},
        timeout=5,
    )
    assert response.status_code == 422
