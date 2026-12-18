import sqlite3
import requests

from sut_app.database import fetch_order_by_id, get_connection


def test_order_persists_in_sqlite_with_exact_foreign_key_and_amount(
    api_base_url: str,
    db_path: str,
):
    customer_resp = requests.post(
        f"{api_base_url}/customers",
        json={"email": "sql.integridad@ejemplo.cl", "name": "Camila Morales"},
        timeout=5,
    )
    assert customer_resp.status_code == 201
    customer_id = customer_resp.json()["id"]

    order_resp = requests.post(
        f"{api_base_url}/orders",
        json={"customer_id": customer_id, "amount": 45990.0},
        timeout=5,
    )
    assert order_resp.status_code == 201
    order_id = order_resp.json()["id"]

    row = fetch_order_by_id(db_path, order_id)
    assert row is not None
    assert row["id"] == order_id
    assert row["customer_id"] == customer_id
    assert row["amount"] == 45990.0
    assert row["status"] == "created"


def test_no_orphan_orders_after_failed_create(api_base_url: str, db_path: str):
    conn = get_connection(db_path)
    try:
        before_count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    finally:
        conn.close()

    failed_resp = requests.post(
        f"{api_base_url}/orders",
        json={"customer_id": 99999, "amount": 12000.0},
        timeout=5,
    )
    assert failed_resp.status_code == 404

    conn = get_connection(db_path)
    try:
        after_count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    finally:
        conn.close()

    assert after_count == before_count


def test_sqlite_rejects_duplicate_customer_email_at_db_layer(db_path: str):
    conn = get_connection(db_path)
    try:
        conn.execute(
            "INSERT INTO customers (email, name) VALUES (?, ?)",
            ("db.unico@ejemplo.cl", "Usuario Uno"),
        )
        conn.commit()

        try:
            conn.execute(
                "INSERT INTO customers (email, name) VALUES (?, ?)",
                ("db.unico@ejemplo.cl", "Usuario Dos"),
            )
            conn.commit()
            assert False, "SQLite debió bloquear el correo duplicado con IntegrityError"
        except sqlite3.IntegrityError:
            pass
    finally:
        conn.close()
