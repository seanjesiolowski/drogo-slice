import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy import select

from app.models.inventory_event import InventoryEvent
from tests.conftest import async_session_test


async def _events() -> list[InventoryEvent]:
    async with async_session_test() as session:
        result = await session.execute(select(InventoryEvent).order_by(InventoryEvent.id))
        return list(result.scalars().all())


@pytest_asyncio.fixture
async def category_id(client: AsyncClient) -> int:
    response = await client.post("/api/categories/", json={"name": "Milk"})
    return response.json()["id"]


async def _create_item(client: AsyncClient, category_id: int, **overrides) -> dict:
    body = {
        "name": "Oat Milk",
        "unit": "cartons",
        "current_quantity": 5.0,
        "par_level": 10.0,
        "category_id": category_id,
        **overrides,
    }
    response = await client.post("/api/items/", json=body)
    assert response.status_code == 201
    return response.json()


@pytest.mark.asyncio
async def test_create_records_event(client: AsyncClient, category_id: int):
    item = await _create_item(client, category_id)

    [event] = await _events()
    assert event.kind == "create"
    assert event.item_id == item["id"]
    assert event.item_name == "Oat Milk"
    assert event.category_id == category_id
    assert event.quantity_before is None
    assert event.quantity_after == 5.0
    assert event.delta == 5.0
    assert event.par_level == 10.0
    assert event.occurred_at is not None


@pytest.mark.asyncio
async def test_create_with_defaults_records_zero_quantity(client: AsyncClient, category_id: int):
    response = await client.post(
        "/api/items/", json={"name": "Cups", "unit": "sleeves", "category_id": category_id}
    )
    assert response.status_code == 201

    [event] = await _events()
    assert event.quantity_after == 0.0
    assert event.delta == 0.0


@pytest.mark.asyncio
async def test_failed_create_records_no_event(client: AsyncClient, category_id: int):
    await _create_item(client, category_id)
    duplicate = await client.post(
        "/api/items/",
        json={"name": "Oat Milk", "unit": "cartons", "category_id": category_id},
    )
    assert duplicate.status_code == 409

    assert [e.kind for e in await _events()] == ["create"]


@pytest.mark.asyncio
async def test_quantity_change_records_adjust(client: AsyncClient, category_id: int):
    item = await _create_item(client, category_id)

    await client.patch(f"/api/items/{item['id']}", json={"current_quantity": 3.0})
    await client.patch(f"/api/items/{item['id']}", json={"current_quantity": 8.0})

    events = await _events()
    assert [e.kind for e in events] == ["create", "adjust", "adjust"]
    assert (events[1].quantity_before, events[1].quantity_after, events[1].delta) == (5.0, 3.0, -2.0)
    assert (events[2].quantity_before, events[2].quantity_after, events[2].delta) == (3.0, 8.0, 5.0)


@pytest.mark.asyncio
async def test_par_level_change_records_adjust(client: AsyncClient, category_id: int):
    item = await _create_item(client, category_id)

    await client.patch(f"/api/items/{item['id']}", json={"par_level": 12.0})

    event = (await _events())[-1]
    assert event.kind == "adjust"
    assert event.par_level == 12.0
    assert event.delta == 0.0


@pytest.mark.asyncio
async def test_rename_only_records_no_event(client: AsyncClient, category_id: int):
    item = await _create_item(client, category_id)

    await client.patch(f"/api/items/{item['id']}", json={"name": "Oatly", "unit": "boxes"})
    await client.patch(f"/api/items/{item['id']}", json={"current_quantity": 5.0})

    assert [e.kind for e in await _events()] == ["create"]


@pytest.mark.asyncio
async def test_failed_update_records_no_event(client: AsyncClient, category_id: int):
    item = await _create_item(client, category_id)

    response = await client.patch(
        f"/api/items/{item['id']}", json={"current_quantity": 1.0, "category_id": 9999}
    )
    assert response.status_code == 400

    assert [e.kind for e in await _events()] == ["create"]


@pytest.mark.asyncio
async def test_reassign_moves_history_to_new_id(client: AsyncClient, category_id: int):
    item = await _create_item(client, category_id, id=7)
    await client.patch("/api/items/7", json={"current_quantity": 2.0})

    response = await client.post("/api/items/7/reassign?new_id=42")
    assert response.status_code == 200

    events = await _events()
    assert [e.kind for e in events] == ["create", "adjust", "reassign"]
    assert all(e.item_id == 42 for e in events)
    reassign = events[-1]
    assert reassign.previous_item_id == item["id"] == 7
    assert reassign.quantity_after == 2.0
    assert reassign.delta is None


@pytest.mark.asyncio
async def test_reused_label_does_not_inherit_history(client: AsyncClient, category_id: int):
    await _create_item(client, category_id, id=7)
    await client.post("/api/items/7/reassign?new_id=42")
    await _create_item(client, category_id, id=7, name="Whole Milk")

    seven = [e for e in await _events() if e.item_id == 7]
    assert [(e.kind, e.item_name) for e in seven] == [("create", "Whole Milk")]


@pytest.mark.asyncio
async def test_delete_records_event_and_history_survives(client: AsyncClient, category_id: int):
    item = await _create_item(client, category_id)

    response = await client.delete(f"/api/items/{item['id']}")
    assert response.status_code == 204

    events = await _events()
    assert [e.kind for e in events] == ["create", "delete"]
    delete = events[-1]
    assert delete.quantity_before == 5.0
    assert delete.quantity_after is None
    assert delete.delta is None


@pytest.mark.asyncio
async def test_reset_clears_events(client: AsyncClient, category_id: int):
    await _create_item(client, category_id)

    response = await client.post("/api/reset?confirm=RESET")
    assert response.status_code == 200

    assert await _events() == []


@pytest.mark.asyncio
async def test_backup_includes_events(client: AsyncClient, category_id: int):
    item = await _create_item(client, category_id)
    await client.patch(f"/api/items/{item['id']}", json={"current_quantity": 4.0})

    data = (await client.get("/api/backup")).json()

    events = data["inventory_events"]
    assert [e["kind"] for e in events] == ["create", "adjust"]
    assert events[1]["item_id"] == item["id"]
    assert events[1]["delta"] == -1.0
    assert "occurred_at" in events[1]
