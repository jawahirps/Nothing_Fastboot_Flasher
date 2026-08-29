"""Setup configuration for Nothing Device Manager."""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_file = Path(__file__).parent / "README.md"
long_description = readme_file.read_text(encoding="utf-8") if readme_file.exists() else ""

setup(
    name="nothing-device-manager",
    version="0.1.0",
    description="Cross-platform ROM flasher and device management system for Nothing phones",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Nothing Fastboot Flasher Contributors",
    author_email="",
    url="https://github.com/jawahirps/Nothing_Fastboot_Flasher",
    license="MIT",
    packages=find_packages(),
    python_requires=">=3.9",
    install_requires=[
        "pyadb>=0.1.0",
        "pyusb>=1.2.0",
        "requests>=2.28.0",
        "pycryptodome>=3.15.0",
        "sqlalchemy>=2.0.0",
        "pydantic>=2.0.0",
        "click>=8.0.0",
        "typer>=0.9.0",
        "rich>=10.0.0",
        "questionary>=1.10.0",
        "python-dotenv>=0.21.0",
        "colorama>=0.4.0",
    ],
    entry_points={
        "console_scripts": [
            "nothing-flasher=nothing_device_manager.cli:cli",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Environment :: Console",
        "Intended Audience :: End Users/Desktop",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: System :: Shells",
    ],
    keywords="nothing android fastboot flasher rom device",
)
