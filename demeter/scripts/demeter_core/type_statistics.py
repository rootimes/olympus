"""Build a static typing dashboard from date/WPM/accuracy Markdown rows."""

from datetime import date
from html import escape
import math
import re


def prepare(markdown, lang, metadata=None):
    chinese = lang.lower().startswith("zh")
    rows, normalized, seen = [], [], set()
    in_table = False
    for line in markdown.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if line.lstrip().startswith("|") and len(cells) >= 3 and cells[1].lower() == "wpm":
            in_table = True
            normalized.append("| " + " | ".join(cells[:3] + ["備註" if chinese else "Notes"]) + " |")
            continue
        if in_table and line.lstrip().startswith("|"):
            if all(re.fullmatch(r":?-+:?", cell.replace(" ", "")) for cell in cells):
                normalized.append("| --- | --- | --- | --- |")
                continue
            if len(cells) >= 3:
                normalized.append("| " + " | ".join(cells[:3] + [" · ".join(cells[3:])]) + " |")
                if cells[1] in ("-", "") and cells[2] in ("-", ""):
                    continue
                try:
                    day = date.fromisoformat(cells[0])
                    wpm = None if cells[1] in ("-", "") else float(cells[1])
                    accuracy = None if cells[2] in ("-", "") else float(cells[2].rstrip("%"))
                except ValueError as error:
                    raise ValueError(f"Invalid typing record: {line}") from error
                if day in seen:
                    raise ValueError(f"Duplicate typing date: {day}")
                seen.add(day)
                if wpm is not None and (not math.isfinite(wpm) or wpm < 0):
                    raise ValueError(f"Invalid WPM for {day}")
                if accuracy is not None and (not math.isfinite(accuracy) or not 0 <= accuracy <= 100):
                    raise ValueError(f"Invalid accuracy for {day}; expected 0–100 percent.")
                rows.append((day, wpm, accuracy))
                continue
        in_table = False
        normalized.append(line)
    rows.sort()
    speeds = [row[1] for row in rows if row[1] is not None]
    accuracies = [row[2] for row in rows if row[2] is not None]
    labels = (["有紀錄天數", "平均 WPM", "最高 WPM", "平均正確率"] if chinese
              else ["Recorded days", "Average WPM", "Best WPM", "Average accuracy"])
    values = [str(len(rows)), f"{sum(speeds)/len(speeds):.1f}" if speeds else "—",
              f"{max(speeds):g}" if speeds else "—",
              f"{sum(accuracies)/len(accuracies):.1f}%" if accuracies else "—"]
    dashboard = '<section class="type-summary" aria-label="Statistics">' + "".join(
        f'<div class="type-metric"><span>{label}</span><strong>{value}</strong></div>'
        for label, value in zip(labels, values)) + "</section>"
    note = ("「-」與空白不計入平均值；各指標只計算有值的紀錄。趨勢圖不連接缺漏日期。" if chinese
            else "Missing values are excluded from each metric. Lines break across missing dates.")
    dashboard += f'<p class="type-note">{note}</p>'
    if rows:
        dashboard += chart(rows, 1, "WPM", *axis_range(speeds))
        dashboard += chart(rows, 2, "正確率 (%)" if chinese else "Accuracy (%)", *axis_range(accuracies, ceiling=100))
    else:
        dashboard += '<p>' + ("尚無有效的練習紀錄。" if chinese else "No recorded practice yet.") + '</p>'
    return "\n".join(normalized) + "\n", {"statistics": dashboard}


def axis_range(values, *, ceiling=None):
    if not values:
        return 0, ceiling or 10
    minimum, maximum = min(values), max(values)
    spread = maximum - minimum
    padding = max(spread * .1, 1)
    step = 10 ** math.floor(math.log10(max(spread, 1))) / 2
    lower = max(0, math.floor((minimum - padding) / step) * step)
    upper = math.ceil((maximum + padding) / step) * step
    upper = min(upper, ceiling) if ceiling is not None else upper
    return lower, upper


def chart(rows, column, label, lower, upper):
    first, last = rows[0][0], rows[-1][0]
    span = max((last - first).days, 1)
    left, right, top, bottom = 76, 734, 36, 210
    parts = [f'<figure class="type-chart"><figcaption>{escape(label)}<span class="type-range">Y: {lower:g} – {upper:g}</span></figcaption>',
             f'<svg viewBox="0 0 760 270" role="group" aria-label="{escape(label, quote=True)}: {first} – {last}; Y: {lower:g} – {upper:g}">']
    for fraction in (0, .5, 1):
        y = bottom - (bottom - top) * fraction
        parts.append(f'<line class="grid" x1="{left}" y1="{y}" x2="{right}" y2="{y}"/>')
        parts.append(f'<text x="{left - 12}" y="{y}" dominant-baseline="middle" text-anchor="end">{lower + (upper - lower) * fraction:g}</text>')
    previous = None
    for day, *metrics in rows:
        value = metrics[column - 1]
        if value is None:
            previous = None
            continue
        x = left + (right - left) * (day - first).days / span
        y = bottom - (bottom - top) * (value - lower) / (upper - lower)
        if previous and (day - previous[0]).days == 1:
            parts.append(f'<line class="trend" x1="{previous[1]:.2f}" y1="{previous[2]:.2f}" x2="{x:.2f}" y2="{y:.2f}"/>')
        point_label = escape(f'{day} · {label}: {value:g}', quote=True)
        parts.append(f'<g class="type-point" tabindex="0" role="button" aria-label="{point_label}" data-type-value="{point_label}">'
                     f'<title>{point_label}</title>'
                     f'<circle class="type-point-dot" cx="{x:.2f}" cy="{y:.2f}" r="2.6"/></g>')
        previous = (day, x, y)
    parts.extend([f'<text x="{left}" y="252">{first}</text>',
                  f'<text x="{right}" y="252" text-anchor="end">{last}</text>', '</svg></figure>'])
    return "".join(parts)
