#!/usr/bin/env python3
"""Create a job application tracker spreadsheet.

Usage:
    python create_job_tracker.py output.xlsx [--no-sample] [--companies "Google,McKinsey"]

This script creates a professional job application tracker with:
- Styled headers with LBS colors
- Status dropdown with conditional formatting
- Frozen header row
- Optional sample data
"""

import argparse
import json
from datetime import datetime
from pathlib import Path

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.datavalidation import DataValidation


def create_job_tracker(
    output_path: str,
    include_sample: bool = True,
    companies: list = None,
    custom_statuses: list = None
) -> dict:
    """Create a job application tracker.

    Args:
        output_path: Where to save the Excel file
        include_sample: Whether to add example rows
        companies: Optional list of companies to pre-filter for
        custom_statuses: Optional custom status values

    Returns:
        dict with success status and file info
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Job Applications"

    # LBS-inspired styles
    header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True, size=11)
    header_align = Alignment(horizontal="center", vertical="center")
    alt_fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")
    thin_border = Border(
        left=Side(style='thin'), right=Side(style='thin'),
        top=Side(style='thin'), bottom=Side(style='thin')
    )

    # Headers
    headers = [
        "Company", "Role", "Location", "Status", "Applied Date",
        "Contact", "Next Step", "Notes", "URL"
    ]

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_align
        cell.border = thin_border

    # Sample data
    if include_sample:
        sample_data = [
            ["Google", "Product Manager", "London", "Applied", "2025-01-15",
             "recruiter@google.com", "Wait for response", "", "careers.google.com"],
            ["McKinsey", "Associate", "London", "Interview", "2025-01-10",
             "john.smith@mckinsey.com", "Case prep", "First round scheduled", "mckinsey.com/careers"],
            ["Amazon", "Senior PM", "London", "Screening", "2025-01-12",
             "", "Phone screen", "Scheduled for Jan 20", "amazon.jobs"],
        ]

        # Filter by companies if specified
        if companies:
            sample_data = [row for row in sample_data if row[0] in companies]

        for row_idx, row_data in enumerate(sample_data, 2):
            for col_idx, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                cell.border = thin_border
                if row_idx % 2 == 0:
                    cell.fill = alt_fill

    # Data validation for Status
    statuses = custom_statuses or ["Applied", "Screening", "Interview", "Offer", "Rejected", "Withdrawn"]
    status_validation = DataValidation(
        type="list",
        formula1=f'"{",".join(statuses)}"',
        allow_blank=True
    )
    ws.add_data_validation(status_validation)
    status_validation.add('D2:D100')

    # Conditional formatting for status
    ws.conditional_formatting.add('D2:D100',
        CellIsRule(operator='equal', formula=['"Interview"'],
                   fill=PatternFill(start_color="FFE699", end_color="FFE699", fill_type="solid")))
    ws.conditional_formatting.add('D2:D100',
        CellIsRule(operator='equal', formula=['"Offer"'],
                   fill=PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")))
    ws.conditional_formatting.add('D2:D100',
        CellIsRule(operator='equal', formula=['"Rejected"'],
                   fill=PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")))

    # Freeze header row
    ws.freeze_panes = "A2"

    # Column widths
    column_widths = [15, 20, 12, 12, 12, 25, 20, 30, 30]
    for col, width in enumerate(column_widths, 1):
        ws.column_dimensions[get_column_letter(col)].width = width

    wb.save(output_path)

    return {
        "success": True,
        "file_path": output_path,
        "filename": Path(output_path).name,
        "rows": len(sample_data) if include_sample else 0
    }


def main():
    parser = argparse.ArgumentParser(description="Create a job application tracker")
    parser.add_argument("output", help="Output file path (.xlsx)")
    parser.add_argument("--no-sample", action="store_true", help="Don't include sample data")
    parser.add_argument("--companies", help="Comma-separated list of companies to include")
    parser.add_argument("--statuses", help="Comma-separated custom status values")

    args = parser.parse_args()

    companies = args.companies.split(",") if args.companies else None
    statuses = args.statuses.split(",") if args.statuses else None

    result = create_job_tracker(
        args.output,
        include_sample=not args.no_sample,
        companies=companies,
        custom_statuses=statuses
    )

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
