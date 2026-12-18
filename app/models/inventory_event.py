from __future__ import annotations

from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Float, Index, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base

# Event kinds. Kept as plain strings (not a DB enum) so adding a kind later
# needs no migration.
CREATE = "create"
ADJUST = "adjust"
REASSIGN = "reassign"
DELETE = "delete"


class InventoryEvent(Base):
    """One append-only row per change to an item's stock state.

    There is deliberately no foreign key to items or categories: history must
    outlive the item it describes (deletes) and survive label renumbering
    (reassigns). item_name and category_id are copied at write time for the
    same reason.
    """

    __tablename__ = "inventory_events"
    __table_args__ = (
        Index("ix_inventory_events_item_id_occurred_at", "item_id", "occurred_at"),
        Index("ix_inventory_events_occurred_at", "occurred_at"),
    )

    # Variant: SQLite only autoincrements a plain INTEGER primary key.
    id: Mapped[int] = mapped_column(
        BigInteger().with_variant(Integer, "sqlite"), primary_key=True
    )
    kind: Mapped[str] = mapped_column(String(20), nullable=False)
    item_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    # For a reassign: the label number the item had before.
    previous_item_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    item_name: Mapped[str] = mapped_column(String(200), nullable=False)
    category_id: Mapped[int] = mapped_column(Integer, nullable=False)
    # Null before a create; null after a delete.
    quantity_before: Mapped[float | None] = mapped_column(Float, nullable=True)
    quantity_after: Mapped[float | None] = mapped_column(Float, nullable=True)
    # quantity_after - quantity_before for create and adjust; null otherwise,
    # so summing delta never counts a delete as consumption.
    delta: Mapped[float | None] = mapped_column(Float, nullable=True)
    par_level: Mapped[float] = mapped_column(Float, nullable=False)
    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
