"""
Audit helpers for SiteSure AI.

These are small, readable calculations used by the Home,
Dashboard, Projects and Reports pages:

* project health score and budget alerts
* audit insights (largest discrepancy, overbilling rate, ...)
* contractor summary
* data-quality checker and duplicate finder
* recent activity and history search

They work on the plain rows returned by database/db.py, so they
are easy to test without opening Streamlit.
"""

from collections import Counter


def budget_used_percent(billed_amount, budget):
    """How much of the budget has been billed, as a percentage."""
    if not budget or budget <= 0:
        return 0.0
    return float(billed_amount or 0) / float(budget) * 100


def project_health(budget, billed_amount, expected_cost,
                   billing_records, measurements, flagged=0):
    """
    Simple health score out of 100 for one project.

    Points are removed for budget pressure, overbilling and
    flagged measurements. The reasons list explains the score
    in plain words, so the number is never a mystery.
    """
    if billing_records == 0 and measurements == 0:
        return {
            "score": None,
            "status": "No data yet",
            "reasons": ["No measurements or billing records yet."],
        }

    score = 100
    reasons = []
    used = budget_used_percent(billed_amount, budget)

    if used >= 100:
        score -= 35
        reasons.append(f"Billed amount is {used:.0f}% of the budget.")
    elif used >= 85:
        score -= 20
        reasons.append(f"Budget is {used:.0f}% used — close to the limit.")
    elif used >= 60:
        score -= 8
        reasons.append(f"Budget is {used:.0f}% used.")

    if expected_cost and expected_cost > 0:
        over_percent = (
            (billed_amount - expected_cost) / expected_cost * 100
        )
        if over_percent >= 10:
            score -= 30
            reasons.append(
                f"Billed {over_percent:.1f}% more than expected cost."
            )
        elif over_percent >= 3:
            score -= 15
            reasons.append(
                f"Billed {over_percent:.1f}% more than expected cost."
            )
        elif over_percent > 0.1:
            score -= 5
            reasons.append("Small overbilling difference found.")

    if billing_records == 0:
        score -= 10
        reasons.append("No billing audit has been done yet.")

    if flagged:
        score -= min(flagged * 8, 24)
        reasons.append(f"{flagged} measurement(s) need a manual check.")

    score = max(score, 0)

    if score >= 80:
        status = "Healthy"
    elif score >= 55:
        status = "Watch"
    else:
        status = "At Risk"

    if not reasons:
        reasons.append("Billing and budget look under control.")

    return {"score": score, "status": status, "reasons": reasons}


def audit_insights(performance, billing_records, flagged_count=0,
                   anomaly_method=""):
    """
    Headline insights for the Dashboard.

    performance rows come from get_project_performance();
    billing_records rows come from get_all_billing_records().
    """
    total_bills = len(billing_records)
    overbilling = [
        record for record in billing_records if (record[7] or 0) >= 0.01
    ]
    largest = None
    if billing_records:
        largest = max(
            billing_records, key=lambda record: abs(record[7] or 0)
        )

    budget_risk = None
    for row in performance:
        used = budget_used_percent(row[6], row[2])
        if budget_risk is None or used > budget_risk["budget_used"]:
            budget_risk = {
                "project": row[1],
                "budget_used": used,
                "billed_amount": row[6],
                "budget": row[2],
            }

    return {
        "total_bills": total_bills,
        "overbilling_cases": len(overbilling),
        "overbilling_rate": (
            len(overbilling) / total_bills * 100 if total_bills else 0.0
        ),
        "largest_discrepancy": (
            {
                "project": largest[2] or "Unknown Project",
                "amount": largest[7],
                "status": largest[8],
            }
            if largest else None
        ),
        "budget_risk": budget_risk,
        "flagged_measurements": flagged_count,
        "anomaly_method": anomaly_method,
    }


def contractor_summary(projects, billing_records):
    """Billing totals grouped by contractor name."""
    contractor_by_project = {project[0]: project[3] for project in projects}
    summary = {}

    for project in projects:
        summary.setdefault(project[3], {
            "contractor": project[3],
            "projects": 0,
            "bills": 0,
            "billed_amount": 0.0,
            "expected_cost": 0.0,
            "discrepancy": 0.0,
            "overbilling_cases": 0,
        })["projects"] += 1

    for record in billing_records:
        contractor = contractor_by_project.get(record[1], "Unknown")
        row = summary.setdefault(contractor, {
            "contractor": contractor,
            "projects": 0,
            "bills": 0,
            "billed_amount": 0.0,
            "expected_cost": 0.0,
            "discrepancy": 0.0,
            "overbilling_cases": 0,
        })
        row["bills"] += 1
        row["billed_amount"] += record[5] or 0
        row["expected_cost"] += record[6] or 0
        row["discrepancy"] += record[7] or 0
        if (record[7] or 0) >= 0.01:
            row["overbilling_cases"] += 1

    return sorted(
        summary.values(),
        key=lambda row: row["discrepancy"],
        reverse=True,
    )


def find_duplicates(rows, key_indexes):
    """Count exact duplicate rows using the given column indexes."""
    keys = [
        tuple(row[index] for index in key_indexes) for row in rows
    ]
    return sum(count - 1 for count in Counter(keys).values() if count > 1)


def data_quality(measurements, billing_records, flagged_count=0):
    """
    Data-quality checks for one project's records.

    measurements rows come from get_measurements() and
    billing_records rows come from get_billing_records().
    """
    invalid_measurements = sum(
        1 for m in measurements
        if not m[2] or not m[3] or not m[4] or not m[5]
        or m[2] <= 0 or m[3] <= 0 or m[4] <= 0 or m[5] <= 0
    )
    missing_reported = sum(
        1 for m in measurements if len(m) <= 8 or m[8] is None
    )
    duplicate_measurements = find_duplicates(
        measurements, [2, 3, 4, 7]
    )
    duplicate_billing = find_duplicates(billing_records, [2, 3, 4])
    zero_billing = sum(
        1 for b in billing_records
        if not b[2] or not b[3] or not b[4]
        or b[2] <= 0 or b[3] <= 0 or b[4] <= 0
    )
    overbilling = sum(
        1 for b in billing_records if (b[6] or 0) >= 0.01
    )

    issues = []
    if invalid_measurements:
        issues.append(
            f"{invalid_measurements} measurement(s) have missing, "
            "zero or invalid dimensions/volume."
        )
    if duplicate_measurements:
        issues.append(
            f"{duplicate_measurements} duplicate measurement record(s)."
        )
    if duplicate_billing:
        issues.append(f"{duplicate_billing} duplicate billing record(s).")
    if zero_billing:
        issues.append(
            f"{zero_billing} billing record(s) have zero or invalid values."
        )
    if overbilling:
        issues.append(f"{overbilling} overbilling case(s) to review.")
    if flagged_count:
        issues.append(
            f"{flagged_count} measurement(s) flagged by anomaly check."
        )
    if missing_reported and measurements:
        issues.append(
            f"{missing_reported} measurement(s) have no reported volume, "
            "so variance cannot be checked."
        )
    if not issues:
        issues.append("No data-quality problems found. Good work!")

    return {
        "invalid_measurements": invalid_measurements,
        "missing_reported_volume": missing_reported,
        "duplicate_measurements": duplicate_measurements,
        "duplicate_billing": duplicate_billing,
        "zero_billing": zero_billing,
        "overbilling_cases": overbilling,
        "flagged_measurements": flagged_count,
        "issues": issues,
    }


def recent_activity(measurements, billing_records, limit=8):
    """
    Latest measurement and billing activity together.

    measurements rows come from get_all_measurements() and
    billing_records rows come from get_all_billing_records().
    """
    activity = []

    for record in measurements:
        activity.append({
            "when": str(record[7] or ""),
            "type": "Measurement",
            "project": record[2] or "Unknown Project",
            "details": f"Volume {record[6]:,.2f} m³",
        })

    for record in billing_records:
        activity.append({
            "when": str(record[9] or ""),
            "type": "Billing audit",
            "project": record[2] or "Unknown Project",
            "details": (
                f"Billed ₹{record[5]:,.0f} · {record[8]}"
            ),
        })

    activity.sort(key=lambda item: item["when"], reverse=True)
    return activity[:limit]


def search_rows(rows, query):
    """Keep rows where any value contains the search text."""
    word = str(query or "").strip().lower()
    if not word:
        return list(rows)
    return [
        row for row in rows
        if any(word in str(value).lower() for value in row.values())
    ]
