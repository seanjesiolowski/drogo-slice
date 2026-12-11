# Third-Party Notices

Drogo Slice itself is MIT-licensed (see `LICENSE`). The third-party components
below are loaded from a CDN at runtime or installed from PyPI; none of their
code is vendored into this repository.

## JavaScript (loaded from CDN)

### html5-qrcode
- Used in: `app/static/index.html` (camera QR scanning)
- Source: https://github.com/mebjas/html5-qrcode (loaded via unpkg)
- License: Apache License 2.0 (http://www.apache.org/licenses/LICENSE-2.0)

### qrcode-generator
- Used in: `app/static/qr.html` (QR label generation)
- Source: https://github.com/kazuhikoarase/qrcode-generator (loaded via jsDelivr)
- License: MIT

> MIT License
>
> Copyright (c) 2009 Kazuhiko Arase
>
> Permission is hereby granted, free of charge, to any person obtaining a copy
> of this software and associated documentation files (the "Software"), to deal
> in the Software without restriction, including without limitation the rights
> to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
> copies of the Software, and to permit persons to whom the Software is
> furnished to do so, subject to the following conditions:
>
> The above copyright notice and this permission notice shall be included in all
> copies or substantial portions of the Software.
>
> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
> IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
> FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
> AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
> LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
> OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
> SOFTWARE.

## Python dependencies (installed via pip, see `requirements.txt`)

Licensed under permissive terms (MIT, Apache-2.0, or BSD) by their respective
authors: FastAPI, Uvicorn, SQLAlchemy, asyncpg, Pydantic, Alembic, Sentry SDK,
httpx, python-multipart, aiosqlite, pytest, ruff, mypy.

## Fonts and images

No fonts or images are redistributed. The UI references operating-system font
names (e.g. Georgia, Roboto, system-ui) only. PNG files in this repository are
project screenshots/diagrams created for Drogo Slice.
