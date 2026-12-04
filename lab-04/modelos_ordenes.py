from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, ValidationError


@dataclass(order=True)
class Order:
    total: Decimal = field(init=False)
    order_id: UUID = field(compare=False)
    customer_email: str = field(compare=False)
    unit_price: Decimal = field(compare=False)
    quantity: int = field(compare=False)
    tax_rate: Decimal = field(default=Decimal("0.16"), compare=False)
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc), compare=False
    )

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError("La cantidad debe ser mayor a cero.")
        if self.unit_price < 0:
            raise ValueError("El precio unitario no puede ser negativo.")
        self.total = self.subtotal + self.tax_amount

    @property
    def subtotal(self) -> Decimal:
        return (self.unit_price * self.quantity).quantize(Decimal("0.01"))

    @property
    def tax_amount(self) -> Decimal:
        return (self.subtotal * self.tax_rate).quantize(Decimal("0.01"))


class OrderIn(BaseModel):
    customer_email: str = Field(min_length=5, pattern=r"^[^@]+@[^@]+\.[^@]+$")
    unit_price: Decimal = Field(gt=0)
    quantity: int = Field(gt=0, le=1000)

    def to_entity(self) -> Order:
        return Order(
            order_id=uuid4(),
            customer_email=self.customer_email,
            unit_price=self.unit_price,
            quantity=self.quantity,
        )


class OrderOut(BaseModel):
    order_id: UUID
    customer_email: str
    subtotal: Decimal
    tax_amount: Decimal
    total: Decimal
    created_at: datetime

    @classmethod
    def from_entity(cls, order: Order) -> "OrderOut":
        return cls(
            order_id=order.order_id,
            customer_email=order.customer_email,
            subtotal=order.subtotal,
            tax_amount=order.tax_amount,
            total=order.total,
            created_at=order.created_at,
        )


if __name__ == "__main__":
    payload_1 = {
        "customer_email": "ana@empresa.com",
        "unit_price": "1250.50",
        "quantity": 2,
    }
    payload_2 = {
        "customer_email": "carlos@empresa.com",
        "unit_price": "499.00",
        "quantity": 1,
    }

    orden_1 = OrderIn(**payload_1).to_entity()
    orden_2 = OrderIn(**payload_2).to_entity()

    print("¿Orden 1 es mayor que Orden 2?:", orden_1 > orden_2)
    print("Salida JSON orden 1:", OrderOut.from_entity(orden_1).model_dump_json())

    try:
        OrderIn(customer_email="correo-invalido", unit_price=-10, quantity=0)
    except ValidationError as err:
        print("Validación Pydantic detectó errores:", len(err.errors()))
