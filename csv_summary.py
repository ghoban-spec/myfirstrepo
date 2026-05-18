#!/usr/bin/env python3
"""Print summary statistics for a CSV file."""

from __future__ import annotations

import argparse
import csv
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Read a CSV file and print summary statistics."
    )
    parser.add_argument("csv_file", type=Path, help="Path to the CSV file to summarize")
    parser.add_argument(
        "--top",
        type=int,
        default=5,
        help="Number of most common values to show for text columns (default: 5)",
    )
    return parser.parse_args()


def is_missing(value: str | None) -> bool:
    return value is None or value.strip() == ""


def as_number(value: str) -> float | None:
    try:
        return float(value)
    except ValueError:
        return None


def print_numeric_summary(name: str, values: list[float], missing_count: int) -> None:
    print(f"\n{name}")
    print("  type: numeric")
    print(f"  non-missing values: {len(values)}")
    print(f"  missing values: {missing_count}")

    if not values:
        print("  no numeric values found")
        return

    print(f"  min: {min(values):g}")
    print(f"  max: {max(values):g}")
    print(f"  mean: {statistics.mean(values):g}")
    print(f"  median: {statistics.median(values):g}")

    if len(values) > 1:
        print(f"  stdev: {statistics.stdev(values):g}")
    else:
        print("  stdev: n/a")


def print_text_summary(
    name: str, values: list[str], missing_count: int, top_count: int
) -> None:
    print(f"\n{name}")
    print("  type: text")
    print(f"  non-missing values: {len(values)}")
    print(f"  missing values: {missing_count}")

    if not values:
        print("  no text values found")
        return

    counter = Counter(values)
    print(f"  unique values: {len(counter)}")
    print("  most common values:")
    for value, count in counter.most_common(top_count):
        print(f"    {value!r}: {count}")


def summarize_csv(csv_file: Path, top_count: int) -> None:
    if top_count < 1:
        raise ValueError("--top must be at least 1")

    with csv_file.open(newline="", encoding="utf-8-sig") as file_handle:
        reader = csv.DictReader(file_handle)

        if not reader.fieldnames:
            raise ValueError("CSV file is empty or missing a header row")

        columns = list(reader.fieldnames)
        numeric_values: dict[str, list[float]] = defaultdict(list)
        text_values: dict[str, list[str]] = defaultdict(list)
        missing_counts = Counter()
        non_missing_counts = Counter()
        row_count = 0

        for row in reader:
            row_count += 1
            for column in columns:
                raw_value = row.get(column)

                if is_missing(raw_value):
                    missing_counts[column] += 1
                    continue

                value = raw_value.strip()
                non_missing_counts[column] += 1

                number = as_number(value)
                if number is None:
                    text_values[column].append(value)
                else:
                    numeric_values[column].append(number)

    print(f"File: {csv_file}")
    print(f"Rows: {row_count}")
    print(f"Columns: {len(columns)}")

    for column in columns:
        missing_count = missing_counts[column]
        numeric_count = len(numeric_values[column])
        text_count = len(text_values[column])

        if numeric_count and not text_count:
            print_numeric_summary(column, numeric_values[column], missing_count)
        elif text_count and not numeric_count:
            print_text_summary(column, text_values[column], missing_count, top_count)
        elif numeric_count or text_count:
            print(f"\n{column}")
            print("  type: mixed")
            print(f"  non-missing values: {non_missing_counts[column]}")
            print(f"  missing values: {missing_count}")
            print(f"  numeric values: {numeric_count}")
            print(f"  text values: {text_count}")
            if numeric_count:
                print(f"  numeric mean: {statistics.mean(numeric_values[column]):g}")
            if text_count:
                counter = Counter(text_values[column])
                print("  most common text values:")
                for value, count in counter.most_common(top_count):
                    print(f"    {value!r}: {count}")
        else:
            print(f"\n{column}")
            print("  type: empty")
            print(f"  missing values: {missing_count}")


def main() -> int:
    args = parse_args()

    try:
        summarize_csv(args.csv_file, args.top)
    except FileNotFoundError:
        print(f"error: file not found: {args.csv_file}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"error: could not read {args.csv_file}: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
