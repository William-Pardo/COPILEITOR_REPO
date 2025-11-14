#!/usr/bin/env python3
"""
Setup script for banking-pdf-processor library
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="banking-pdf-processor",
    version="1.0.0",
    author="William Pardo",
    author_email="tu-email@ejemplo.com",
    description="Librería para procesar statements bancarios PDF y extraer datos estructurados",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/tu-usuario/banking-pdf-processor",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Financial and Insurance Industry",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Office/Business :: Financial",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Text Processing :: General",
    ],
    keywords="pdf banking finance parser extractor statement processor",
    python_requires=">=3.8",
    install_requires=requirements,
    extras_require={
        "dev": ["pytest>=7.0", "black", "flake8", "mypy"],
        "docs": ["sphinx", "sphinx-rtd-theme"],
    },
    project_urls={
        "Bug Reports": "https://github.com/tu-usuario/banking-pdf-processor/issues",
        "Source": "https://github.com/tu-usuario/banking-pdf-processor",
        "Documentation": "https://banking-pdf-processor.readthedocs.io/",
    },
)