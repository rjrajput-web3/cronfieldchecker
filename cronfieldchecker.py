#!/usr/bin/env python3
"""Check a five-field cron expression and explain each field in plain words.

Usage:
    python3 cronfieldchecker.py "*/15 9-17 * * 1-5"
    python3 cronfieldchecker.py --file crontab.txt

Each non-empty, non-comment line of a file is checked. A leading
environment assignment (NAME=value) is skipped, and a leading @daily style
shortcut is reported as valid. The command part after the five fields is
ignored; only the schedule fields are validated.

Exit codes: 0 = every expression valid, 1 = at least one invalid,
2 = usage or file error.
"""

import argparse
import re
import sys

FIELDS = [
    ("minute", 0, 59),
    ("hour", 0, 23),
    ("day of month", 1, 31),
    ("month", 1, 12),
    ("day of week", 0, 7),
]

MONTHS = {name: i + 1 for i, name in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun",
     "jul", "aug", "sep", "oct", "nov", "dec"])}
WEEKDAYS = {name: i for i, name in enumerate(
    ["sun", "mon", "tue", "wed", "thu", "fri", "sat"])}

SHORTCUTS = {"@reboot", "@yearly", "@annually", "@monthly",
             "@weekly", "@daily", "@midnight", "@hourly"}

ENV_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")


def resolve(token, field_index):
    """Return the numeric value of a token, or None if not a valid name/number."""
    low = token.lower()
    if field_index == 3 and low in MONTHS:
        return MONTHS[low]
    if field_index == 4 and low in WEEKDAYS:
        return WEEKDAYS[low]
    if token.isdigit():
        return int(token)
    return None


def check_field(text, index):
    """Validate one field. Returns a list of problem strings (empty = valid)."""
    name, low, high = FIELDS[index]
    problems = []
    if text == "":
        return [f"{name}: empty field"]
    for part in text.split(","):
        if part == "":
            problems.append(f"{name}: empty item in list '{text}'")
            continue
        base, slash, step = part.partition("/")
        if slash:
            if not step.isdigit() or int(step) == 0:
                problems.append(f"{name}: step must be a positive number in '{part}'")
                continue
        if base == "*":
            continue
        if "-" in base:
            start_s, _, end_s = base.partition("-")
            start = resolve(start_s, index)
            end = resolve(end_s, index)
            if start is None or end is None:
                problems.append(f"{name}: bad range '{part}'")
                continue
            for value in (start, end):
                if not low <= value <= high:
                    problems.append(
                        f"{name}: {value} out of range {low}-{high} in '{part}'")
            if start > end:
                problems.append(f"{name}: range start after end in '{part}'")
            continue
        value = resolve(base, index)
        if value is None:
            problems.append(f"{name}: '{base}' is not a number or known name")
        elif not low <= value <= high:
            problems.append(f"{name}: {value} out of range {low}-{high}")
    return problems


def describe_field(text, index):
    name = FIELDS[index][0]
    if text == "*":
        return f"{name}: every value"
    return f"{name}: {text}"


def check_expression(expr):
    """Return (problems, description_lines) for one cron line."""
    stripped = expr.strip()
    parts = stripped.split()
    if parts and parts[0] in SHORTCUTS:
        return [], [f"shortcut: {parts[0]}"]
    if len(parts) < 5:
        return [f"expected 5 schedule fields, found {len(parts)}"], []
    fields = parts[:5]
    problems = []
    for i, field in enumerate(fields):
        problems.extend(check_field(field, i))
    description = [describe_field(field, i) for i, field in enumerate(fields)]
    return problems, description


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Validate five-field cron expressions.")
    parser.add_argument("expression", nargs="?",
                        help='cron expression, e.g. "*/15 9-17 * * 1-5"')
    parser.add_argument("--file", help="check every schedule line in a crontab file")
    args = parser.parse_args(argv)

    lines = []
    if args.file:
        try:
            with open(args.file, "r", encoding="utf-8") as handle:
                raw_lines = handle.readlines()
        except OSError as exc:
            print(f"error: cannot read {args.file}: {exc.strerror}", file=sys.stderr)
            return 2
        for number, raw in enumerate(raw_lines, 1):
            line = raw.strip()
            if not line or line.startswith("#") or ENV_RE.match(line):
                continue
            lines.append((f"line {number}", line))
        if not lines:
            print("no schedule lines found")
            return 0
    elif args.expression:
        lines.append(("expression", args.expression))
    else:
        parser.print_usage(sys.stderr)
        return 2

    any_bad = False
    for label, expr in lines:
        problems, description = check_expression(expr)
        if problems:
            any_bad = True
            print(f"{label}: INVALID  {expr}")
            for problem in problems:
                print(f"  - {problem}")
        else:
            print(f"{label}: OK  {expr}")
            for line in description:
                print(f"  {line}")
    return 1 if any_bad else 0


if __name__ == "__main__":
    sys.exit(main())
