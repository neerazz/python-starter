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


def test_api_call_works() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url == httpx.URL("https://api.example.com/health")
        return httpx.Response(200, json={"status": "ok"})

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        response = client.get("https://api.example.com/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_fetch_file_info(tmp_path) -> None:
    sample_file = tmp_path / "sample.txt"
    sample_file.write_text("hello world", encoding="utf-8")

    stat = sample_file.stat()
    assert sample_file.exists()
    assert sample_file.name == "sample.txt"
    assert stat.st_size == len("hello world")
    assert sample_file.read_text(encoding="utf-8") == "hello world"
