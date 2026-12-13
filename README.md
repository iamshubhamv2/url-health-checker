# URL Health Checker

A lightweight, zero-dependency Python CLI for concurrently checking HTTP endpoints, status codes, and response latency.

## Why This Project Matters
Quickly verifying whether websites, APIs, or GitHub Pages deployments are reachable from CI pipelines or local terminals without installing heavy third-party packages.

## Features
- Concurrent endpoint checks using `ThreadPoolExecutor`
- Configurable timeout and worker count
- Human-readable and `--json` output modes
- Exit code `0` when all endpoints succeed, `1` on any failure
- Unit-tested with Python's built-in `unittest` and `unittest.mock`

## Usage
```bash
python3 checker.py https://iamshubhamv2.github.io https://github.com
python3 checker.py --json --timeout 3 https://iamshubhamv2.github.io
```

## Running Tests
```bash
python3 -m unittest discover -s tests -v
```
