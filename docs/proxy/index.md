# `khulnasoft-proxy` — Middleware proxy

`khulnasoft.proxy` lets you write Khulnasoft middleware in Python. It runs
before each request reaches your app and decides whether to let it continue,
rewrite it, redirect it or answer it directly.

## Quick start

```python
from urllib.parse import quote

from khulnasoft.proxy import (
    ContinueResponse,
    Proxy,
    RedirectResponse,
    Request,
    Response,
    RewriteResponse,
)

proxy = Proxy()


@proxy.route("/old-blog/{slug}")
def old_blog(request: Request) -> Response:
    slug = quote(request.path_params["slug"])
    return RedirectResponse(f"/blog/{slug}", status_code=308)


@proxy.route("/api/{path:path}", host="{tenant}.example.com")
async def tenant_api(request: Request) -> Response:
    tenant = request.path_params["tenant"]
    path = quote(request.path_params["path"])
    return RewriteResponse(f"https://{tenant}.api.example.com/{path}")
```

## Setup

Create a proxy module, such as `proxy.py`, and set the proxy in
`khulnasoft.json` as `module:attribute`.

```json
{
  "proxy": { "entrypoint": "proxy:proxy", "matcher": ["/api/:path*", "/admin"] }
}
```

By default the proxy runs for every request; `matcher` limits it to some
paths. The proxy runs separately from your app and gets only the packages in
the `khulnasoft.proxy` dependency group of `pyproject.toml`.

```toml
[dependency-groups]
"khulnasoft.proxy" = ["khulnasoft-proxy"]
```

## Routes

`@proxy.route(path)` registers a handler for matching requests. Each request
goes to the first matching route, in registration order.

Paths capture URL parts with placeholders, available in
`request.path_params` (decoded — quote them with `urllib.parse.quote` before
building URLs from them):

- `{name}` captures one path segment as a string.
- `{name:type}` also converts the value: `str`, `int`, `float` or `uuid`.
- `{name:path}` captures any part of the path, including `/`.

Trailing slashes are optional by default; pass `strict=True` to `Proxy()` to
require exact matches.

Routes can be limited to methods and hosts:

```python
@proxy.route("/admin", methods=["GET", "POST"], host="admin.example.com")
def admin(request: Request) -> Response:
    return RewriteResponse("/internal/admin")
```

- `methods` lists accepted HTTP methods (`GET` routes also match `HEAD`).
- `host` matches a hostname, exact case, with the port ignored. It captures
  values like the path.

Handlers can be sync or async; sync handlers run in a worker thread.

## Fallback

Requests matching no route go to the fallback — a `ContinueResponse()` by
default. Pass a `Response` or handler to `Proxy(fallback=...)`, or use the
`@proxy.fallback` decorator.

## Requests

`Request` is a Starlette `Request`: `method`, `url`, `headers`,
`query_params`, `cookies`, `path_params` and `client`. WebSocket upgrades are
routed like `GET` requests; check `request.headers.get("upgrade")` to tell
them apart.

## Responses

Handlers return `Response` subclasses: `ContinueResponse()` and
`RewriteResponse(url)` pass the request on (optionally with
`request_headers` overrides — a `None` value removes a header), while
`Response`, `JSONResponse`, `PlainTextResponse`, `HTMLResponse` and
`RedirectResponse` answer directly.

Header names starting with `x-middleware-` are reserved. Background tasks are
not supported.
