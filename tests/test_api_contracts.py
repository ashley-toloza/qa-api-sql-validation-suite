import json
from pathlib import Path

import jsonschema
import requests

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "schemas" / "order_schema.json"
ORDER_SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def _create_customer(base_url: str, email: str, name: str = "Cliente QA") -> dict:
    response = requests.post(
        f"{base_url}/customers",
        json={"email": email, "name": name},
        timeout=5,
    )
    assert response.status_code == 201, response.text
    return response.json()


def test_health_contract_and_sla(api_base_url: str):
    response = requests.get(f"{api_base_url}/health", timeout=5)
    assert response.status_code == 200
    assert response.elapsed.total_seconds() < 0.5
    assert response.json() == {"status": "ok"}


def test_create_customer_contract_and_duplicate_conflict(api_base_url: str):
    email = "ana.contrato@ejemplo.cl"
    first = requests.post(
        f"{api_base_url}/customers",
        json={"email": email, "name": "Ana Soto"},
        timeout=5,
    )
    assert first.status_code == 201
    assert first.elapsed.total_seconds() < 0.5
    body = first.json()
    assert isinstance(body["id"], int)
    assert body["email"] == email
    assert body["name"] == "Ana Soto"

    duplicate = requests.post(
        f"{api_base_url}/customers",
        json={"email": "ANA.CONTRATO@ejemplo.cl", "name": "Ana Duplicada"},
        timeout=5,
    )
    assert duplicate.status_code == 409
    assert duplicate.elapsed.total_seconds() < 0.5


def test_create_and_get_order_schema_and_sla(api_base_url: str):
    customer = _create_customer(api_base_url, "diego.orden@ejemplo.cl", "Diego Rojas")

    create_resp = requests.post(
        f"{api_base_url}/orders",
        json={"customer_id": customer["id"], "amount": 19990.5},
        timeout=5,
    )
    assert create_resp.status_code == 201
    assert create_resp.elapsed.total_seconds() < 0.5
    created_order = create_resp.json()
    jsonschema.validate(instance=created_order, schema=ORDER_SCHEMA)
    assert created_order["customer_id"] == customer["id"]
    assert created_order["amount"] == 19990.5
    assert created_order["status"] == "created"

    get_resp = requests.get(
        f"{api_base_url}/orders/{created_order['id']}",
        timeout=5,
    )
    assert get_resp.status_code == 200
    assert get_resp.elapsed.total_seconds() < 0.5
    fetched_order = get_resp.json()
    jsonschema.validate(instance=fetched_order, schema=ORDER_SCHEMA)
    assert fetched_order == created_order
