# CLAUDE.md

## What this project is

REST backend for a school enrollment-renewal flow. A guardian authenticates with a CPF
plus a code sent over WhatsApp, sees the students they are responsible for with the
charges of the target school year, and downloads the payment slips.

This repository is a public extract: the integration adapters for a client's systems are
not included. See the README.

## Commands

```bash
cd backend
uv sync
./scripts/check.sh         # ruff -> ruff format -> mypy --strict -> pytest
uv run pytest -q
uv run uvicorn enrollment_renewal.api.main:build_app --factory --app-dir src --reload
```

`--app-dir src` is not decorative: the `uv` editable install may not land on `sys.path`,
so pytest and uvicorn import straight from the source tree. Without the flag uvicorn fails
with `ModuleNotFoundError: No module named 'enrollment_renewal'`.

## Conventions

- **TDD, no exceptions:** test first (red), code next (green), `./scripts/check.sh`, commit.
- **Hexagonal architecture:** `domain` -> `ports` -> `use_cases` -> `adapters` -> `api`.
  All external I/O goes through a port (`Protocol`) and has an in-memory fake. A use case
  never imports an adapter.
- **No secrets in code.** Always settings / environment. `.env` is gitignored.
- **PII stays out of logs.** CPF only as a hash; phone always masked in responses; the log
  records the route template, never the concrete path.
- **SQL is always parameterized.** Never an f-string in a query.
- Code, identifiers and messages in English. Brazilian domain terms with no clean English
  equivalent (CPF) keep their name and are explained where they are defined.
