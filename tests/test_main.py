import logging

import httpx
import pytest

from bootstrap import create_http_client, http_client, logger, setup_logging
from main import main


def test_main_runs(caplog) -> None:
    with caplog.at_level("INFO", logger="app"):
        main()
    assert "python-starter is ready." in caplog.text


def test_bootstrap_wiring() -> None:
    assert logger.name == "app"
    assert isinstance(http_client, httpx.Client)


def test_invalid_log_level_falls_back_to_info() -> None:
    configured = setup_logging(level="NOT_A_REAL_LEVEL")
    assert configured.getEffectiveLevel() == logging.INFO


def test_client_without_api_key_omits_auth_header(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("API_KEY", raising=False)
    monkeypatch.delenv("API_BASE_URL", raising=False)

    client = create_http_client()
    try:
        assert "Authorization" not in client.headers
    finally:
        client.close()
