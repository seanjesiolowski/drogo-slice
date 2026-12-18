"""Write inventory_events rows alongside item changes.

Callers add the event to the same session as the item change, before commit,
so the event and the change land in one transaction or not at all.
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.inventory_event import ADJUST, CREATE, InventoryEvent
from app.models.item import Item


def record_event(
    db: AsyncSession,
    kind: str,
    item: Item,
    *,
    quantity_before: float | None,
    quantity_after: float | None,
    item_id: int | None = None,
    previous_item_id: int | None = None,
) -> None:
    """Stage one event for item. item_id overrides item.id (needed for a reassign)."""
    delta = None
    if kind in (CREATE, ADJUST) and quantity_after is not None:
        delta = quantity_after - (quantity_before or 0.0)
    db.add(
        InventoryEvent(
            kind=kind,
            item_id=item.id if item_id is None else item_id,
            previous_item_id=previous_item_id,
            item_name=item.name,
            category_id=item.category_id,
            quantity_before=quantity_before,
            quantity_after=quantity_after,
            delta=delta,
            par_level=item.par_level,
        )
    )
