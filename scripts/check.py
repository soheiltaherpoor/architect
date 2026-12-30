"""Compare two or more deployment options in the same currency and time window. Filter on cost and measured latency, then discuss trade-offs outside these thresholds."""
import argparse
import json
import math
from pathlib import Path

EXAMPLE = json.loads(r'''{"options":[{"id":"modular","cost":350,"latency_ms":100},{"id":"services","cost":750,"latency_ms":60}],"budget":500,"max_ms":120}''')
EXPECTED = json.loads(r'''{"feasible":["modular"]}''')


def require(ok):
    if not ok:
        raise ValueError("Invalid or inconsistent input")


def label(value):
    require(type(value) is str and value.strip() and value.isprintable())
    return value


def ids(items):
    require(type(items) is list and all(label(x) for x in items))
    require(len(items) == len(set(items)))
    return items


def number(x):
    require(type(x) in (int, float) and math.isfinite(x) and x >= 0)
    return x


def records(d, key, empty=False):
    rows = d[key]
    require(type(rows) is list and len(rows) <= 2000 and (rows or empty))
    ids([x["id"] for x in rows])
    return rows


def evaluate(d):
    options = records(d, "options")
    require(len(options) >= 2)
    budget, limit = number(d["budget"]), number(d["max_ms"])
    feasible = []
    for option in options:
        # Validate both measurements even when the first one exceeds its limit.
        cost = number(option["cost"])
        latency = number(option["latency_ms"])
        if cost <= budget and latency <= limit:
            feasible.append(option["id"])
    return {"feasible": feasible}


def decode(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs))
    return obj


def invalid(_):
    raise ValueError("Use finite numbers")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--input", type=Path)
    group.add_argument("--example", action="store_true")
    group.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    try:
        if args.example:
            output = EXAMPLE
        elif args.self_test:
            require(evaluate(EXAMPLE) == EXPECTED)
            over_budget = {"id": "incomplete", "cost": EXAMPLE["budget"] + 1}
            incomplete = dict(EXAMPLE, options=[*EXAMPLE["options"], over_budget])
            for bad in ({}, None, [], incomplete):
                try:
                    evaluate(bad)
                except (TypeError, KeyError, ValueError):
                    continue
                raise ValueError("Unexpected acceptance")
            output = {"self_test":"pass"}
        else:
            path = args.input
            require(path.is_file() and not path.is_symlink())
            with path.open("rb") as f:
                raw = f.read(2_000_001)
            require(len(raw) <= 2_000_000)
            data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=decode, parse_constant=invalid)
            require(type(data) is dict)
            output = evaluate(data)
        print(json.dumps(output, ensure_ascii=False, indent=2, allow_nan=False))
    except (ValueError, KeyError, TypeError, AttributeError, OSError, OverflowError, RecursionError):
        parser.error("Invalid input. Compare your local JSON with --example and check IDs and units.")


if __name__ == "__main__":
    main()
