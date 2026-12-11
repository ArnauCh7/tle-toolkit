# Orbital Data Toolkit

A Python toolkit for ingesting, validating, parsing and analysing orbital data, starting with Two-Line Element (TLE) sets.

[![CI](https://github.com/ArnauCh7/tle-toolkit/actions/workflows/tests.yml/badge.svg)](https://github.com/ArnauCh7/tle-toolkit/actions/workflows/tests.yml)

[![License](https://img.shields.io/github.com/ArnauCh7/tle-toolkit/blob/master/LICENSE)](LICENSE)

![Python](https://img.shields.io/badge/Python-%3E%3D3.12-blue)

The project aims to provide a modular foundation for working with satellite orbital data, with future support planned for additional formats and orbital propagation.

## Current Status

**Version:** 0.1.0 — Early development

Currently implemented:
- TLE file ingestion, supporting two-line and three-line records.
- TLE structural validation and checksum verification.
- TLE field parsing and conversion into structured Python records.
- Error reporting for malformed records.

Features under development:
- Automated tests and expanded validation.
- Orbital parameter analysis.
- Satellite filtering.
- Command-line interface.
- Data export to CSV and JSON.

## Planned Features

- SGP4 orbital propagation.
- Support for additional orbital data formats, including OMM.
- Retrieval of orbital data from external sources such as CelesTrak.
- Additional orbital analysis and visualisation capabilities.

## Project Structure

```text
src/
└── tle_toolkit/
    ├── ingestion.py
    ├── validation.py
    ├── parsing.py
    ├── models.py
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

The command-line interface is currently under development.

## Technologies

- Python 3.12+
- uv
- pytest
- Git

## Development Goals

This project is being developed as a learning and portfolio project focused on aerospace software engineering, orbital mechanics and satellite data processing.

The emphasis is on modular design, reliable data handling, testing and making the underlying orbital mechanics explicit.

## License

This project is licensed under the MIT License.
See the [LICENSE](LICENSE) file for details.
