#!/usr/bin/env python3
"""Create a case interview prep tracker spreadsheet.

Usage:
    python create_case_prep_tracker.py output.xlsx [--no-sample] [--firm McKinsey]

This script creates a professional case prep tracker with:
- Case type and firm style dropdowns
- Performance scoring (1-10)
- Time tracking
- Key takeaways and improvement areas
"""

import argparse
import json
from datetime import datetime
from pathlib import Path

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.formatting.rule import ColorScaleRule
from openpyxl.worksheet.datavalidation import DataValidation


def create_case_prep_tracker(
    output_path: str,
    include_sample: bool = True,
    firm: str = None
) -> dict:
    """Create a case interview prep tracker.

    Args:
        output_path: Where to save the Excel file
        include_sample: Whether to add example rows
        firm: Optional firm filter (McKinsey, BCG, Bain)

    Returns:
        dict with success status and file info
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Case Prep Log"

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
        "Date", "Case Type", "Company Style", "Partner/Source",
        "Performance (1-10)", "Time (mins)", "Key Takeaways", "Areas to Improve"
    ]

    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_align
        cell.border = thin_border

    # Sample data
    if include_sample:
        all_data = [
            ["2025-01-15", "Market Entry", "McKinsey", "Case in Point Book",
             "7", "35", "Good structure, clear hypothesis", "Speed up math"],
            ["2025-01-14", "Profitability", "BCG", "PrepLounge Partner",
             "8", "30", "Quick mental math, good synthesis", "More creative solutions"],
            ["2025-01-12", "M&A", "Bain", "LBS Case Club",
             "6", "40", "Solid framework", "Went over time, be more concise"],
            ["2025-01-10", "Pricing", "McKinsey", "Peer Practice",
             "7", "32", "Good segmentation approach", "Consider more pricing levers"],
            ["2025-01-08", "Operations", "BCG", "Victor Cheng Videos",
             "5", "45", "Identified key bottleneck", "Need faster math, structure"],
        ]

        # Filter by firm if specified
        if firm:
            sample_data = [row for row in all_data if row[2] == firm]
        else:
            sample_data = all_data[:3]  # Default to first 3

        for row_idx, row_data in enumerate(sample_data, 2):
            for col_idx, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                cell.border = thin_border
                if row_idx % 2 == 0:
                    cell.fill = alt_fill

    # Data validation for Case Type
    case_types = ["Market Entry", "Profitability", "M&A", "Pricing", "Operations", "Growth Strategy"]
    case_validation = DataValidation(
        type="list",
        formula1=f'"{",".join(case_types)}"',
        allow_blank=True
    )
    ws.add_data_validation(case_validation)
    case_validation.add('B2:B100')

    # Data validation for Company Style
    firms = ["McKinsey", "BCG", "Bain", "Deloitte", "Other"]
    firm_validation = DataValidation(
        type="list",
        formula1=f'"{",".join(firms)}"',
        allow_blank=True
    )
    ws.add_data_validation(firm_validation)
    firm_validation.add('C2:C100')

    # Color scale for Performance column (red to yellow to green)
    ws.conditional_formatting.add('E2:E100',
        ColorScaleRule(
            start_type='num', start_value=1, start_color='FFC7CE',
            mid_type='num', mid_value=5, mid_color='FFE699',
            end_type='num', end_value=10, end_color='C6EFCE'
        ))

    # Freeze header row
    ws.freeze_panes = "A2"

    # Column widths
    column_widths = [12, 15, 15, 20, 15, 12, 35, 35]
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
    parser = argparse.ArgumentParser(description="Create a case interview prep tracker")
    parser.add_argument("output", help="Output file path (.xlsx)")
    parser.add_argument("--no-sample", action="store_true", help="Don't include sample data")
    parser.add_argument("--firm", choices=["McKinsey", "BCG", "Bain"],
                        help="Firm style for sample data")

    args = parser.parse_args()

    result = create_case_prep_tracker(
        args.output,
        include_sample=not args.no_sample,
        firm=args.firm
    )

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
