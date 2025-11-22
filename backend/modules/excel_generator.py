"""Excel Generator Module - Executes Python code to create Excel files."""

import os
import re
import uuid
import tempfile
from pathlib import Path
from datetime import datetime

# Ensure openpyxl is available
try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.formatting.rule import CellIsRule, FormulaRule, ColorScaleRule
    from openpyxl.worksheet.datavalidation import DataValidation
except ImportError:
    openpyxl = None


class ExcelGenerator:
    """Generates Excel files from Python code or templates."""

    # Excel formula errors to check for
    EXCEL_ERRORS = ["#VALUE!", "#DIV/0!", "#REF!", "#NAME?", "#NULL!", "#NUM!", "#N/A"]

    def __init__(self, output_dir: str = None):
        """Initialize with output directory."""
        if output_dir:
            self.output_dir = Path(output_dir)
        else:
            self.output_dir = Path(__file__).parent.parent / "outputs" / "excel"

        self.output_dir.mkdir(parents=True, exist_ok=True)

    def validate_formulas(self, file_path: str) -> dict:
        """Validate an Excel file for formula errors.

        Following Anthropic's xlsx skill best practice:
        "Every Excel model MUST be delivered with ZERO formula errors"

        Args:
            file_path: Path to the Excel file to validate

        Returns:
            {
                "status": "clean" | "errors_found",
                "total_errors": int,
                "errors": {"#REF!": ["Sheet1!A1", "Sheet1!B2"], ...},
                "total_formulas": int
            }
        """
        if not openpyxl:
            return {"status": "error", "message": "openpyxl not available"}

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
                        for error_type in self.EXCEL_ERRORS:
                            if error_type in cell_str:
                                if error_type not in errors:
                                    errors[error_type] = []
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

    def execute_code(self, code: str, filename: str = None) -> dict:
        """Execute Python code to generate an Excel file.

        Args:
            code: Python code that creates an Excel file
            filename: Optional filename (without extension)

        Returns:
            dict with file_path, filename, and success status
        """
        if not filename:
            filename = f"tracker_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        output_path = self.output_dir / f"{filename}.xlsx"

        # Create a safe execution environment
        safe_globals = {
            'openpyxl': openpyxl,
            'Font': Font,
            'PatternFill': PatternFill,
            'Alignment': Alignment,
            'Border': Border,
            'Side': Side,
            'get_column_letter': get_column_letter,
            'CellIsRule': CellIsRule,
            'FormulaRule': FormulaRule,
            'ColorScaleRule': ColorScaleRule,
            'DataValidation': DataValidation,
            'datetime': datetime,
            'output_path': str(output_path),
        }

        # Import additional modules that might be needed
        import datetime as dt
        from datetime import timedelta
        safe_globals['dt'] = dt
        safe_globals['timedelta'] = timedelta

        try:
            # Modify code to use our output_path
            modified_code = self._inject_output_path(code, str(output_path))

            # Execute the code
            exec(modified_code, safe_globals)

            # Verify file was created
            if output_path.exists():
                # Validate formulas
                validation = self.validate_formulas(str(output_path))

                return {
                    "success": True,
                    "file_path": str(output_path),
                    "filename": f"{filename}.xlsx",
                    "size": output_path.stat().st_size,
                    "url": f"/files/excel/{filename}.xlsx",
                    "validation": validation
                }
            else:
                return {
                    "success": False,
                    "error": "File was not created"
                }

        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }

    def _inject_output_path(self, code: str, output_path: str) -> str:
        """Inject the correct output path into the code."""
        # Replace common patterns for output path
        patterns = [
            (r'"/path/to/output\.xlsx"', f'"{output_path}"'),
            (r"'/path/to/output\.xlsx'", f'"{output_path}"'),
            (r'output_path\s*=\s*["\'][^"\']+["\']', f'output_path = "{output_path}"'),
        ]

        modified = code
        for pattern, replacement in patterns:
            modified = re.sub(pattern, replacement, modified)

        # If no path found, append call with our path
        if output_path not in modified:
            # Look for function definition and add call
            func_match = re.search(r'def\s+(\w+)\s*\([^)]*\):', modified)
            if func_match:
                func_name = func_match.group(1)
                # Check if function is already called
                if f'{func_name}(' not in modified.split('def')[0]:
                    modified += f'\n\n# Auto-execute\n{func_name}("{output_path}")'

        return modified

    def create_job_tracker(self, data: list = None) -> dict:
        """Create a job application tracker with optional data."""
        filename = f"job_tracker_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        output_path = self.output_dir / f"{filename}.xlsx"

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Job Applications"

        # Styles
        header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True, size=11)
        header_align = Alignment(horizontal="center", vertical="center")
        thin_border = Border(
            left=Side(style='thin'), right=Side(style='thin'),
            top=Side(style='thin'), bottom=Side(style='thin')
        )

        # Headers
        headers = ["Company", "Role", "Location", "Status", "Applied Date",
                   "Contact", "Next Step", "Notes", "URL"]

        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = header_align
            cell.border = thin_border

        # Sample data if none provided
        if not data:
            data = [
                ["Google", "Product Manager", "London", "Applied", "2025-01-15",
                 "recruiter@google.com", "Wait for response", "", "careers.google.com"],
                ["McKinsey", "Associate", "London", "Interview", "2025-01-10",
                 "john.smith@mckinsey.com", "Case prep", "First round scheduled", "mckinsey.com/careers"],
                ["Amazon", "Senior PM", "London", "Screening", "2025-01-12",
                 "", "Phone screen", "Scheduled for Jan 20", "amazon.jobs"],
            ]

        # Add data
        for row_idx, row_data in enumerate(data, 2):
            for col_idx, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                cell.border = thin_border
                if row_idx % 2 == 0:
                    cell.fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")

        # Add data validation for Status
        status_validation = DataValidation(
            type="list",
            formula1='"Applied,Screening,Interview,Offer,Rejected,Withdrawn"',
            allow_blank=True
        )
        ws.add_data_validation(status_validation)
        status_validation.add(f'D2:D100')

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

        # Auto-fit columns
        column_widths = [15, 20, 12, 12, 12, 25, 20, 30, 30]
        for col, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(col)].width = width

        wb.save(output_path)

        # Validate formulas
        validation = self.validate_formulas(str(output_path))

        return {
            "success": True,
            "file_path": str(output_path),
            "filename": f"{filename}.xlsx",
            "size": output_path.stat().st_size,
            "url": f"/files/excel/{filename}.xlsx",
            "validation": validation
        }

    def create_networking_tracker(self, data: list = None) -> dict:
        """Create a networking contact tracker."""
        filename = f"networking_tracker_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        output_path = self.output_dir / f"{filename}.xlsx"

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Networking Contacts"

        # Styles
        header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True, size=11)
        thin_border = Border(
            left=Side(style='thin'), right=Side(style='thin'),
            top=Side(style='thin'), bottom=Side(style='thin')
        )

        # Headers
        headers = ["Name", "Company", "Title", "Email", "LinkedIn",
                   "How We Met", "Last Contact", "Next Action", "Warmth (1-5)", "Notes"]

        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = thin_border

        # Sample data
        if not data:
            data = [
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

        # Add data
        for row_idx, row_data in enumerate(data, 2):
            for col_idx, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                cell.border = thin_border
                if row_idx % 2 == 0:
                    cell.fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")

        # Freeze header
        ws.freeze_panes = "A2"

        # Column widths
        column_widths = [15, 15, 20, 25, 25, 15, 12, 20, 10, 35]
        for col, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(col)].width = width

        wb.save(output_path)

        # Validate formulas
        validation = self.validate_formulas(str(output_path))

        return {
            "success": True,
            "file_path": str(output_path),
            "filename": f"{filename}.xlsx",
            "size": output_path.stat().st_size,
            "url": f"/files/excel/{filename}.xlsx",
            "validation": validation
        }

    def create_case_prep_tracker(self, data: list = None) -> dict:
        """Create a case interview prep tracker."""
        filename = f"case_prep_tracker_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        output_path = self.output_dir / f"{filename}.xlsx"

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Case Prep Log"

        # Styles
        header_fill = PatternFill(start_color="1F4E79", end_color="1F4E79", fill_type="solid")
        header_font = Font(color="FFFFFF", bold=True, size=11)
        thin_border = Border(
            left=Side(style='thin'), right=Side(style='thin'),
            top=Side(style='thin'), bottom=Side(style='thin')
        )

        # Headers
        headers = ["Date", "Case Type", "Company Style", "Partner/Source",
                   "Performance (1-10)", "Time (mins)", "Key Takeaways", "Areas to Improve"]

        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = thin_border

        # Sample data
        if not data:
            data = [
                ["2025-01-15", "Market Entry", "McKinsey", "Case in Point Book",
                 "7", "35", "Good structure, clear hypothesis", "Speed up math"],
                ["2025-01-14", "Profitability", "BCG", "PrepLounge Partner",
                 "8", "30", "Quick mental math, good synthesis", "More creative solutions"],
                ["2025-01-12", "M&A", "Bain", "LBS Case Club",
                 "6", "40", "Solid framework", "Went over time, be more concise"],
            ]

        # Add data
        for row_idx, row_data in enumerate(data, 2):
            for col_idx, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                cell.border = thin_border
                if row_idx % 2 == 0:
                    cell.fill = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")

        # Data validation for Case Type
        case_type_validation = DataValidation(
            type="list",
            formula1='"Market Entry,Profitability,M&A,Pricing,Operations,Growth Strategy"',
            allow_blank=True
        )
        ws.add_data_validation(case_type_validation)
        case_type_validation.add('B2:B100')

        # Data validation for Company Style
        style_validation = DataValidation(
            type="list",
            formula1='"McKinsey,BCG,Bain,Deloitte,Other"',
            allow_blank=True
        )
        ws.add_data_validation(style_validation)
        style_validation.add('C2:C100')

        # Freeze header
        ws.freeze_panes = "A2"

        # Column widths
        column_widths = [12, 15, 15, 20, 15, 12, 35, 35]
        for col, width in enumerate(column_widths, 1):
            ws.column_dimensions[get_column_letter(col)].width = width

        wb.save(output_path)

        # Validate formulas
        validation = self.validate_formulas(str(output_path))

        return {
            "success": True,
            "file_path": str(output_path),
            "filename": f"{filename}.xlsx",
            "size": output_path.stat().st_size,
            "url": f"/files/excel/{filename}.xlsx",
            "validation": validation
        }

    def list_files(self) -> list:
        """List all generated Excel files."""
        files = []
        for f in self.output_dir.glob("*.xlsx"):
            files.append({
                "filename": f.name,
                "path": str(f),
                "size": f.stat().st_size,
                "created": datetime.fromtimestamp(f.stat().st_ctime).isoformat(),
                "url": f"/files/excel/{f.name}"
            })
        return sorted(files, key=lambda x: x['created'], reverse=True)


# Global instance
excel_generator = ExcelGenerator()
