#!/usr/bin/env python
"""Quickly verify a running containerized sentiment API."""
import json
import os
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

API_URL = os.environ.get("API_URL", "http://127.0.0.1:8000").rstrip("/")


def request_json(path: str, payload: dict | None = None) -> dict:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    request = Request(
        f"{API_URL}{path}",
        data=data,
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=10) as response:
        return json.load(response)


def main() -> int:
    try:
        health = request_json("/health")
        if health.get("status") != "OK":
            raise RuntimeError(f"Unexpected health response: {health!r}")
        prediction = request_json(
            "/predict",
            {"text": "Livraison rapide, produit conforme, très satisfait"},
        )
        if prediction.get("label") != "POSITIVE":
            raise RuntimeError(f"Unexpected prediction response: {prediction!r}")
    except (HTTPError, URLError, TimeoutError, RuntimeError) as error:
        print(f"Smoke test failed: {error}", file=sys.stderr)
        return 1
    print("Smoke test passed: API healthy and prediction returned POSITIVE.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
