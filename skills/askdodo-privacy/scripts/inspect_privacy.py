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


def main():
    parser = argparse.ArgumentParser(description="Inspect Developer API text privacy claims for an exact model ID.")
    parser.add_argument("model")
    args = parser.parse_args()
    rows = [row for row in catalog() if row.get("id") == args.model]
    if len(rows) != 1:
        raise ValueError("Exact model ID is absent or ambiguous")
    spec = rows[0].get("dodo", {})
    retention = spec.get("zero_data_retention")
    label = "Private" if retention is True else "Anonymous" if retention is False else "Unknown"
    emit({"id": args.model, "published_inference_tier": label,
          "zero_data_retention": retention, "tee_listed": spec.get("tee"),
          "protocols": spec.get("protocols", []), "e2ee_verified": False,
          "note": "Catalog claims only. Private concerns inference prompts/responses; files, generated media, tools and account/billing/security/support records have separate boundaries. TEE support does not establish client encryption or verified request attestation."})
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except HTTPError as error:
        print("Catalog HTTP error: {}. No retry or generation was attempted.".format(error.code), file=sys.stderr)
        sys.exit(1)
    except (URLError, OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print("Error: {}".format(error), file=sys.stderr)
        sys.exit(1)
