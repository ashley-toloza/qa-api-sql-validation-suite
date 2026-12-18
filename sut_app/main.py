import os
import sqlite3
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

from sut_app.database import get_connection, init_db


def _db_path() -> str:
    return os.getenv("SUT_DB_PATH", "sut_orders.sqlite3")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db(_db_path())
    yield


app = FastAPI(title="Orders & Customers SUT API", lifespan=lifespan)


class CustomerCreate(BaseModel):
    email: str = Field(min_length=3)
    name: str = Field(min_length=1)


class OrderCreate(BaseModel):
    customer_id: int = Field(gt=0)
    amount: float = Field(gt=0)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/customers", status_code=status.HTTP_201_CREATED)
def create_customer(payload: CustomerCreate):
    conn = get_connection(_db_path())
    try:
        cur = conn.execute(
            "INSERT INTO customers (email, name) VALUES (?, ?)",
            (payload.email.strip().lower(), payload.name.strip()),
        )
        conn.commit()
        row = conn.execute(
            "SELECT id, email, name FROM customers WHERE id = ?",
            (cur.lastrowid,),
        ).fetchone()
        return dict(row)
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Customer email already exists",
        )
    finally:
        conn.close()


@app.post("/orders", status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreate):
    conn = get_connection(_db_path())
    try:
        customer = conn.execute(
            "SELECT id FROM customers WHERE id = ?",
            (payload.customer_id,),
        ).fetchone()
        if not customer:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Customer not found",
            )

        cur = conn.execute(
            "INSERT INTO orders (customer_id, amount, status) VALUES (?, ?, ?)",
            (payload.customer_id, payload.amount, "created"),
        )
        conn.commit()
        row = conn.execute(
            "SELECT id, customer_id, amount, status FROM orders WHERE id = ?",
            (cur.lastrowid,),
        ).fetchone()
        return dict(row)
    finally:
        conn.close()


@app.get("/orders/{order_id}")
def get_order(order_id: int):
    conn = get_connection(_db_path())
    try:
        row = conn.execute(
            "SELECT id, customer_id, amount, status FROM orders WHERE id = ?",
            (order_id,),
        ).fetchone()
        if not row:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Order not found",
            )
        return dict(row)
    finally:
        conn.close()
