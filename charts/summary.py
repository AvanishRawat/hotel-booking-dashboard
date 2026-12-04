"""Closing summary: what the four charts mean for revenue managers.

Every number is calculated from the loaded file, so the summary changes when
a different file is uploaded or the hotel / year filters change.
"""
from charts.chart4 import MAX_DAYS, days_before_arrival

MIN_BOOKINGS = 100   # ignore tiny groups so one odd group can't lead a finding


def _rate_by(df, column):
    """Cancellation rate per group, keeping groups with enough bookings."""
    groups = df.groupby(column, observed=True)["is_canceled"].agg(["mean", "size"])
    return groups[groups["size"] >= MIN_BOOKINGS]["mean"].sort_values()


def key_findings(df):
    """List of (takeaway, decision) pairs, one per chart."""
    findings = []
    overall = df["is_canceled"].mean()

    # Chart 1: which deposit type cancels most
    deposits = _rate_by(df, "deposit_type")
    if len(deposits) > 1:
        findings.append((
            f"{deposits.index[-1]} bookings cancel {deposits.iloc[-1]:.0%} of "
            f"the time, against {overall:.0%} overall (Chart 1).",
            "Watch this deposit type closely: a deposit alone does not stop "
            "these guests from canceling, so plan overbooking cover for them."))

    # Chart 2: short-notice vs. far-ahead bookings
    short = df.loc[df["lead_time"] <= 30, "is_canceled"]
    long = df.loc[df["lead_time"] > 180, "is_canceled"]
    if len(short) >= MIN_BOOKINGS and len(long) >= MIN_BOOKINGS:
        findings.append((
            f"Bookings made 6+ months ahead cancel {long.mean():.0%} of the "
            f"time; bookings made within a month cancel {short.mean():.0%} "
            "(Chart 2).",
            "Overbook more for dates that fill up far in advance, and consider "
            "deposits for long-lead bookings."))

    # Chart 3: which hotel cancels more
    hotels = _rate_by(df, "hotel")
    if len(hotels) > 1:
        findings.append((
            f"{hotels.index[-1]} cancels {hotels.iloc[-1]:.0%} of bookings vs. "
            f"{hotels.iloc[0]:.0%} at {hotels.index[0]} (Chart 3).",
            f"Set a larger overbooking buffer at {hotels.index[-1]}, and check "
            "the monthly trend before each season."))

    # Chart 4: which segment cancels earliest and latest
    canceled = days_before_arrival(df)
    canceled = canceled[canceled["days"].between(0, MAX_DAYS)]   # as in Chart 4
    medians = (canceled.groupby("market_segment", observed=True)["days"]
               .agg(["median", "size"]))
    medians = medians[medians["size"] >= MIN_BOOKINGS]["median"].sort_values()
    if len(medians) > 1:
        findings.append((
            f"The {medians.index[-1]} segment cancels a median of "
            f"{medians.iloc[-1]:.0f} days before arrival; the "
            f"{medians.index[0]} segment only {medians.iloc[0]:.0f} days "
            "before (Chart 4).",
            f"Rooms freed by {medians.index[-1]} cancellations can usually be "
            f"resold; {medians.index[0]} cancellations come too late, so cover "
            "them with overbooking."))

    return findings
