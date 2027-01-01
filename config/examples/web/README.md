# OPL — headless API example

This is a language/runtime example, not an application frontend. It exercises
the bounded loopback HTTP server and JSON request/response path without serving
static files or rendering a browser page.

## Run

From the repository root:

```sh
python -m oplague.lang web-check examples/web/hello.opl
python -m oplague.lang serve examples/web/hello.opl
```

The server listens on `127.0.0.1:8080`. The example exposes:

- `GET /` — API profile metadata as JSON.
- `GET /api/health` — health response.
- `GET /api/hello/:name` — path and query interpolation.
- `POST /api/echo` — bounded JSON echo.

The example contains no HTML, CSS, JavaScript, static mounts or browser
runtime. It is a development preview, not a production service. Do not expose
it directly to the public internet. Authentication, TLS, persistence,
WebSockets and the production backend remain separate roadmap capabilities.
