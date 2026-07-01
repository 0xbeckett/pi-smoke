"""Tiny JSONL observability logger."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

LOG_PATH = Path("observations.log")


def observe(event: str, **fields: Any) -> dict[str, Any]:
    """Append one observation to observations.log and return it.

    Each observation contains a UTC ISO timestamp, the event name, and any
    extra fields supplied by the caller.
    """
    record: dict[str, Any] = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": event,
    }
    record.update(fields)

    with LOG_PATH.open("a", encoding="utf-8") as log:
        json.dump(record, log, sort_keys=True)
        log.write("\n")

    return record


def _parse_fields(args: list[str]) -> dict[str, str]:
    fields: dict[str, str] = {}
    for arg in args:
        if "=" not in arg:
            raise ValueError(f"field must be key=value: {arg}")
        key, value = arg.split("=", 1)
        if not key:
            raise ValueError(f"field key cannot be empty: {arg}")
        fields[key] = value
    return fields


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        print("usage: python observe.py <event> key=val [key=val ...]", file=sys.stderr)
        return 2

    event = args[0]
    try:
        fields = _parse_fields(args[1:])
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2

    record = observe(event, **fields)
    print(json.dumps(record, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
