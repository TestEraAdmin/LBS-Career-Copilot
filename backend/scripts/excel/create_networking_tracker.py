#!/usr/bin/env python3
"""Create a networking contact tracker spreadsheet.

Usage:
    python create_networking_tracker.py output.xlsx [--no-sample] [--industry consulting]

This script creates a professional networking tracker with:
- Contact details including LinkedIn
- Last contact date tracking
- Warmth score (1-5)
- Conditional formatting for follow-ups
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


def create_networking_tracker(
    output_path: str,
    include_sample: bool = True,
    industry: str = None
) -> dict:
    """Create a networking contact tracker.

    Args:
        output_path: Where to save the Excel file
        include_sample: Whether to add example rows
        industry: Optional industry filter (consulting, tech, ib)

    Returns:
        dict with success status and file info
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Networking Contacts"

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
        "Name", "Company", "Title", "Email", "LinkedIn",
        "How We Met", "Last Contact", "Next Action", "Warmth (1-5)", "Notes"
    ]

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_align
        cell.border = thin_border

    # Sample data by industry
    if include_sample:
        consulting_data = [
            ["Sarah Chen", "McKinsey", "Engagement Manager", "sarah.chen@mckinsey.com",
             "linkedin.com/in/sarahchen", "LBS Alumni Event", "2025-01-10",
             "Schedule coffee chat", "4", "Very helpful, mentioned openings"],
            ["John Smith", "BCG", "Principal", "jsmith@bcg.com",
             "linkedin.com/in/johnsmith", "Cold outreach", "2025-01-05",
             "Send thank you", "3", "Responded quickly"],
            ["Emily Wong", "Bain", "Senior Associate", "ewong@bain.com",
             "linkedin.com/in/emilywong", "LBS Career Fair", "2025-01-08",
             "Follow up on referral", "5", "Offered to refer me"],
        ]

        tech_data = [
            ["Michael Lee", "Google", "Product Manager", "mlee@google.com",
             "linkedin.com/in/michaellee", "LBS Tech Club", "2025-01-12",
             "Send portfolio", "4", "Interested in my background"],
            ["Anna Garcia", "Meta", "Engineering Manager", "agarcia@meta.com",
             "linkedin.com/in/annagarcia", "LinkedIn", "2025-01-08",
             "Follow up on roles", "3", "Shared interview tips"],
        ]

        ib_data = [
            ["David Kim", "Goldman Sachs", "VP", "dkim@gs.com",
             "linkedin.com/in/davidkim", "LBS Finance Club", "2025-01-10",
             "Coffee chat scheduled", "5", "Offered to review resume"],
            ["Rachel Brown", "Morgan Stanley", "Associate", "rbrown@ms.com",
             "linkedin.com/in/rachelbrown", "Cold email", "2025-01-06",
             "Send thank you", "3", "Helpful on technicals"],
        ]

        if industry == "consulting":
            sample_data = consulting_data
        elif industry == "tech":
            sample_data = tech_data
        elif industry == "ib":
            sample_data = ib_data
        else:
            sample_data = consulting_data  # Default to consulting

        for row_idx, row_data in enumerate(sample_data, 2):
            for col_idx, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                cell.border = thin_border
                if row_idx % 2 == 0:
                    cell.fill = alt_fill

    # Data validation for Warmth score
    warmth_validation = DataValidation(
        type="list",
        formula1='"1,2,3,4,5"',
        allow_blank=True
    )
    ws.add_data_validation(warmth_validation)
    warmth_validation.add('I2:I100')

    # Freeze header row
    ws.freeze_panes = "A2"

    # Column widths
    column_widths = [15, 15, 20, 25, 25, 15, 12, 20, 10, 35]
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
    parser = argparse.ArgumentParser(description="Create a networking contact tracker")
    parser.add_argument("output", help="Output file path (.xlsx)")
    parser.add_argument("--no-sample", action="store_true", help="Don't include sample data")
    parser.add_argument("--industry", choices=["consulting", "tech", "ib"],
                        help="Industry for sample data")

    args = parser.parse_args()

    result = create_networking_tracker(
        args.output,
        include_sample=not args.no_sample,
        industry=args.industry
    )

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
