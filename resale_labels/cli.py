"""Command-line interface for the resale inventory label generator."""

import argparse
import sys
from pathlib import Path
from typing import List, Optional

from resale_labels.generator import generate_html_sheet, generate_text_preview
from resale_labels.parser import parse_inventory_csv


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="resale-labels",
        description=(
            "Generate printable HTML label sheets (standard 3-column by 10-row grid of 1.000 by 2.625 inch labels) and terminal "
            "previews from resale inventory CSVs (SKU, title, condition, bin location)."
        ),
    )
    parser.add_argument(
        "csv_file",
        help="Path to the inventory CSV file containing SKU, title, condition, bin location.",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="labels.html",
        help="Path to output HTML file (default: labels.html). Use '-' to suppress HTML output when only viewing preview.",
    )
    parser.add_argument(
        "-p",
        "--preview",
        action="store_true",
        help="Print a high-contrast text grid preview in the terminal.",
    )
    parser.add_argument(
        "--preview-only",
        action="store_true",
        help="Only display the terminal preview without writing an HTML file.",
    )
    parser.add_argument(
        "-s",
        "--offset",
        type=int,
        default=0,
        help="Skip N already peeled labels on the first sheet (0-29, default 0).",
    )
    parser.add_argument(
        "-t",
        "--title",
        default="Resale Inventory Labels",
        help="Document title for the HTML sheet header.",
    )
    parser.add_argument(
        "-d",
        "--delimiter",
        default=",",
        help="CSV delimiter (default: comma ',').",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.offset < 0 or args.offset >= 30:
        sys.stderr.write("Error: --offset must be between 0 and 29 inclusive.\n")
        return 1

    csv_path = Path(args.csv_file)
    if not csv_path.exists():
        sys.stderr.write(f"Error: CSV file not found: {csv_path}\n")
        return 1

    try:
        items = parse_inventory_csv(csv_path, delimiter=args.delimiter)
    except Exception as exc:
        sys.stderr.write(f"Error parsing CSV: {exc}\n")
        return 1

    if args.preview or args.preview_only:
        preview_text = generate_text_preview(items, start_offset=args.offset)
        print(preview_text)

    if not args.preview_only and args.output != "-":
        html_content = generate_html_sheet(
            items=items,
            start_offset=args.offset,
            title=args.title,
        )
        out_path = Path(args.output)
        try:
            out_path.write_text(html_content, encoding="utf-8")
            print(f"Successfully wrote {len(items)} label(s) to '{out_path}'.")
        except OSError as exc:
            sys.stderr.write(f"Error writing HTML output to {out_path}: {exc}\n")
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
