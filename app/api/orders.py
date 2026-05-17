from fastapi import APIRouter, HTTPException
from datetime import datetime
from app.db.router import routed_db
from app.dto.orders import (
    CreateOrderRequest,
    CreateOrderResponse,
    ErrorResponse,
    Order,
)

router = APIRouter(prefix="/orders", tags=["orders"])


@router.get(
    "/{order_id}",
    response_model=Order,
    responses={404: {"model": ErrorResponse}},
)
async def get_order(order_id: int):
    with routed_db("SELECT * FROM orders WHERE id = %s") as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM orders WHERE id = %s", (order_id,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Order not found")
        return Order(
            id=row[0],
            customer_id=row[1],
            amount=row[2],
            created_at=row[3],
        )


@router.post(
    "/",
    response_model=CreateOrderResponse,
    responses={400: {"model": ErrorResponse}},
)
async def create_order(request: CreateOrderRequest):
    with routed_db(
        "INSERT INTO orders (customer_id, amount, created_at) VALUES (%s, %s, %s) RETURNING *"
    ) as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO orders (customer_id, amount, created_at) VALUES (%s, %s, %s) RETURNING *",
            (request.customer_id, request.amount, datetime.now()),
        )
        row = cursor.fetchone()
        conn.commit()

        if not row:
            raise HTTPException(status_code=400, detail="Failed to create order")

        return CreateOrderResponse(
            id=row[0], customer_id=row[1], amount=row[2], created_at=row[3]
        )
