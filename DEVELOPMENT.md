# Development guide

For an overview and quick start, see the [README](README.md).

## Workflow

The Docker setup supports **hot-reloading**: edit code and the API restarts on its own, with no rebuild.

1. Start the stack the first time: `docker compose up --build`
2. Edit code. Files sync into the container through a volume mount.
3. Uvicorn detects the change and restarts the API.

In later sessions, run `docker compose up`. Add `--build` only when `requirements.txt` changes.

API docs are at <http://localhost:8000/docs>. Sign in to the app first.

## Configuration

The defaults work for local development. To change them, copy `.env.example` to `.env` and edit it; the comments there explain the login, session, second-account, email digest and error-tracking settings.

`docker-compose.yml` sets `DATABASE_URL` itself, which overrides the value in `.env`.

## Testing

With the stack running:

```bash
docker compose exec api pytest
```

CI also runs `ruff check .` and `mypy app/ --ignore-missing-imports`.

## Inventory history

Every stock change is also written to the append-only `inventory_events` table, in the same transaction as the change itself (`app/events.py`):

| kind | when | `delta` |
|---|---|---|
| `create` | item added | starting quantity |
| `adjust` | quantity, par level or category changed (name/unit-only edits are not recorded) | `quantity_after - quantity_before` |
| `reassign` | QR label number changed; the item's earlier events move to the new id | null |
| `delete` | item removed; its history is kept | null |

Each +/- tap in the UI is its own `adjust` event. The table has no foreign keys, so history outlives deleted items. `/api/backup` includes it, and `/api/reset` wipes it.

## Suggestions

1. **Big static pages:** the main pages in `app/static` run about 850–1100 lines. Move the shared CSS and JS into common files.
