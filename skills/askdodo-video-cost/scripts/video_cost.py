#!/usr/bin/env python3
"""Read public Askdodo catalog data; no keys or paid requests."""
import argparse
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import json
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

SOURCE = "https://gateway.askdodo.com/v1/api-models?type=video"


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


def positive(value):
    number = nonnegative(value)
    if number == 0:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def money(value):
    result = Decimal(str(value))
    if not result.is_finite() or result < 0:
        raise ValueError("Invalid published price")
    return result


def main():
    parser = argparse.ArgumentParser(description="Estimate exact published default-parameter text-to-video tiers without generation.")
    parser.add_argument("--model", action="append", required=True, help="exact ID; repeat to compare")
    parser.add_argument("--seconds", action="append", type=nonnegative, required=True, help="exact duration tier; repeat for multiple tiers")
    parser.add_argument("--resolution", default="720p")
    parser.add_argument("--aspect-ratio", default="16:9")
    parser.add_argument("--audio", choices=("true", "false"), default="true")
    parser.add_argument("--clips", type=positive, default=1)
    args = parser.parse_args()
    rows = catalog()
    results = []
    for model in dict.fromkeys(args.model):
        for seconds in dict.fromkeys(args.seconds):
            result = {"id": model, "seconds": seconds, "resolution": args.resolution,
                      "aspect_ratio": args.aspect_ratio, "audio": args.audio == "true", "references": "none"}
            try:
                matches = [row for row in rows if row.get("id") == model and row.get("capability") == "t2v"
                           and row.get("input_kind") == "text" and row.get("resolution") == args.resolution]
                if len(matches) != 1:
                    raise ValueError("No unique exact ID+t2v+text+resolution row")
                row = matches[0]
                for key, value in (("aspect_ratio", args.aspect_ratio), ("audio", args.audio == "true")):
                    parameter = row.get("parameters", {}).get(key, {})
                    if value not in parameter.get("values", []):
                        raise ValueError(key + " value not explicitly supported")
                    if value != parameter.get("default"):
                        raise ValueError(key + " is not the default; catalog does not establish its matching price")
                limits = row.get("input_limits")
                if not isinstance(limits, dict):
                    raise ValueError("Missing input limits; no-reference eligibility unknown")
                for key, limit in limits.items():
                    if isinstance(limit, dict) and key != "prompt" and (limit.get("required") is True or limit.get("min_count", 0) > 0):
                        raise ValueError("Required non-text input: " + key)
                pricing = row.get("pricing", {})
                if pricing.get("unit") != "microUSD/video" or pricing.get("billing") != "per_video_duration_tier":
                    raise ValueError("Unsupported or missing billing unit/method")
                tiers = [tier for tier in row.get("durations", []) if tier.get("duration_seconds") == seconds]
                if seconds <= 0 or len(tiers) != 1:
                    raise ValueError("No unique exact published duration tier; interpolation is disabled")
                raw = money(tiers[0]["price_microusd"])
                usd = raw / Decimal(10**6)
                result.update(price_microusd=str(raw), usd_per_clip=str(usd), credits_per_clip=str(usd * 100),
                              clips=args.clips, usd_total=str(usd * args.clips), credits_total=str(usd * args.clips * 100),
                              source_conditions={"capability": row["capability"], "input_kind": row["input_kind"],
                                                 "resolution": row["resolution"], "duration_seconds": tiers[0]["duration_seconds"],
                                                 "aspect_ratio": row["parameters"]["aspect_ratio"]["default"],
                                                 "audio": row["parameters"]["audio"]["default"], "reference_inputs": "none",
                                                 "billing": pricing["billing"], "price_unit": pricing["unit"],
                                                 "price_microusd": str(raw)})
            except (ValueError, KeyError, TypeError, InvalidOperation) as error:
                result.update(quote_required=True, reason=str(error))
            results.append(result)
    complete = all("usd_total" in item for item in results)
    emit({"estimates": results, "complete": complete,
          "note": "Published default-parameter tiers only, no references or extra services. Estimates do not lock future prices. For quote_required rows, use the current official video pricing/quote workflow with all parameters; no fallback total is computed.",
          "quote_workflow": "https://askdodo.com/askdodo-api/models/video/"})
    return 0 if complete else 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except HTTPError as error:
        print("Catalog HTTP error: {}. No retry or generation was attempted.".format(error.code), file=sys.stderr)
        sys.exit(1)
    except (URLError, OSError, ValueError, KeyError, TypeError, AttributeError, InvalidOperation) as error:
        print("Error: {}".format(error), file=sys.stderr)
        sys.exit(1)
