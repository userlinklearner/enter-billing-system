"""
Setup script for Enter Billing Automation System
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

setup(
    name="enter-billing-automation",
    version="1.0.0",
    author="Enter Development Team",
    author_email="dev@enter.com",
    description="Automated billing system for Enter platform",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/enter/billing-automation",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Financial and Insurance Industry",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "pandas>=1.5.0",
        "openpyxl>=3.0.0",
        "reportlab>=3.6.0",
        "streamlit>=1.28.0",
        "gspread>=5.11.0",
        "google-auth>=2.17.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "black>=23.0.0",
            "flake8>=6.0.0",
            "mypy>=1.0.0",
        ],
        "bigquery": [
            "google-cloud-bigquery>=3.11.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "enter-billing=back:main",
            "enter-web=web_app:main",
        ],
    },
    include_package_data=True,
    package_data={
        "": ["*.md", "*.txt", "*.json"],
    },
)
