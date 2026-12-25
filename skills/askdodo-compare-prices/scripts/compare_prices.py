#!/usr/bin/env python3
"""Read public Askdodo catalog data; no keys or paid requests."""
import argparse
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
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
    parser = argparse.ArgumentParser(description="Compare uncached base text workload estimates using live published prices.")
    parser.add_argument("--model", action="append", required=True, help="exact ID; repeat to compare")
    parser.add_argument("--input-tokens", type=nonnegative, required=True, help="uncached input tokens per request")
    parser.add_argument("--output-tokens", type=nonnegative, required=True, help="billed output tokens per request, including reasoning")
    parser.add_argument("--requests", type=positive, default=1)
    parser.add_argument("--protocol", default="chat_completions")
    args = parser.parse_args()
    rows = catalog()
    results = []
    for model in dict.fromkeys(args.model):
        matches = [row for row in rows if row.get("id") == model]
        result = {"id": model}
        try:
            if len(matches) != 1:
                raise ValueError("Exact ID is absent or ambiguous")
            spec = matches[0]["dodo"]
            if args.protocol not in spec.get("protocols", []):
                raise ValueError("Protocol not published for this ID")
            if args.output_tokens > spec.get("max_output_tokens", -1):
                raise ValueError("Output exceeds published limit or limit is missing")
            if args.input_tokens + args.output_tokens > spec.get("context_window", -1):
                raise ValueError("Workload exceeds published context or limit is missing")
            price = spec["price"]
            if price.get("unit") != "microUSD/1M_tokens":
                raise ValueError("Unsupported or missing billing unit")
            if "offpeak" in price or "peak_hours" in price:
                raise ValueError("Time-dependent rates require completion-time pricing; base estimate withheld")
            if "long_context" in price:
                threshold = price["long_context"].get("threshold_tokens")
                if not isinstance(threshold, int) or args.input_tokens + args.output_tokens >= threshold:
                    raise ValueError("Workload may enter long-context pricing; use matching official conditions")
            rate_in, rate_out = money(price["input"]), money(price["output"])
            per_request = (rate_in * args.input_tokens + rate_out * args.output_tokens) / Decimal(10**12)
            total = per_request * args.requests
            result.update(usd_per_million_input_tokens=format(rate_in / Decimal(10**6), "f"),
                          usd_per_million_output_tokens=format(rate_out / Decimal(10**6), "f"),
                          context_window_tokens=spec["context_window"], max_output_tokens=spec["max_output_tokens"],
                          usd_per_request=str(per_request), usd_total=str(total), credits_total=str(total * 100),
                          price_version=price.get("price_version"), effective_at=price.get("effective_at"),
                          zero_data_retention=spec.get("zero_data_retention"), tee=spec.get("tee"))
        except (KeyError, ValueError, TypeError, InvalidOperation) as error:
            result["unpriced_reason"] = str(error)
        results.append(result)
    complete = all("usd_total" in item for item in results)
    emit({"workload": vars(args), "estimates": results, "complete": complete,
          "note": "Uncached standard-time base-rate estimates before settlement rounding. Cache, long-context/time tiers, tools, search, retries and other services require matching conditions; estimates do not lock a price."})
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
