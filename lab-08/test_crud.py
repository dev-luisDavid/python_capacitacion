from decimal import Decimal

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from modelos import Base, Order, OrderItem, User


@pytest.fixture
def db_session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session


def test_ciclo_crud_ordenes(db_session: Session) -> None:
    usuario = User(nombre="Luis", email="luis@empresa.com")
    orden = Order(
        folio="ORD-2026-001",
        user=usuario,
        items=[
            OrderItem(
                producto="Switch 24 Puertos",
                cantidad=1,
                precio_unitario=Decimal("8500.00"),
            ),
            OrderItem(
                producto="Patch Cord Cat6",
                cantidad=10,
                precio_unitario=Decimal("120.00"),
            ),
        ],
    )
    db_session.add(orden)
    db_session.commit()

    orden_db = db_session.scalar(select(Order).where(Order.folio == "ORD-2026-001"))
    assert orden_db is not None
    assert orden_db.user.nombre == "Luis"
    assert orden_db.total == Decimal("9700.00")

    orden_db.estado = "completada"
    db_session.commit()
    assert db_session.get(Order, orden_db.id).estado == "completada"

    db_session.delete(orden_db)
    db_session.commit()
    assert db_session.scalars(select(Order)).all() == []
    assert db_session.scalars(select(OrderItem)).all() == []
