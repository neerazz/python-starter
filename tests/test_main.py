import httpx

from bootstrap import http_client, logger
from main import main


def test_main_runs(caplog) -> None:
    with caplog.at_level("INFO", logger="app"):
        main()
    assert "python-starter is ready." in caplog.text


def test_bootstrap_wiring() -> None:
    assert logger.name == "app"
    assert isinstance(http_client, httpx.Client)
