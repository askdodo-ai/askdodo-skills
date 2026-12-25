#!/usr/bin/env python3
"""Inspect and cost-rank public Askdodo text routes. No key or inference calls."""
import argparse
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

SOURCE = "https://gateway.askdodo.com/v1/api-models?type=text"
FIELDS = ("protocols", "context_window", "max_output_tokens", "tools", "vision",
          "structured_output", "zero_data_retention", "tee", "catalog_revision")


def count(value):
    try:
        number = int(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError("must be a nonnegative integer") from error
    if number < 0:
        raise argparse.ArgumentTypeError("must be a nonnegative integer")
    return number


def money(value):
    try:
        number = Decimal(str(value))
    except InvalidOperation as error:
        raise ValueError("Invalid price or budget") from error
    if not number.is_finite() or number < 0:
        raise ValueError("Price or budget must be finite and nonnegative")
    return number


def budget(value):
    try:
        return money(value)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from error


def load_catalog(args):
    if args.catalog_file:
        raw = json.loads(Path(args.catalog_file).read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ValueError("Catalog must be an object")
        catalog = raw.get("catalog", raw)
        fetched = raw.get("fetched_utc")
        live = False
    else:
        request = Request(SOURCE, headers={"Accept": "application/json", "User-Agent": "Askdodo-Skills/1.0"})
        with urlopen(request, timeout=30) as response:
            catalog = json.load(response)
        fetched = datetime.now(timezone.utc).isoformat(timespec="seconds")
        live = True
    if not isinstance(catalog, dict) or not isinstance(catalog.get("data"), list):
        raise ValueError("Unexpected catalog schema")
    ids = set()
    for row in catalog["data"]:
        if not isinstance(row, dict) or not isinstance(row.get("id"), str) or row["id"] in ids:
            raise ValueError("Missing or duplicate text model ID")
        ids.add(row["id"])
        spec = row.get("dodo")
        if not isinstance(spec, dict) or not isinstance(spec.get("protocols"), list):
            raise ValueError("Missing text route protocols")
    if args.snapshot:
        if not live:
            raise ValueError("--snapshot requires a live fetch; do not refresh the age of offline data")
        with Path(args.snapshot).open("x", encoding="utf-8") as output:
            json.dump({"source": SOURCE, "fetched_utc": fetched, "catalog": catalog}, output, indent=2)
            output.write("\n")
    return catalog["data"], fetched, live


def estimate(spec, args):
    price = spec.get("price")
    if not isinstance(price, dict) or price.get("unit") != "microUSD/1M_tokens":
        raise ValueError("Missing or unsupported price unit")
    if "offpeak" in price or "peak_hours" in price:
        raise ValueError("Time-dependent rate requires matching conditions")
    if "long_context" in price:
        tier = price["long_context"]
        threshold = tier.get("threshold_tokens") if isinstance(tier, dict) else None
        if not isinstance(threshold, int) or args.input_tokens + args.output_tokens >= threshold:
            raise ValueError("Possible long-context tier requires matching conditions")
    if price.get("input") is None or price.get("output") is None:
        raise ValueError("Missing input/output rate")
    inp, out = money(price["input"]), money(price["output"])
    usd = (inp * args.input_tokens + out * args.output_tokens) * args.requests / Decimal(10**12)
    return usd, {"usd_total": str(usd), "credits_total": str(usd * 100),
                 "usd_per_million_input_tokens": str(inp / Decimal(10**6)),
                 "usd_per_million_output_tokens": str(out / Decimal(10**6)),
                 "price_version": price.get("price_version"), "effective_at": price.get("effective_at")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--protocol", default="chat_completions", help="Native protocol by default; use --allow-conversion to screen a Gateway API surface")
    parser.add_argument("--allow-conversion", action="store_true", help="Include Chat-capable models using Gateway-converted Responses/Messages")
    parser.add_argument("--web-search", action="store_true", help="Require Gateway search on Responses/Messages, tool support and explicit non-TEE metadata")
    for option in ("private", "tee", "tools", "vision", "structured-output"):
        parser.add_argument("--" + option, action="store_true")
    parser.add_argument("--input-tokens", type=count, default=1000)
    parser.add_argument("--output-tokens", type=count, default=256)
    parser.add_argument("--requests", type=count, default=1)
    parser.add_argument("--budget-usd", type=budget)
    parser.add_argument("--limit", type=count, default=10)
    parser.add_argument("--matrix", action="store_true")
    parser.add_argument("--catalog-file", help="Offline raw catalog or timestamped snapshot")
    parser.add_argument("--snapshot", help="Explicit path to write the newly fetched snapshot")
    args = parser.parse_args()
    if args.web_search and args.protocol not in ("responses", "messages"):
        parser.error("--web-search requires --protocol responses or messages; Chat web_search_options is unsupported")
    if args.requests == 0:
        parser.error("--requests must be positive")
    rows, fetched, live = load_catalog(args)
    matrix, candidates, rejected, counts = [], [], [], {}
    required = {"zero_data_retention": args.private, "tee": args.tee, "tools": args.tools,
                "vision": args.vision, "structured_output": args.structured_output}
    for row in rows:
        spec = row["dodo"]
        native = spec["protocols"]
        surfaces = list(native)
        if "chat_completions" in native:
            surfaces = list(dict.fromkeys([*surfaces, "responses", "messages"]))
        mode = "native" if args.protocol in native else (
            "converted" if args.allow_conversion and args.protocol in surfaces else None)
        protocol_match = mode
        if mode and args.web_search and args.protocol == "messages":
            mode = "converted"  # Gateway-executed Messages web tools use conversion even on native models.
        contract = "translation" if row["id"] == "seed-translation-u" else "ordinary_text"
        item = {"id": row["id"], **{key: spec.get(key) for key in FIELDS},
                "native_protocols": native, "api_surfaces": surfaces,
                "protocol_match": protocol_match, "route_mode": mode, "contract": contract, "price": spec.get("price")}
        matrix.append(item)
        for protocol in spec["protocols"]:
            if not isinstance(protocol, str):
                raise ValueError("Invalid protocol value")
            counts[protocol] = counts.get(protocol, 0) + 1
        reasons = []
        if mode is None:
            label = "Gateway API surface unavailable under conversion rules" if args.allow_conversion else "native protocol not published (conversion not enabled)"
            reasons.append(label + ": " + args.protocol)
        if args.structured_output and args.protocol == "responses":
            reasons.append("Responses surface supports text output only, not structured JSON format")
        if args.web_search:
            if spec.get("tools") is not True:
                reasons.append("Gateway search requires tools explicitly true")
            if spec.get("tee") is not False:
                reasons.append("Gateway network tools require a nonconfidential route; tee must be explicitly false")
            if contract == "translation":
                reasons.append("Native translation contract rejects tools and search")
        reasons.extend(key + " is not explicitly true" for key, needed in required.items()
                       if needed and spec.get(key) is not True)
        for field, need in (("context_window", args.input_tokens + args.output_tokens),
                            ("max_output_tokens", args.output_tokens)):
            ceiling = spec.get(field)
            if not isinstance(ceiling, int) or isinstance(ceiling, bool) or ceiling < need:
                reasons.append(field + " is missing or insufficient")
        usd = None
        try:
            usd, pricing = estimate(spec, args)
        except (ValueError, TypeError, InvalidOperation) as error:
            pricing = {"unpriced_reason": str(error)}
        if args.budget_usd is not None:
            if usd is None:
                reasons.append("budget cannot be verified: " + pricing["unpriced_reason"])
            elif usd > args.budget_usd:
                reasons.append("base-rate estimate exceeds budget")
        if reasons:
            rejected.append({"id": row["id"], "reasons": reasons})
        else:
            candidates.append((usd, {**item, "estimate": pricing}))
    candidates.sort(key=lambda pair: (pair[0] is None, pair[0] or Decimal(0), pair[1]["id"]))
    constraints = {key: str(value) if isinstance(value, Decimal) else value
                   for key, value in vars(args).items() if key not in ("snapshot", "catalog_file")}
    result = {"source": SOURCE, "fetched_utc": fetched, "live": live,
              "catalog_rows": len(rows), "protocol_counts": counts,
              "protocol_mode": "api_surface" if args.allow_conversion else "native",
              "constraints": constraints,
              "eligible_count": len(candidates), "candidates": [item for _, item in candidates[:args.limit]],
              "rejected": rejected,
              "note": "Native protocol declarations and documented Gateway conversion rules; no authenticated availability check. Published capability claims; uncached base-rate estimates only. Excludes cache, tools/search rounds, retries, time/context tiers and settlement rounding. No inference, account check, quality benchmark or E2EE verification."}
    if args.matrix:
        result["matrix"] = matrix
    print(json.dumps(result, indent=2))
    return 0 if args.matrix or candidates else 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except HTTPError as error:
        print("Catalog HTTP error: {}. No retry or inference attempted.".format(error.code), file=sys.stderr)
        sys.exit(1)
    except (URLError, OSError, ValueError, TypeError, KeyError, InvalidOperation) as error:
        print("Error: {}".format(error), file=sys.stderr)
        sys.exit(1)
