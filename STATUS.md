# STATUS

## Project Overview

- **Project Name**: `resale-sku-label-sheet-cli`
- **Maintainer / Copyright**: Asdale Dynamics, LLC
- **License**: MIT License (`Copyright (c) 2026 Asdale Dynamics, LLC`)
- **Status**: Completed and fully verified

---

## What Was Built

A standalone, dependency-free Python command-line application that reads inventory CSV files and generates printable HTML label sheets and high-contrast terminal previews:

1. **Core Data Models (`resale_labels/models.py`)**:
   - `LabelItem`: Data structure representing each inventory entry (SKU, title, condition, bin location, optional notes), with built-in title truncation helpers for tidy label display.
   - `SheetConfig`: Precise physical measurements for a generic 3-column by 10-row grid of 1.000 by 2.625 inch labels (30-up) on standard 8.5" x 11" letter sheets (margins: 0.5" top/bottom, 0.1875" left/right, 0.125" column gap, 0.0" row gap).

2. **CSV Parser & Validator (`resale_labels/parser.py`)**:
   - Flexible synonym column matching supporting common inventory naming conventions (e.g., `sku`, `item_number`, `barcode`; `title`, `description`, `product_name`; `bin_location`, `shelf`, `tote`, `box`).
   - UTF-8 with BOM support (`utf-8-sig`).
   - Row validation ensuring required fields are non-empty and sensible fallbacks for optional fields (`UNASSIGNED` bin, `N/A` condition).

3. **Label Sheet & Preview Generator (`resale_labels/generator.py`)**:
   - Zero external CSS or font dependencies: completely self-contained HTML/CSS.
   - Exact `@page` and media print CSS styling with physical inch units (`in`) for alignment across 30-up sheets.
   - Clean UI preview header bar with a one-click print trigger button (automatically hidden on print).
   - Text terminal grid preview (`generate_text_preview`) for quick bin checking directly in CLI workflows.
   - Offset support (`start_offset`) allowing users to print on partially used sheets by skipping already peeled slots.

4. **CLI Entry Point (`resale_labels/cli.py`)**:
   - Standard console entry point `resale-labels` configured in `pyproject.toml`.
   - Comprehensive CLI arguments: input file, `-o`/`--output`, `-p`/`--preview`, `--preview-only`, `-s`/`--offset`, `-t`/`--title`, and `-d`/`--delimiter`.

5. **Documentation & Assets**:
   - `README.md`: Complete usage documentation, copy-paste install/test/run commands, example CSV structure, and printing guide.
   - `LICENSE`: MIT License credited to Asdale Dynamics, LLC.
   - `sample_inventory.csv`: Ready-to-run sample inventory data file.

---

## How to Run It

### Installation

```bash
pip install -e .
```

### Running Tests

```bash
pytest
```

### Running the CLI

Generate an HTML label sheet:
```bash
resale-labels sample_inventory.csv -o labels.html
```

Generate an HTML label sheet with an interactive ASCII preview:
```bash
resale-labels sample_inventory.csv -o labels.html -p
```

Preview terminal output only without creating a file:
```bash
resale-labels sample_inventory.csv --preview-only
```

Reuse partially peeled sheets (skip the first 3 labels):
```bash
resale-labels sample_inventory.csv -o labels.html -s 3
```

---

## Verification Results

1. **Python Compilation**:
   - All modules (`resale_labels/__init__.py`, `resale_labels/cli.py`, `resale_labels/generator.py`, `resale_labels/models.py`, `resale_labels/parser.py`) compile without syntax errors.
   - Resolved a string quote syntax issue at the EOF of `resale_labels/generator.py`.

2. **Automated Unit & Integration Tests**:
   - Ran `pytest -v` across all test suites (`test_generator.py`, `test_parser.py`).
   - Result: **14 passed, 0 failed, 0 errors** (100% pass rate).

3. **End-to-End CLI Verification**:
   - Installed package via `pip install -e .`.
   - Executed `resale-labels sample_inventory.csv --preview-only`: Terminal grid rendered properly formatted 3x10 slots with SKU, condition badge, title, and bin location.
   - Executed `resale-labels sample_inventory.csv -o test_output.html -s 2`: Verified 2 empty leading slots, valid HTML markup, and proper CSS print dimensions.
   - Verified that no third-party brand names or trademarked template names are present in any documentation, source code, or HTML templates.

---

## Known Gaps

1. **Native PDF Export**: The tool generates print-optimized HTML that can be printed or saved to PDF through web browsers or headless browser utilities (e.g., Chromium headless), but does not embed a native Python PDF rendering engine (such as WeasyPrint or ReportLab) to keep dependencies zero.
2. **Barcode / 2D Matrix Rendering**: The labels currently display high-legibility alphanumeric SKUs and bin tags, but do not yet generate Code 128 or QR barcode images on each label.
3. **Fixed Grid Geometry**: The layout is fixed to the standard 3-column by 10-row grid of 1.000 by 2.625 inch labels (30-up on 8.5" x 11" sheets). Custom sheet layouts (such as 2-column shipping labels or jewelry tags) require updating `SheetConfig` parameters.
