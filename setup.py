#!/usr/bin/env python3
"""
Setup script for Ultimate Multimedia PPA Manager
Professional Python package installation and distribution
"""

from setuptools import setup, find_packages
from pathlib import Path
import sys

# Ensure Python version compatibility
if sys.version_info < (3, 8):
    print("ERROR: Ultimate Multimedia PPA Manager requires Python 3.8 or higher.")
    print(
        f"You are using Python {
            sys.version_info.major}.{
            sys.version_info.minor}.{
                sys.version_info.micro}")
    sys.exit(1)

# Read long description from README
readme_path = Path(__file__).parent / "README.md"
if readme_path.exists():
    with open(readme_path, "r", encoding="utf-8") as fh:
        long_description = fh.read()
else:
    long_description = "Ultimate Multimedia PPA Manager - Professional package management for multimedia content creation"

# Read requirements from requirements.txt
requirements_path = Path(__file__).parent / "requirements.txt"
requirements = []
if requirements_path.exists():
    with open(requirements_path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            # Skip comments and empty lines
            if line and not line.startswith('#'):
                # Handle conditional dependencies
                if ';' in line:
                    requirements.append(line)
                else:
                    requirements.append(line)

# Define optional dependencies
extras_require = {
    'development': [
        'pytest>=7.2.0',
        'pytest-cov>=4.0.0',
        'pytest-mock>=3.10.0',
        'black>=22.12.0',
        'flake8>=6.0.0',
        'mypy>=1.0.0',
        'isort>=5.12.0',
        'pylint>=2.15.0',
    ],
    'enterprise': [
        'flask>=2.2.0',
        'sqlalchemy>=1.4.0',
        'celery>=5.2.0',
        'redis>=4.5.0',
    ],
    'gui': [
        'PyQt5>=5.15.0',
        'tkinter',
    ],
    'documentation': [
        'sphinx>=5.3.0',
        'sphinx-rtd-theme>=1.2.0',
        'myst-parser>=0.18.0',
    ],
    'containerization': [
        'docker>=6.0.0',
    ]
}

# All optional dependencies
extras_require['all'] = [
    dep for deps in extras_require.values()
    for dep in deps
]

setup(
    # Package Identity
    name="multimedia-ppa-manager",
    version="6.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="Professional multimedia package management with hardware detection and multi-platform support",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/multimedia-ppa-manager",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/multimedia-ppa-manager/issues",
        "Source": "https://github.com/yourusername/multimedia-ppa-manager",
        "Documentation": "https://multimedia-ppa-manager.readthedocs.io/",
    },

    # Package Structure
    packages=find_packages(exclude=["tests*", "docs*"]),
    py_modules=["multimedia_ppa_manager"],
    package_dir={"": "."},
    package_data={
        "src": ["config/*.yaml", "config/defaults/*.yaml"],
        "": ["*.md", "*.txt", "*.yaml", "*.yml"],
    },
    include_package_data=True,

    # Dependencies
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require=extras_require,

    # Entry Points
    entry_points={
        "console_scripts": [
            "multimedia-ppa-manager=src.cli_interface:main",
            "mppm=src.cli_interface:main",  # Short alias
            "ultimate-ppa=src.cli_interface:main",  # Alternative name
        ],
    },

    # Classification
    classifiers=[
        # Development Status
        "Development Status :: 4 - Beta",

        # Intended Audience
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "Intended Audience :: End Users/Desktop",

        # Topic
        "Topic :: System :: Installation/Setup",
        "Topic :: System :: Systems Administration",
        "Topic :: Software Development :: Build Tools",
        "Topic :: Multimedia",
        "Topic :: Utilities",

        # License
        "License :: OSI Approved :: MIT License",

        # Programming Language
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3 :: Only",

        # Operating System
        "Operating System :: OS Independent",
        "Operating System :: POSIX :: Linux",
        "Operating System :: Microsoft :: Windows",
        "Operating System :: MacOS",

        # Environment
        "Environment :: Console",
        "Environment :: Web Environment",

        # Natural Language
        "Natural Language :: English",
    ],

    # Keywords for discovery
    keywords="multimedia ppa package-manager automation system-administration ubuntu debian linux windows cross-platform",

    # Platforms
    platforms=["any"],

    # ZIP Safe
    zip_safe=False,

    # Tests
    test_suite="tests",
    tests_require=extras_require['development'],

    # Options
    options={
        "bdist_wheel": {
            "universal": False,  # Not universal due to platform-specific dependencies
        },
    },
)

# Post-installation message
print("\n" + "=" * 60)
print("🚀 Ultimate Multimedia PPA Manager v6.0 Installation Complete!")
print("=" * 60)
print("📋 To get started:")
print("   multimedia-ppa-manager --help")
print("   multimedia-ppa-manager install --hardware-detection")
print("   multimedia-ppa-manager status --detailed")
print("\n📂 Configuration will be created at:")
print("   ~/.config/multimedia-ppa/config.yaml")
print("\n🔧 For enterprise features, install with:")
print(
    "   pip install --break-system-packages multimedia-ppa-manager[enterprise]")
print("=" * 60)
