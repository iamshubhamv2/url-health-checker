#!/usr/bin/env python3
"""Concurrent CLI tool to check HTTP health, status codes, and response latency."""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass


@dataclass
class CheckResult:
    url: str
    ok: bool
    status: int | None
    latency_ms: float
    error: str | None = None


def check_url(url: str, timeout: float = 5.0) -> CheckResult:
    """Perform a single HTTP GET check and measure round-trip latency."""
    start = time.perf_counter()
    req = urllib.request.Request(url, headers={"User-Agent": "url-health-checker/1.0"}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            elapsed = round((time.perf_counter() - start) * 1000.0, 2)
            code = getattr(resp, "status", 200)
            return CheckResult(url=url, ok=(200 <= code < 400), status=code, latency_ms=elapsed)
    except urllib.error.HTTPError as exc:
        elapsed = round((time.perf_counter() - start) * 1000.0, 2)
        return CheckResult(url=url, ok=False, status=exc.code, latency_ms=elapsed, error=str(exc.reason))
    except Exception as exc:
        elapsed = round((time.perf_counter() - start) * 1000.0, 2)
        return CheckResult(url=url, ok=False, status=None, latency_ms=elapsed, error=str(exc))


def check_many(urls: list[str], timeout: float = 5.0, workers: int = 4) -> list[CheckResult]:
    """Check multiple URLs concurrently and preserve input order."""
    results: dict[str, CheckResult] = {}
    with ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futures = {pool.submit(check_url, u, timeout): u for u in urls}
        for fut in as_completed(futures):
            u = futures[fut]
            results[u] = fut.result()
    return [results[u] for u in urls]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check HTTP health and latency for one or more URLs.")
    parser.add_argument("urls", nargs="+", help="One or more http(s) URLs to check")
    parser.add_argument("--timeout", type=float, default=5.0, help="Request timeout in seconds (default: 5.0)")
    parser.add_argument("--workers", type=int, default=4, help="Concurrent worker threads (default: 4)")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output results as JSON")
    args = parser.parse_args(argv)

    results = check_many(args.urls, timeout=args.timeout, workers=args.workers)
    if args.as_json:
        print(json.dumps([asdict(r) for r in results], indent=2))
    else:
        for r in results:
            state = "OK" if r.ok else "FAIL"
            code = r.status if r.status is not None else "-"
            detail = f" ({r.error})" if r.error else ""
            print(f"[{state}] {r.url} | status={code} | {r.latency_ms} ms{detail}")

    return 0 if all(r.ok for r in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
