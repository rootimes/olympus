"""Summarize a local CSV of delivery records without exposing item identifiers."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import UTC, datetime
import json
from statistics import median


TIMES = ("started_at", "completed_at", "review_requested_at", "first_response_at")


def instant(value):
    stamp = datetime.fromisoformat(value)
    if stamp.tzinfo is None:
        raise ValueError("Missing UTC offset")
    return stamp.astimezone(UTC)


def duration_summary(hours):
    result = {"samples": len(hours), "median": median(hours) if hours else None}
    if len(hours) <= 5:
        result["values"] = sorted(hours)
    return result


def measure(source, start, end):
    reader = csv.DictReader(source, strict=True)
    fields = reader.fieldnames or []
    if len(set(fields)) != len(fields) or not {"id", *TIMES[:2]} <= set(fields):
        raise ValueError("Invalid header")
    if len(set(fields).intersection(TIMES[2:])) == 1:
        raise ValueError("Incomplete review fields")

    records = defaultdict(list)
    excluded = Counter()
    rows = 0
    for row in reader:
        if None in row or None in row.values():
            raise ValueError("Invalid row width")
        rows += 1
        key = row["id"].strip()
        if not key:
            excluded["missing_id"] += 1
            continue
        records[key].append(tuple(row.get(name, "").strip() for name in TIMES))

    cycles, waits = [], []
    wait_excluded = Counter()
    incomplete = carried_in = 0
    for group in records.values():
        if len(set(group)) != 1:
            excluded["conflicting"] += len(group)
            continue
        if len(group) > 1:
            excluded["duplicate"] += len(group) - 1
        begin, done, request, response = group[0]
        if not begin:
            excluded["missing_start"] += 1
            continue
        try:
            opened = instant(begin)
            closed = instant(done) if done else None
        except (ValueError, OverflowError):
            excluded["invalid_time"] += 1
            continue
        if closed is None:
            if opened < end:
                incomplete += 1
            else:
                excluded["outside_window"] += 1
            continue
        if closed < opened:
            excluded["reversed"] += 1
            continue
        if not start <= closed < end:
            excluded["outside_window"] += 1
            continue
        carried_in += opened < start
        cycles.append((closed - opened).total_seconds() / 3600)

        if not request or not response:
            wait_excluded["missing"] += 1
            continue
        try:
            sent, replied = instant(request), instant(response)
        except (ValueError, OverflowError):
            wait_excluded["invalid_time"] += 1
            continue
        if not opened <= sent <= replied <= closed:
            wait_excluded["invalid_order"] += 1
            continue
        waits.append((replied - sent).total_seconds() / 3600)

    return {
        "start": start.isoformat(), "end": end.isoformat(), "rows": rows,
        "completed": len(cycles), "carried_in": carried_in, "incomplete": incomplete,
        "excluded": excluded, "cycle_hours": duration_summary(cycles),
        "wait_hours": {**duration_summary(waits), "excluded": wait_excluded},
    }


def main():
    parser = argparse.ArgumentParser(description="依完成時間彙整交付資料，時間須含時區偏移量。")
    parser.add_argument("csv", help="本機 UTF-8 CSV")
    parser.add_argument("--start", required=True, help="含起點的 ISO 8601 時間")
    parser.add_argument("--end", required=True, help="不含終點的 ISO 8601 時間")
    args = parser.parse_args()
    try:
        start, end = instant(args.start), instant(args.end)
    except (ValueError, OverflowError):
        parser.error("請提供含時區偏移量的起訖時間。")
    if start >= end:
        parser.error("結束時間必須晚於開始時間。")
    try:
        with open(args.csv, encoding="utf-8-sig", newline="") as source:
            report = measure(source, start, end)
    except (OSError, ValueError, csv.Error):
        parser.error("無法讀取 CSV，請核對檔案、UTF-8 編碼、欄名與欄數。")
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
