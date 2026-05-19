"""
Utility functions for the CAD plugin
"""

import os
import sys
from pathlib import Path
from typing import Optional


def check_file_exists(filepath: str) -> bool:
    """Check if a file exists"""
    return Path(filepath).exists()


def ensure_dxf_extension(filepath: str) -> str:
    """Ensure filepath has .dxf extension"""
    if not filepath.lower().endswith('.dxf'):
        return filepath + '.dxf'
    return filepath


def get_output_path(input_path: str, output_path: Optional[str] = None, suffix: str = "_modified") -> str:
    """
    Generate output path from input path

    Args:
        input_path: Input file path
        output_path: Optional explicit output path
        suffix: Suffix to add if output_path not provided

    Returns:
        Output file path
    """
    if output_path:
        return output_path

    input_file = Path(input_path)
    output_file = input_file.parent / f"{input_file.stem}{suffix}{input_file.suffix}"
    return str(output_file)


def is_windows() -> bool:
    """Check if running on Windows"""
    return sys.platform == "win32"


def print_banner(text: str):
    """Print a formatted banner"""
    width = max(60, len(text) + 4)
    print("\n" + "=" * width)
    print(f"  {text}")
    print("=" * width + "\n")


def print_error(text: str):
    """Print an error message"""
    print(f"✗ Error: {text}")


def print_success(text: str):
    """Print a success message"""
    print(f"✓ {text}")


def print_info(text: str):
    """Print an info message"""
    print(f"ℹ {text}")


def print_warning(text: str):
    """Print a warning message"""
    print(f"⚠ {text}")
