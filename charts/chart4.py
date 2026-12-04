"""Chart 4: how long before arrival do guests cancel? ("Cancellation Countdown")

Python prepares the numbers; the chart itself is drawn in the browser by the
custom D3 component in custom_component/cancellation_countdown.

One row per group of the Chart 1 category (market segment, deposit type, ...).
Each row's curve shows when that group's cancellations happened, counting down
from a year before arrival to arrival day (0): the share of the group's
cancellations in each 14-day window. Rows are sorted from the group that
cancels earliest (highest median) to the one that cancels latest.
"""
import pandas as pd

from charts.chart1 import group_name

STEP = 14           # days per window
MAX_DAYS = 364      # cancellations more than a year ahead are left out
MIN_CANCELED = 100  # hide groups with too few cancellations to show a shape


def days_before_arrival(df):
    """Days between the cancellation and the arrival date, for canceled
    bookings only (reservation_status_date is the day the booking was
    canceled)."""
    canceled = df[df["reservation_status"] == "Canceled"]
    canceled_on = pd.to_datetime(canceled["reservation_status_date"].astype(str))
    return canceled.assign(days=(canceled["arrival_date"] - canceled_on).dt.days)


def make_chart4(df, category):
    """Data for the CancellationCountdown component: a title and one row per
    group, each with its 14-day windows."""
    canceled = days_before_arrival(df)
    too_early = int((canceled["days"] > MAX_DAYS).sum())
    canceled = canceled[canceled["days"].between(0, MAX_DAYS)]

    rows = []
    for value, group in canceled.groupby(category, observed=True):
        if len(group) < MIN_CANCELED:
            continue
        window = (group["days"] // STEP * STEP).value_counts()
        bins = [{"start": int(start), "end": int(start + STEP - 1),
                 "count": int(window.get(start, 0)),
                 "share": float(window.get(start, 0) / len(group))}
                for start in range(0, MAX_DAYS + 1, STEP)]
        rows.append({"value": str(value),
                     "name": group_name(category, str(value)),
                     "median": float(group["days"].median()),
                     "canceled": len(group),
                     "bins": bins})
    rows.sort(key=lambda row: row["median"], reverse=True)

    return {"title": takeaway(rows), "rows": rows, "maxDays": MAX_DAYS,
            "note": (f"{too_early:,} cancellations made more than a year "
                     "ahead are not shown." if too_early else "")}


def takeaway(rows):
    """Title naming the group that cancels earliest and the latest one(s)."""
    if not rows:
        return "Too few cancellations to compare"
    if len(rows) == 1:
        return (f"{rows[0]['name']} cancels a median of "
                f"{rows[0]['median']:.0f} days before arrival")
    early = rows[0]
    late = [row["name"] for row in rows[-2:] if row["median"] <= 21]
    if early["median"] >= 60 and late:
        return (f"{early['name']} cancel months ahead; "
                f"{' and '.join(reversed(late))} cancel in the final weeks")
    return (f"{early['name']} cancel earliest (median {early['median']:.0f} "
            f"days ahead); {rows[-1]['name']} cancel latest "
            f"({rows[-1]['median']:.0f} days)")
