# python-starter

Ready-to-code Python project managed with `uv`. Open `main.py` and start writing code — logging, `.env` loading, HTTP client, linting, and tests are already wired up.

## Project Layout

| Path | What it's for |
| --- | --- |
| `main.py` | **Start here.** Entry point with common imports, `logger`, and `http_client` ready to use. |
| `bootstrap.py` | Loads `.env`, configures structured stdout logging (`logger`), and builds the default `httpx.Client` (`http_client`). |
| `tests/test_main.py` | Smoke tests for `main()` and `bootstrap.py` wiring. |
| `tests/test_api_calls.py` | Mocked API tests (`httpx.MockTransport` and `unittest.mock.patch`), including error handling. |
| `tests/test_api_auth_mocking.py` | Mocked authentication tests (acting as `user_a` / `user_b`, `401`/`403` checks, and `API_KEY` env injection). |
| `tests/mock_api.py` | Reusable in-memory mock API (`create_jwt_mock_api`) that validates Bearer JWT signature, issuer, audience, and expiry. |
| `tests/test_jwt_validation.py` | End-to-end JWT validation tests against `tests/mock_api.py` (valid `token_a`, wrong issuer, wrong audience, expired, bad signature, missing token). |
| `tests/test_file_operations.py` | File metadata, reading, and missing-file tests using `tmp_path`. |
| `tests/test_data_driven.py` | Data-driven (`@pytest.mark.parametrize`) input → expected output scenarios. |
| `pyproject.toml` | Dependencies (`httpx`, `python-dotenv`), dev tools (`ruff`, `pytest`), and tool settings. |
| `.env.example` | Environment variable template (`LOG_LEVEL`, `API_BASE_URL`, `API_KEY`). Copy to `.env` for local overrides. |

## Quick Commands

```bash
# Run the app
uv run main.py

# Run all tests
uv run pytest

# Lint and format
uv run ruff check .
uv run ruff format .

# Add a dependency
uv add <package>

# Add a dev dependency
uv add --dev <package>
```

## Configuration

Copy `.env.example` to `.env` (gitignored) to configure local settings:

```bash
cp .env.example .env
```

- `LOG_LEVEL` — `DEBUG`, `INFO` (default), `WARNING`, `ERROR`
- `API_BASE_URL` — Optional base URL used by `http_client`
- `API_KEY` — Optional Bearer token automatically sent in the `Authorization` header by `http_client`
