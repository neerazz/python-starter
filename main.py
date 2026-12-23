import json  # noqa: F401
import os  # noqa: F401
from pathlib import Path  # noqa: F401

import httpx  # noqa: F401

from bootstrap import http_client, logger  # noqa: F401


def main() -> None:
    logger.info("python-starter is ready.")
    # Example API call:
    # resp = http_client.get("https://httpbin.org/get")
    # resp.raise_for_status()
    # logger.info("Response: %s", resp.json())


if __name__ == "__main__":
    main()
