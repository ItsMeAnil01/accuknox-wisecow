#!/usr/bin/env python3
import argparse
import sys
import time
import urllib.error
import urllib.request


def check_app(url, expected=None, timeout=5.0):
    start = time.monotonic()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            status = resp.status
    except urllib.error.HTTPError as exc:
        status = exc.code
    except Exception as exc:
        elapsed_ms = (time.monotonic() - start) * 1000
        print(f"DOWN {url} error={exc} time={elapsed_ms:.0f}ms")
        return False

    elapsed_ms = (time.monotonic() - start) * 1000
    is_up = (status == expected) if expected is not None else (200 <= status < 300)
    expected_label = str(expected) if expected is not None else "2xx"
    state = "UP" if is_up else "DOWN"
    print(f"{state} {url} status={status} expected={expected_label} time={elapsed_ms:.0f}ms")
    return is_up


def parse_args():
    parser = argparse.ArgumentParser(description="Check application health via HTTP status")
    parser.add_argument("url", nargs="?", default="http://127.0.0.1:4499/")
    parser.add_argument("expected", nargs="?", type=int, default=None)
    parser.add_argument("--timeout", type=float, default=5.0)
    return parser.parse_args()


def main():
    args = parse_args()
    return 0 if check_app(args.url, args.expected, args.timeout) else 1


if __name__ == "__main__":
    sys.exit(main())
