import logging
import os
import sys

import httpx
from dotenv import load_dotenv

load_dotenv()


def setup_logging(level: str | None = None) -> logging.Logger:
    log_level = (level or os.getenv("LOG_LEVEL", "INFO")).upper()
    logging.basicConfig(
        level=getattr(logging, log_level, logging.INFO),
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        stream=sys.stdout,
        force=True,
    )
    # Keep noisy third-party HTTP logs at WARNING unless DEBUG is explicitly requested.
    if log_level != "DEBUG":
        logging.getLogger("httpx").setLevel(logging.WARNING)
        logging.getLogger("httpcore").setLevel(logging.WARNING)
    return logging.getLogger("app")


def create_http_client(
    base_url: str | None = None,
    timeout: float = 30.0,
) -> httpx.Client:
    headers: dict[str, str] = {}
    if api_key := os.getenv("API_KEY"):
        headers["Authorization"] = f"Bearer {api_key}"

    return httpx.Client(
        base_url=base_url or os.getenv("API_BASE_URL", ""),
        headers=headers,
        timeout=timeout,
        follow_redirects=True,
    )


logger = setup_logging()
http_client = create_http_client()
