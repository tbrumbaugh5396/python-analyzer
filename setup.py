#!/usr/bin/env python3
"""
Setup script for Python Code Complexity and Performance Analyzer.
"""

import os
from pathlib import Path
from setuptools import setup, find_packages

# Read the contents of README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')


# Read requirements
def read_requirements(filename):
    """Read requirements from file."""

    requirements_file = this_directory / filename
    if requirements_file.exists():
        with open(requirements_file, 'r', encoding='utf-8') as f:
            requirements = []
            for line in f:
                line = line.strip()
                # Skip empty lines, comments, and -r references
                if line and not line.startswith('#') and not line.startswith('-r'):
                    requirements.append(line)
            return requirements
    return []


# Read version from the package __init__.py in src layout
def get_version():
    """Extract version from src/python_complexity/__init__.py."""
    version_file = this_directory / "src" / "python_complexity" / "__init__.py"
    if version_file.exists():
        import re
        content = version_file.read_text(encoding='utf-8')
        version_match = re.search(r"__version__\s*=\s*['\"]([^'\"]*)['\"]", content)
        if version_match:
            return version_match.group(1)
    return "1.0.0"

setup(
    # Minimal setup.py - most configuration is in pyproject.toml
    # This is kept for compatibility and to avoid conflicts
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    zip_safe=False,
) 