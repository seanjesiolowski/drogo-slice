import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_root_serves_index(client: AsyncClient):
    """Happy path: root (/) serves scanner interface."""
    resp = await client.get("/")
    assert resp.status_code == 200
    text = resp.text
    assert "Drogo Slice" in text
    assert "<html" in text
    # Verify it's the scanner page with QR reader
    assert "QR Item Lookup" in text or "qr-reader" in text


@pytest.mark.asyncio
async def test_root_returns_html(client: AsyncClient):
    """Happy path: root returns HTML content type."""
    resp = await client.get("/")
    assert resp.status_code == 200
    assert "text/html" in resp.headers["content-type"]


@pytest.mark.asyncio
async def test_root_has_scanner_elements(client: AsyncClient):
    """Happy path: root has scanner UI elements."""
    resp = await client.get("/")
    assert resp.status_code == 200
    text = resp.text
    assert "startScanner" in text
    assert "stopScanner" in text


@pytest.mark.asyncio
async def test_manage_page_serves(client: AsyncClient):
    """Happy path: /manage serves management interface."""
    resp = await client.get("/manage")
    assert resp.status_code == 200
    text = resp.text
    assert "Drogo Slice" in text


@pytest.mark.asyncio
async def test_manage_returns_html(client: AsyncClient):
    """Happy path: /manage returns HTML content type."""
    resp = await client.get("/manage")
    assert resp.status_code == 200
    assert "text/html" in resp.headers["content-type"]


@pytest.mark.asyncio
async def test_manage_has_category_form(client: AsyncClient):
    """Happy path: /manage has category creation form."""
    resp = await client.get("/manage")
    assert resp.status_code == 200
    text = resp.text
    assert "Add Category" in text
    assert "createCategory" in text


@pytest.mark.asyncio
async def test_manage_has_item_form(client: AsyncClient):
    """Happy path: /manage has item creation form."""
    resp = await client.get("/manage")
    assert resp.status_code == 200
    text = resp.text
    assert "Add Item" in text
    assert "createItem" in text


@pytest.mark.asyncio
async def test_root_has_manage_link(client: AsyncClient):
    """Happy path: root page has link to /manage."""
    resp = await client.get("/")
    assert resp.status_code == 200
    text = resp.text
    assert "/manage" in text


@pytest.mark.asyncio
async def test_manage_has_scan_link(client: AsyncClient):
    """Happy path: /manage page has link to scanner (/)."""
    resp = await client.get("/manage")
    assert resp.status_code == 200
    text = resp.text
    # Should have nav link back to scanner
    assert "href=\"/\"" in text or "/</a>" in text


@pytest.mark.asyncio
@pytest.mark.parametrize("path", ["/", "/manage"])
async def test_item_list_has_search(client: AsyncClient, path: str):
    """Happy path: both item lists have a search box wired to the filter."""
    resp = await client.get(path)
    assert resp.status_code == 200
    text = resp.text
    assert 'id="itemSearch"' in text
    assert "matchesSearch" in text


@pytest.mark.asyncio
async def test_root_has_stock_summary(client: AsyncClient):
    """Happy path: home shows a stock summary and the list starts expanded."""
    resp = await client.get("/")
    assert resp.status_code == 200
    text = resp.text
    assert 'id="stockSummary"' in text
    assert "renderSummary" in text
    assert 'class="inv-collapsible open" id="invCollapsible"' in text


@pytest.mark.asyncio
async def test_root_summary_counts_filter_list(client: AsyncClient):
    """Happy path: summary counts are buttons that filter the list by status."""
    resp = await client.get("/")
    assert resp.status_code == 200
    text = resp.text
    assert "function filterByStatus" in text
    assert 'class="summary-link"' in text


@pytest.mark.asyncio
async def test_root_item_rows_have_stepper(client: AsyncClient):
    """Happy path: item rows have an accessible -/+ quantity stepper."""
    resp = await client.get("/")
    assert resp.status_code == 200
    text = resp.text
    assert 'class="inv-stepper"' in text
    assert 'aria-label="Decrease ${name}"' in text
    assert 'aria-label="Increase ${name}"' in text


@pytest.mark.asyncio
async def test_root_formats_pack_sizes(client: AsyncClient):
    """Happy path: pack-size units are displayed as 'Ream of 50'."""
    resp = await client.get("/")
    assert resp.status_code == 200
    text = resp.text
    assert "function formatUnit" in text
    assert "of ${m[2]}" in text


@pytest.mark.asyncio
async def test_root_has_edit_quantity_modal(client: AsyncClient):
    """Happy path: home has an Edit Quantity modal that can be dismissed."""
    resp = await client.get("/")
    assert resp.status_code == 200
    text = resp.text
    assert 'id="qtyModal"' in text
    assert "<h2>Edit Quantity</h2>" in text
    assert 'id="qtyModalContent"' in text
    assert "if(event.target===this)closeQtyModal()" in text
    assert 'id="qtyEdit" min="0" step="any"' in text


@pytest.mark.asyncio
async def test_root_count_is_clickable_except_in_compact_row(client: AsyncClient):
    """The count is a button in the list, but plain text in the scan modal."""
    resp = await client.get("/")
    assert resp.status_code == 200
    text = resp.text
    plain = '? `<span class="inv-count">${count}</span>`'
    button = ': `<button class="inv-count" aria-label="Edit quantity of ${name}'
    assert plain in text
    assert button in text
    assert text.index("${compact") < text.index(plain) < text.index(button)
    assert 'onclick="openQtyModal(${it.id})"' in text
    # The scan modal passes compact=true; the list does not.
    assert "`#${item.id} — ${esc(item.name)}`, true)" in text
    assert "rowHtml(it, 'invBump', esc(it.name))" in text


@pytest.mark.asyncio
async def test_root_save_quantity_validates_and_patches_quantity_only(
    client: AsyncClient,
):
    """Blank/negative input is rejected; only current_quantity is sent."""
    resp = await client.get("/")
    assert resp.status_code == 200
    text = resp.text
    body = text[text.index("async function saveQty(id)"):text.index("async function bump(")]
    assert "isNaN(qty) || qty < 0" in body
    assert body.index("isNaN(qty)") < body.index("fetch(")
    assert "method: 'PATCH'" in body
    assert "JSON.stringify({ current_quantity: qty })" in body
    assert body.index("if (!res.ok)") < body.index("closeQtyModal()")
    assert body.index("closeQtyModal()") < body.index("loadInventory()")


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "path, selector",
    [
        ("/", "input[type=number] {"),
        ("/manage", "input, select {"),
        ("/qr", "input, select {"),
    ],
)
async def test_inputs_set_text_color(client: AsyncClient, path: str, selector: str):
    """Inputs have a white background, so they must set a dark text colour."""
    resp = await client.get(path)
    assert resp.status_code == 200
    text = resp.text
    start = text.index("\n" + selector)
    rule = text[start:text.index("}", start)]
    assert "background: #fff;" in rule
    assert "color: #2c2420;" in rule
