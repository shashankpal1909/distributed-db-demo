from pydantic import BaseModel
from datetime import datetime


class Order(BaseModel):
    id: int
    customer_id: int
    amount: float
    created_at: datetime


class CreateOrderRequest(BaseModel):
    customer_id: int
    amount: float


class CreateOrderResponse(BaseModel):
    id: int
    customer_id: int
    amount: float
    created_at: datetime


class ErrorResponse(BaseModel):
    detail: str
