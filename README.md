# Drogo Slice

**Scan a shelf label, update the count, see what needs restocking.**

An internal inventory tracker for coffee shops, in production at [Saint Drogo's Coffee & Bakehouse](https://saintdrogoscoffee.com) in Lowville, NY.

![Drogo Slice home screen, with a QR scanner button and a searchable stock list](drogo-slice.jpg)

## What it does

- **Scan to update:** open an item by scanning its QR label, then adjust the count.
- **Spot shortages:** items are flagged *Low* or *Critical* against their target (par) level.
- **Print labels:** make QR labels for existing items, or print blanks ahead of time.
- **Email a digest:** send a summary of everything that needs restocking.
- **Keep a history:** every stock change is recorded, and all data can be exported as JSON.

## Quick start

With Docker running:

```bash
docker compose up --build
```

Open <http://localhost:8000> and sign in with `admin` / `changeme`. These are local defaults, so change them before deploying.

## Built with

FastAPI, PostgreSQL and plain HTML/JavaScript, packaged with Docker and configured for Railway.

## More

- [Development guide](DEVELOPMENT.md): workflow, configuration, tests and inventory history
- [Third-party notices](THIRD_PARTY_NOTICES.md)
- [MIT License](LICENSE)
