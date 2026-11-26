# resale-sku-label-sheet-cli

A fast, offline Python command-line tool for online resellers, estate liquidators, and thrift flippers to generate print-ready HTML label sheets and terminal ASCII previews directly from inventory CSVs.

Formatted specifically for standard 8.5" x 11" sheets configured as a generic 3-column by 10-row grid of 1.000 by 2.625 inch labels (30 labels per sheet).

Developed and maintained by **Asdale Dynamics, LLC**.

---

## Features

- **Standard Grid Layout**: Formatted as a generic 3-column by 10-row grid of 1.000 by 2.625 inch labels (30 labels per sheet) on standard 8.5" x 11" letter paper.
- **Pixel-Accurate Physical Dimensions**: CSS uses exact physical inch units (`in`) with zero external network dependencies, web fonts, or tracking scripts.
- **Browser-Ready Print Styling**: Includes `@page` rules and clean media print queries so you can print directly via standard browser print dialogs (`File -> Print` or `Ctrl+P`).
- **Sheet Reusability (Offset Support)**: Skip already peeled labels on partially used sheets with the `--offset` (`-s`) flag.
- **Terminal ASCII Previews**: Quickly inspect shelf and bin assignments directly in your console without generating HTML files.
- **Flexible Column Mapping**: Intelligently detects and maps common synonym headers for SKU, title, condition, bin location, and optional notes/pricing.

---

## Usage

### Installation

Install the package in editable mode or into your current Python environment:

```bash
pip install -e .
```

### Running Tests

Execute the automated test suite with `pytest`:

```bash
pytest
```

### Example CSV Format

The tool accepts standard CSV files with headers for SKU, Title, Condition, and Bin Location (plus optional Notes):

```csv
sku,title,condition,bin_location,notes
SKU-1001,Vintage 35mm Rangefinder Camera,Used - Good,BIN-A1,$45.00
SKU-1002,Portable Cassette Tape Player,Tested Working,BIN-A2,$30.00
SKU-1003,Heavy Wool Knit Cardigan Sweater L,Like New,TOTE-04,$28.00
SKU-1004,Retro Mechanical Alarm Clock,Fair,BIN-B1,$15.00
SKU-1005,Ceramic Tabletop Planter,New In Box,SHELF-02,$22.00
```

You can save this to `sample_inventory.csv` or pass any exported CSV from your inventory management spreadsheet. Column names are case-insensitive and support synonyms like `item_number`, `product_name`, `shelf`, and `price`.

### Generating Labels

Generate an HTML label sheet ready for printing:

```bash
resale-labels sample_inventory.csv -o labels.html
```

Generate labels while displaying an ASCII grid preview in the terminal:

```bash
resale-labels sample_inventory.csv -o labels.html -p
```

### Previewing Without Generating HTML

To quickly check SKU placements or verify bin locations in your terminal without saving an HTML file:

```bash
resale-labels sample_inventory.csv --preview-only
```

### Reusing Partially Used Sheets (Offset)

If the first 4 labels on your label sheet have already been peeled off, use `--offset` (or `-s`) to skip those slots:

```bash
resale-labels sample_inventory.csv -o labels.html -s 4
```

### Custom Sheet Title

Set a custom title for the HTML document:

```bash
resale-labels sample_inventory.csv -o labels.html -t "Estate Sale Batch #12"
```

---

## Printing Instructions

1. Open the generated `.html` file in any modern web browser (Chrome, Firefox, Safari, Edge).
2. Click the **Print Labels** button in the header bar, or press `Ctrl+P` (`Cmd+P` on macOS).
3. In the browser print dialog:
   - **Destination**: Select your standard letter printer (or Save as PDF).
   - **Paper Size**: Letter (8.5" x 11").
   - **Margins**: **None** (or Custom: 0).
   - **Scale**: **100%** (do not use "Fit to page").
   - **Options**: Enable **Background graphics** if you want badges and borders visible.

---

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details.

Copyright (c) 2026 Asdale Dynamics, LLC.
