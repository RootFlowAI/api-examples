"""Reconcile one text request locally. No network, API key or built-in prices."""

import argparse
import json
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path


def count(obj, field):
    if not isinstance(obj, dict) or field not in obj:
        raise ValueError(f"Missing {field}; check the protocol and cache details")
    value = obj[field]
    if type(value) is not int or value < 0:
        raise ValueError(f"Expected a non-negative integer for {field}")
    return value


def tokens(protocol, payload):
    if not isinstance(payload, dict):
        raise ValueError("Expected a JSON object with usage data")
    usage = payload.get("usage", payload)
    if not isinstance(usage, dict):
        raise ValueError("Missing usage data; use the final non-streaming response")
    if protocol == "messages":
        # Messages reports cache reads and writes separately from input_tokens.
        return (count(usage, "input_tokens"), count(usage, "cache_read_input_tokens"),
                count(usage, "cache_creation_input_tokens"), count(usage, "output_tokens"))
    fields = {"responses": ("input_tokens", "output_tokens"),
              "chat": ("prompt_tokens", "completion_tokens")}
    input_field, output_field = fields[protocol]
    total = count(usage, input_field)
    cached = count(usage.get(input_field + "_details"), "cached_tokens")
    if cached > total:
        raise ValueError("Cached input exceeds total input")
    return total - cached, cached, 0, count(usage, output_field)


def rate(value):
    try:
        amount = Decimal(value)
    except InvalidOperation:
        raise argparse.ArgumentTypeError("Expected a decimal rate") from None
    if not amount.is_finite() or amount < 0:
        raise argparse.ArgumentTypeError("Expected a finite, non-negative rate")
    return amount


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("protocol", choices=["messages", "responses", "chat"])
    cli.add_argument("file", help="Response or usage JSON file; - for standard input")
    cli.add_argument("--rates", nargs=4, type=rate, required=True,
                     metavar=("INPUT", "READ", "WRITE", "OUTPUT"),
                     help="Prices per million tokens in one currency or credit unit")
    args = cli.parse_args()
    try:
        raw = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(encoding="utf-8")
        counts = tokens(args.protocol, json.loads(raw))
    except (OSError, ValueError) as error:
        cli.error(str(error))

    print(f"{'component':<12} {'tokens':>10} {'cost':>14}")
    total = Decimal(0)
    for label, quantity, price in zip(("input", "cache read", "cache write", "output"), counts, args.rates):
        item = quantity * price / 1_000_000
        total += item
        print(f"{label:<12} {quantity:>10} {item:>14f}")
    print(f"{'total':<12} {sum(counts):>10} {total:>14f}")


if __name__ == "__main__":
    main()
