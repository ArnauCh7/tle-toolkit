
[![CI](https://github.com/ArnauCh7/tle-toolkit/actions/workflows/tests.yml/badge.svg)](https://github.com/ArnauCh7/tle-toolkit/actions/workflows/tests.yml)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

![Python](https://img.shields.io/badge/Python-%3E%3D3.12-blue)

# TLE Toolkit

A modular Python library for ingesting, validating, parsing and analysing Two-Line Element (TLE) satellite orbital data.

[![CI](https://github.com/ArnauCh7/tle-toolkit/actions/workflows/tests.yml/badge.svg)](https://github.com/ArnauCh7/tle-toolkit/actions/workflows/tests.yml)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

![Python](https://img.shields.io/badge/Python-%3E%3D3.12-blue)

The project aims to provide a foundation for working with TLE data through modular components, reliable data processing and orbital analysis. Future development will focus on expanding its analytical capabilities and implementing orbital propagation.

## Current Status

**Version:** 0.2.0 — Early development

Currently implemented:
- TLE file ingestion, supporting two-line and three-line records.
- TLE structural validation and checksum verification.
- TLE field parsing and conversion into structured Python records.
- Error reporting for malformed records.
- Modular processing pipeline coordinating ingestion, validation and parsing.
- Orbital parameter analysis.
- Satellite filtering.
- Data export to CSV and JSON.

Under development:
- Command-line interface.
- Expanded test coverage and validation.

## Planned Features

- SGP4 orbital propagation.
- Additional orbital analysis capabilities.
- Satellite position and velocity calculations.
- Improved data retrieval and processing workflows.
- Orbital data visualisation.

## Project Structure

```text
src/
└── tle_toolkit/
    ├── __init__.py
    ├── __main__.py
    ├── ingestion.py
    ├── validation.py
    ├── parsing.py
    ├── models.py
    ├── pipeline.py
    ├── analysis.py
    ├── filtering.py
    ├── export.py
    └── cli.py

tests/
```

## Installation

This project uses [uv](https://docs.astral.sh/uv/) for Python project and dependency management.

Clone the repository:

```bash
git clone https://github.com/ArnauCh7/tle-toolkit.git
cd tle-toolkit
```

Install the project and its dependencies:

```bash
uv sync
```

## Usage

The library is currently under development. The command-line interface is being implemented.

## Technologies

- Python 3.12+
- uv
- pytest
- Git
- GitHub Actions

## Development Goals

This project is being developed as a learning and portfolio project focused on aerospace software engineering, orbital mechanics and satellite data processing.

The emphasis is on modular software design, reliable data handling, automated testing and understanding the underlying orbital mechanics.

The initial development scope is intentionally focused on TLE data, providing a solid foundation before considering additional formats or capabilities.