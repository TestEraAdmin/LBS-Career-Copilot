#!/usr/bin/env python3
"""Validate Excel files for formula errors.

Usage:
    python validate_formulas.py file.xlsx

Following Anthropic's xlsx skill best practice:
"Every Excel model MUST be delivered with ZERO formula errors"
"""

import argparse
import json
import sys

import openpyxl

# Excel formula errors to check for
EXCEL_ERRORS = ["#VALUE!", "#DIV/0!", "#REF!", "#NAME?", "#NULL!", "#NUM!", "#N/A"]


def validate_formulas(file_path: str) -> dict:
    """Validate an Excel file for formula errors.

    Args:
        file_path: Path to the Excel file to validate

    Returns:
        {
            "status": "clean" | "errors_found",
            "total_errors": int,
            "errors": {"#REF!": ["Sheet1!A1", ...], ...},
            "total_formulas": int
        }
    """
    try:
        wb = openpyxl.load_workbook(file_path, data_only=False)
        errors = {}
        total_formulas = 0

        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            for row in ws.iter_rows():
                for cell in row:
                    # Count formulas
                    if cell.value and isinstance(cell.value, str) and cell.value.startswith("="):
                        total_formulas += 1

                    # Check for error values
                    cell_str = str(cell.value) if cell.value else ""
                    for error_type in EXCEL_ERRORS:
                        if error_type in cell_str:
                            if error_type not in errors:
                                errors[error_type] = []
                            # Limit to first 20 occurrences per error type
                            if len(errors[error_type]) < 20:
                                errors[error_type].append(f"{sheet_name}!{cell.coordinate}")

        wb.close()

        total_errors = sum(len(cells) for cells in errors.values())

        return {
            "status": "clean" if total_errors == 0 else "errors_found",
            "total_errors": total_errors,
            "errors": errors,
            "total_formulas": total_formulas
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "total_errors": 0,
            "errors": {},
            "total_formulas": 0
        }


def main():
    parser = argparse.ArgumentParser(description="Validate Excel formulas for errors")
    parser.add_argument("file", help="Excel file to validate (.xlsx)")

    args = parser.parse_args()

    result = validate_formulas(args.file)
    print(json.dumps(result, indent=2))

    # Exit with error code if errors found
    if result["status"] == "errors_found":
        sys.exit(1)
    elif result["status"] == "error":
        sys.exit(2)


if __name__ == "__main__":
    main()
