#!/usr/bin/env python3
"""Read public Askdodo catalog data; no keys or paid requests."""
import argparse
from datetime import datetime, timezone
import json
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

SOURCE = "https://gateway.askdodo.com/v1/api-models?type=text"


def catalog():
    request = Request(SOURCE, headers={"Accept": "application/json", "User-Agent": "Askdodo-Skills/1.0"})
    with urlopen(request, timeout=30) as response:
        data = json.load(response)
    rows = data.get("data")
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError("Unexpected catalog schema; check the current API documentation")
    return rows


def emit(result):
    print(json.dumps({"source": SOURCE, "fetched_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), **result}, indent=2))


def nonnegative(value):
    number = int(value)
    if number < 0:
        raise argparse.ArgumentTypeError("must be a nonnegative integer")
    return number


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol", default="chat_completions", help="exact Developer API protocol name")
    parser.add_argument("--private", action="store_true", help="require explicit zero_data_retention=true")
    parser.add_argument("--tee", action="store_true", help="require explicit tee=true; does not verify attestation")
    parser.add_argument("--tools", action="store_true")
    parser.add_argument("--vision", action="store_true")
    parser.add_argument("--structured-output", action="store_true")
    parser.add_argument("--input-tokens", type=nonnegative, default=0)
    parser.add_argument("--output-tokens", type=nonnegative, default=0)
    parser.add_argument("--limit", type=nonnegative, default=10, help="maximum rows displayed; 0 displays none")
    args = parser.parse_args()
    matches = []
    for row in catalog():
        spec = row.get("dodo", {})
        if args.protocol not in spec.get("protocols", []):
            continue
        required = {"zero_data_retention": args.private, "tee": args.tee, "tools": args.tools,
                    "vision": args.vision, "structured_output": args.structured_output}
        if any(enabled and spec.get(key) is not True for key, enabled in required.items()):
            continue
        if args.output_tokens and (not isinstance(spec.get("max_output_tokens"), int)
                                   or spec["max_output_tokens"] < args.output_tokens):
            continue
        total = args.input_tokens + args.output_tokens
        if total and (not isinstance(spec.get("context_window"), int) or spec["context_window"] < total):
            continue
        matches.append({"id": row.get("id"), "name": row.get("name"),
                        **{key: spec.get(key) for key in ("protocols", "context_window", "max_output_tokens",
                           "tools", "vision", "structured_output", "zero_data_retention", "tee")}})
    emit({"matches": matches[:args.limit], "count": len(matches), "shown": min(args.limit, len(matches)),
          "note": "Published support only; no quality benchmark, account-access check, attestation or E2EE verification."})
    return 0 if matches else 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except HTTPError as error:
        print("Catalog HTTP error: {}. No retry or generation was attempted.".format(error.code), file=sys.stderr)
        sys.exit(1)
    except (URLError, OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print("Error: {}".format(error), file=sys.stderr)
        sys.exit(1)
