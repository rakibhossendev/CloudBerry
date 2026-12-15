# AGENTS.md — Agent instructions for CloudBerry

## What this is

CloudBerry is a small educational Python HTTP backend framework (early prototype).
It uses the Python standard library only — **no third-party dependencies**.
Target Python: 3.14.

## Project layout

```text
cloudberry/                 framework package
  __init__.py               public exports (CloudBerry, Request, Response, Router, exceptions)
  app.py                    CloudBerry app: endpoint(), include_router(), run()
  routing.py                Route, Router, SUPPORTED_METHODS, exceptions, path matching
  server.py                 stdlib ThreadingHTTPServer adapter
  request.py                Request object (path, query, body)
  response.py               Response object + from_result()
Test/                       runnable example app
  app.py                    direct inclusion + register.py inclusion example
  register.py               register_routes(app) inclusion style
  router/students.py        example Router module
tests/                      unittest suite (tests/test_modular_router.py)
test.py                     manual demo app backed by data/data.json
cloudberry_v1_planning/     planning docs — source of truth for the roadmap
README.md                   user documentation; status table reflects reality
AGENTS.md                   this file
```

## Commands

- Run tests: `python3 -m unittest discover -s tests -t . -v` (from the repo root)
- Run the example app: `python3 Test/app.py`
- Run the demo app: `python3 test.py`
- Never add dependencies without asking the maintainer first.

## Architecture rules

- Routing logic lives ONLY in `cloudberry/routing.py`. `app.py` only coordinates registration.
- `server.py` dispatches through `app.router.resolve(method, path)` — keep that contract.
- `SUPPORTED_METHODS` in `routing.py` is the single source of truth for HTTP methods
  (`GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS`). Never invent new methods.
- Route paths and prefixes must start with `/`. Handlers must be callable.
- Duplicate routes and duplicate router inclusion must RAISE — never silently overwrite.
- Validation errors subclass `ValueError`/`TypeError` so existing `except` clauses keep working.
- A failed `include_router()` call must register nothing (atomic: plan, check, then register).
- A feature is "done" only when it has code, tests, and an updated README status row.

## Conventions

- Plain, beginner-friendly Python. No metaclasses, no advanced dynamic dispatch, no async yet.
- Naming: `add_route` / `endpoint` / `include_router` / `resolve` / `match_path`.
- Match the existing style: short section comments, simple dataclasses, clear error messages.
- Dynamic routes use `{param}` segments; route params are returned as strings.
- Do not commit `__pycache__` changes as intentional edits.
- Do not rewrite working subsystems to add a feature; extend them minimally.
