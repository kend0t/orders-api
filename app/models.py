"""Pydantic models for the orders service."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, EmailStr, Field, computed_field, field_validator

from app.pricing import order_total


class OrderStatus(str, Enum):
    PENDING = "pending"
    PAID = "paid"
    SHIPPED = "shipped"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class OrderItem(BaseModel):
    product_id: str = Field(min_length=1)
    quantity: int = Field(default=1, gt=0)
    unit_price: float = Field(gt=0)


class OrderBase(BaseModel):
    customer_email: EmailStr
    items: list[OrderItem] = Field(min_length=1)


class OrderCreate(OrderBase):
    discount_code: str | None = Field(
        default=None,
        description="Optional discount code (e.g. SAVE10, WELCOME20, HALFOFF).",
    )

    @field_validator("discount_code", mode="before")
    @classmethod
    def _normalise_code(cls, v: str | None) -> str | None:
        return v.upper().strip() if isinstance(v, str) else v


class OrderUpdate(BaseModel):
    status: OrderStatus


class OrderRead(OrderBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: OrderStatus
    created_at: datetime
    discount_code: str | None = None

    @computed_field
    @property
    def total(self) -> float:
        return order_total(self.items, discount_code=self.discount_code)
