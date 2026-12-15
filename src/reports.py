import io
from datetime import datetime

import pandas as pd
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from src.anomaly_detection import analyze_measurements


MEASUREMENT_COLUMNS = [
    "Measurement ID", "Project ID", "Length (m)", "Width (m)",
    "Height (m)", "Items", "Calculated Volume (m³)",
    "Reported Volume (m³)", "Variance (m³)", "Risk Level",
    "Anomaly Method", "Anomaly Details", "Created At",
]

BILLING_COLUMNS = [
    "Billing ID", "Project ID", "Quantity (m³)", "Rate (₹)",
    "Billed Amount (₹)", "Expected Cost (₹)", "Discrepancy (₹)",
    "Discrepancy (%)", "Audit Status", "Created At",
]


def measurement_dataframe(measurements):
    """Turn database measurement rows into a report table."""
    records = []

    for m in measurements:
        # New columns were added at the end, so old row positions stay safe.
        records.append({
            "Measurement ID": m[0],
            "Project ID": m[1],
            "Length (m)": m[2],
            "Width (m)": m[3],
            "Height (m)": m[4],
            "Items": m[7] if len(m) > 7 else 1,
            "Calculated Volume (m³)": m[5],
            "Reported Volume (m³)": m[8] if len(m) > 8 else None,
            "Variance (m³)": m[9] if len(m) > 9 else None,
            "Created At": m[6],
            # Lowercase copies are used by anomaly detection.
            "length": m[2],
            "width": m[3],
            "height": m[4],
            "items": m[7] if len(m) > 7 else 1,
            "calculated_volume": m[5],
            "reported_volume": m[8] if len(m) > 8 else None,
        })

    analyzed = analyze_measurements(records)

    for record in analyzed:
        record["Risk Level"] = record["risk_level"]
        record["Anomaly Method"] = record["anomaly_method"]
        record["Anomaly Details"] = "; ".join(record["anomaly_reasons"])

    return pd.DataFrame(analyzed, columns=MEASUREMENT_COLUMNS)


def billing_dataframe(billing_records):
    """Turn database billing rows into a report table."""
    records = []

    for b in billing_records:
        expected = b[5] or 0
        discrepancy = b[6] or 0
        records.append({
            "Billing ID": b[0],
            "Project ID": b[1],
            "Quantity (m³)": b[2],
            "Rate (₹)": b[3],
            "Billed Amount (₹)": b[4],
            "Expected Cost (₹)": b[5],
            "Discrepancy (₹)": b[6],
            "Discrepancy (%)": (
                discrepancy / expected * 100 if expected else 0
            ),
            "Audit Status": b[7],
            "Created At": b[8],
        })

    return pd.DataFrame(records, columns=BILLING_COLUMNS)


def report_summary(project_id, project_name, measurement_df, billing_df):
    """Totals shown on screen and on the Excel summary sheet."""
    billed = pd.to_numeric(
        billing_df["Billed Amount (₹)"], errors="coerce"
    ).fillna(0).sum()
    expected = pd.to_numeric(
        billing_df["Expected Cost (₹)"], errors="coerce"
    ).fillna(0).sum()
    discrepancy = pd.to_numeric(
        billing_df["Discrepancy (₹)"], errors="coerce"
    ).fillna(0).sum()

    statuses = (
        billing_df["Audit Status"].fillna("").astype(str).str.lower()
    )
    overbilling = int(statuses.str.contains("overbilling").sum())
    underbilling = int(statuses.str.contains("underbilling").sum())
    verified = int(statuses.str.contains("verified").sum())

    if billing_df.empty:
        overall_status = "NO BILLING RECORDS"
    elif overbilling:
        overall_status = "OVERBILLING DETECTED"
    elif underbilling:
        overall_status = "UNDERBILLING DETECTED"
    elif verified == len(billing_df):
        overall_status = "VERIFIED"
    else:
        overall_status = "REVIEW REQUIRED"

    methods = []
    if not measurement_df.empty:
        methods = sorted(
            measurement_df["Anomaly Method"].dropna().unique().tolist()
        )

    return {
        "Project ID": project_id,
        "Project Name": project_name,
        "Total Measurements": len(measurement_df),
        "Total Billing Audits": len(billing_df),
        "Total Billed Amount": float(billed),
        "Total Expected Cost": float(expected),
        "Total Discrepancy": float(discrepancy),
        "Overbilling Cases": overbilling,
        "Underbilling Cases": underbilling,
        "Verified Cases": verified,
        "Overall Audit Status": overall_status,
        "Anomaly Method": ", ".join(methods) if methods else "No measurements",
    }


def generate_excel_report(project_id, project_name, measurements,
                          billing_records):
    """Create the three-sheet Excel report and return its bytes."""
    measurement_df = measurement_dataframe(measurements)
    billing_df = billing_dataframe(billing_records)
    summary = report_summary(
        project_id, project_name, measurement_df, billing_df
    )

    generated_date = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    summary_rows = [
        ("Project ID", summary["Project ID"]),
        ("Project Name", summary["Project Name"]),
        ("Report Generated On", generated_date),
        ("Total Measurements", summary["Total Measurements"]),
        ("Total Billing Audits", summary["Total Billing Audits"]),
        ("Total Billed Amount", summary["Total Billed Amount"]),
        ("Total Expected Cost", summary["Total Expected Cost"]),
        ("Total Discrepancy", summary["Total Discrepancy"]),
        ("Overbilling Cases", summary["Overbilling Cases"]),
        ("Underbilling Cases", summary["Underbilling Cases"]),
        ("Verified Cases", summary["Verified Cases"]),
        ("Overall Audit Status", summary["Overall Audit Status"]),
        ("Anomaly Method", summary["Anomaly Method"]),
    ]
    summary_df = pd.DataFrame(
        summary_rows, columns=["Project Details", "Information"]
    )

    output = io.BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        summary_df.to_excel(
            writer, sheet_name="Project Summary", startrow=3, index=False
        )
        measurement_df.to_excel(
            writer, sheet_name="Measurements", startrow=3, index=False
        )
        billing_df.to_excel(
            writer, sheet_name="Billing Audit", startrow=3, index=False
        )

        workbook = writer.book
        navy_fill = PatternFill(fill_type="solid", fgColor="17365D")
        light_fill = PatternFill(fill_type="solid", fgColor="D9EAF7")
        title_font = Font(bold=True, color="FFFFFF", size=16)
        header_font = Font(bold=True, color="FFFFFF", size=11)
        thin_border = Border(
            bottom=Side(style="thin", color="D9E2F3")
        )

        for worksheet in workbook.worksheets:
            last_column = max(worksheet.max_column, 1)
            last_row = max(worksheet.max_row, 4)
            last_letter = get_column_letter(last_column)

            worksheet.merge_cells(
                start_row=1, start_column=1,
                end_row=1, end_column=last_column,
            )
            title = worksheet.cell(row=1, column=1)
            title.value = "SITESURE AI"
            title.font = title_font
            title.fill = navy_fill
            title.alignment = Alignment(horizontal="center", vertical="center")
            worksheet.row_dimensions[1].height = 32

            worksheet.merge_cells(
                start_row=2, start_column=1,
                end_row=2, end_column=last_column,
            )
            subtitle = worksheet.cell(row=2, column=1)
            subtitle.value = (
                f"Project: {project_name} | Generated: {generated_date}"
            )
            subtitle.alignment = Alignment(horizontal="center")

            for cell in worksheet[4]:
                cell.font = header_font
                cell.fill = navy_fill
                cell.alignment = Alignment(
                    horizontal="center", vertical="center"
                )
            worksheet.row_dimensions[4].height = 24

            for row in worksheet.iter_rows(min_row=5, max_row=last_row):
                for cell in row:
                    cell.border = thin_border
                    cell.alignment = Alignment(vertical="center")

            for column in worksheet.columns:
                letter = get_column_letter(column[0].column)
                longest = max(
                    [len(str(cell.value)) for cell in column if cell.value]
                    or [10]
                )
                worksheet.column_dimensions[letter].width = min(
                    longest + 4, 38
                )

            worksheet.freeze_panes = "A5"
            worksheet.auto_filter.ref = f"A4:{last_letter}{last_row}"

        summary_ws = workbook["Project Summary"]
        for row in range(5, summary_ws.max_row + 1):
            label_cell = summary_ws.cell(row=row, column=1)
            label_cell.font = Font(bold=True, color="17365D")
            label_cell.fill = light_fill

            if label_cell.value in [
                "Total Billed Amount",
                "Total Expected Cost",
                "Total Discrepancy",
            ]:
                summary_ws.cell(row=row, column=2).number_format = (
                    '₹#,##0.00'
                )

    output.seek(0)
    return output.getvalue()


def all_projects_dataframe(projects, performance):
    """One summary row per project, for the all-projects export."""
    performance_by_id = {row[0]: row for row in performance}
    records = []

    for project in projects:
        row = performance_by_id.get(project[0])
        budget = project[4] or 0
        billed = row[6] if row else 0
        records.append({
            "Project ID": f"PROJ-{project[0]:03d}",
            "Project Name": project[1],
            "Location": project[2],
            "Contractor": project[3],
            "Budget (₹)": budget,
            "Measurements": row[3] if row else 0,
            "Measured Volume (m³)": row[4] if row else 0,
            "Billing Records": row[5] if row else 0,
            "Billed Amount (₹)": billed,
            "Expected Cost (₹)": row[7] if row else 0,
            "Net Discrepancy (₹)": row[8] if row else 0,
            "Budget Used (%)": (
                billed / budget * 100 if budget else 0
            ),
            "Created At": project[5],
        })

    return pd.DataFrame(records)


def generate_all_projects_excel(projects, performance):
    """Excel workbook with one summary sheet for every project."""
    summary_df = all_projects_dataframe(projects, performance)
    output = io.BytesIO()

    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        summary_df.to_excel(
            writer, sheet_name="All Projects Summary", index=False
        )
        worksheet = writer.book["All Projects Summary"]
        header_font = Font(bold=True, color="FFFFFF", size=11)
        header_fill = PatternFill(fill_type="solid", fgColor="0F766E")
        for cell in worksheet[1]:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(
                horizontal="center", vertical="center"
            )
        worksheet.row_dimensions[1].height = 26
        worksheet.freeze_panes = "A2"
        for column in worksheet.columns:
            letter = get_column_letter(column[0].column)
            longest = max(
                [len(str(cell.value)) for cell in column if cell.value]
                or [10]
            )
            worksheet.column_dimensions[letter].width = min(
                longest + 4, 38
            )

    output.seek(0)
    return output.getvalue()
