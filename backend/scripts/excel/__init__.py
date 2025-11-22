"""Excel generation scripts for LBS Career Agent.

Pre-built parameterized scripts following Anthropic's skill best practices:
- Deterministic output
- Token efficient (no code generation needed)
- CLI executable with parameters

Usage:
    python -m backend.scripts.excel.create_job_tracker output.xlsx
    python -m backend.scripts.excel.create_networking_tracker output.xlsx --industry consulting
    python -m backend.scripts.excel.create_case_prep_tracker output.xlsx --firm McKinsey
"""

from .create_job_tracker import create_job_tracker
from .create_networking_tracker import create_networking_tracker
from .create_case_prep_tracker import create_case_prep_tracker

__all__ = [
    "create_job_tracker",
    "create_networking_tracker",
    "create_case_prep_tracker"
]
