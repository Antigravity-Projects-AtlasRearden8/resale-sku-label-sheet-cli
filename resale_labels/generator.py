"""Generators for printable HTML sheets and plain-text terminal previews (3-column by 10-row grid of 1.000 by 2.625 inch labels)."""

import html
import math
from typing import List, Optional
from resale_labels.models import LabelItem, SheetConfig


def generate_text_preview(
    items: List[LabelItem],
    start_offset: int = 0,
    config: Optional[SheetConfig] = None,
) -> str:
    """Generate a high-contrast ASCII/plain-text preview of the labels.

    Args:
        items: List of LabelItem objects.
        start_offset: Number of already-used label spots to skip (0 to 29).
        config: SheetConfig settings.

    Returns:
        Formatted multi-line plain text representation.
    """
    if config is None:
        config = SheetConfig()

    total_slots = start_offset + len(items)
    total_sheets = max(1, math.ceil(total_slots / config.labels_per_sheet))

    # Grid array: List of sheets, each sheet is List of rows, each row has columns
    grid_cells: List[Optional[LabelItem]] = [None] * start_offset + list(items)

    out_lines = []
    out_lines.append("=" * 84)
    out_lines.append(f" RESALE INVENTORY LABEL PREVIEW ({len(items)} items, {total_sheets} sheet(s) total)")
    if start_offset > 0:
        out_lines.append(f" Note: Skipping first {start_offset} used slot(s) on Sheet 1.")
    out_lines.append("=" * 84)

    for sheet_idx in range(total_sheets):
        sheet_start = sheet_idx * config.labels_per_sheet
        sheet_end = sheet_start + config.labels_per_sheet
        sheet_items = grid_cells[sheet_start:sheet_end]
        # Pad with None if last sheet
        if len(sheet_items) < config.labels_per_sheet:
            sheet_items.extend([None] * (config.labels_per_sheet - len(sheet_items)))

        out_lines.append(f"\n--- SHEET {sheet_idx + 1} OF {total_sheets} (Standard: 3 cols x 10 rows) ---")
        
        # Col width in text characters
        col_w = 26
        divider = "+" + ("-" * col_w + "+") * config.columns

        for r in range(config.rows):
            row_items = sheet_items[r * config.columns : (r + 1) * config.columns]
            out_lines.append(divider)

            # Line 1: SKU & Condition
            line1_parts = []
            # Line 2: Title
            line2_parts = []
            # Line 3: Bin Location & Notes
            line3_parts = []

            for item in row_items:
                if item is None:
                    line1_parts.append(f"| {'[EMPTY SLOT]':<{col_w - 2}} ")
                    line2_parts.append(f"| {'':<{col_w - 2}} ")
                    line3_parts.append(f"| {'':<{col_w - 2}} ")
                else:
                    sku_text = item.sku[:14]
                    cond_text = f"[{item.condition[:7]}]"
                    l1 = f"{sku_text} {cond_text}".strip()
                    line1_parts.append(f"| {l1:<{col_w - 2}} ")

                    l2 = item.display_title(max_length=col_w - 2)
                    line2_parts.append(f"| {l2:<{col_w - 2}} ")

                    bin_text = f"BIN: {item.bin_location[:16]}"
                    line3_parts.append(f"| {bin_text:<{col_w - 2}} ")

            out_lines.append("".join(line1_parts) + "|")
            out_lines.append("".join(line2_parts) + "|")
            out_lines.append("".join(line3_parts) + "|")

        out_lines.append(divider)

    return "\n".join(out_lines)


def generate_html_sheet(
    items: List[LabelItem],
    start_offset: int = 0,
    title: str = "Resale Inventory Labels",
    config: Optional[SheetConfig] = None,
) -> str:
    """Generate a self-contained, print-ready HTML page for standard 30-up label sheets.

    Features:
    - Zero external network dependencies (no web fonts or external CSS).
    - Pixel-perfect label measurements (1.000 in by 2.625 in) using physical inch units in CSS.
    - @page margin rules for direct browser printing (File -> Print -> Scale 100%).
    - Support for start_offset (skipping already peeled labels on a sheet).
    - Clear visual demarcation of SKU, Condition badge, Title, and Bin Location.
    """
    if config is None:
        config = SheetConfig()

    grid_cells: List[Optional[LabelItem]] = [None] * start_offset + list(items)
    total_slots = len(grid_cells)
    total_sheets = max(1, math.ceil(total_slots / config.labels_per_sheet))

    sheets_html = []

    for sheet_idx in range(total_sheets):
        sheet_start = sheet_idx * config.labels_per_sheet
        sheet_end = sheet_start + config.labels_per_sheet
        sheet_items = grid_cells[sheet_start:sheet_end]
        if len(sheet_items) < config.labels_per_sheet:
            sheet_items.extend([None] * (config.labels_per_sheet - len(sheet_items)))

        labels_html = []
        for item in sheet_items:
            if item is None:
                labels_html.append('<div class="label empty-label"></div>')
            else:
                esc_sku = html.escape(item.sku)
                esc_title = html.escape(item.display_title(60))
                esc_cond = html.escape(item.condition)
                esc_bin = html.escape(item.bin_location)
                esc_notes = f'<div class="label-notes">{html.escape(item.notes)}</div>' if item.notes else ''

                card = f"""
                <div class="label">
                    <div class="label-header">
                        <span class="label-sku">{esc_sku}</span>
                        <span class="label-cond">{esc_cond}</span>
                    </div>
                    <div class="label-title">{esc_title}</div>
                    <div class="label-footer">
                        <span class="label-bin-tag">BIN</span>
                        <span class="label-bin">{esc_bin}</span>
                        {esc_notes}
                    </div>
                </div>
                """
                labels_html.append(card.strip())

        joined_labels = "\n".join(labels_html)
        sheets_html.append(f"""
        <div class="sheet">
            {joined_labels}
        </div>
        """)

    body_content = "\n".join(sheets_html)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{html.escape(title)}</title>
<style>
/* CSS Reset and 3-column by 10-row Print Layout */
@page {{
    size: 8.5in 11in;
    margin: 0;
}}
* {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
}}
body {{
    margin: 0;
    padding: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    color: #111;
    background-color: #f3f4f6;
}}
.no-print-bar {{
    background: #1e293b;
    color: #f8fafc;
    padding: 10px 20px;
    font-size: 13px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    position: sticky;
    top: 0;
    z-index: 999;
}}
.no-print-bar button {{
    background: #2563eb;
    color: #ffffff;
    border: none;
    padding: 6px 14px;
    font-weight: 600;
    border-radius: 4px;
    cursor: pointer;
}}
.no-print-bar button:hover {{
    background: #1d4ed8;
}}
.sheet {{
    width: 8.5in;
    height: 11.0in;
    padding-top: {config.margin_top_in}in;
    padding-bottom: {config.margin_bottom_in}in;
    padding-left: {config.margin_left_in}in;
    padding-right: {config.margin_right_in}in;
    margin: 20px auto;
    background: #ffffff;
    display: grid;
    grid-template-columns: repeat({config.columns}, {config.label_width_in}in);
    grid-template-rows: repeat({config.rows}, {config.label_height_in}in);
    column-gap: {config.col_gap_in}in;
    row-gap: {config.row_gap_in}in;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    page-break-after: always;
    break-after: page;
}}
.label {{
    width: {config.label_width_in}in;
    height: {config.label_height_in}in;
    padding: 0.08in 0.1in;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    overflow: hidden;
    background: #fff;
    border: 1px dashed #e2e8f0;
}}
.empty-label {{
    border: 1px dashed #f1f5f9;
    background: transparent;
}}
.label-header {{
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    border-bottom: 1px solid #e2e8f0;
    padding-bottom: 1px;
}}
.label-sku {{
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-weight: 700;
    font-size: 11pt;
    letter-spacing: 0.5px;
    color: #0f172a;
}}
.label-cond {{
    font-size: 7.5pt;
    font-weight: 700;
    text-transform: uppercase;
    background: #f1f5f9;
    padding: 1px 4px;
    border-radius: 3px;
    color: #334155;
    border: 1px solid #cbd5e1;
}}
.label-title {{
    font-size: 8.5pt;
    font-weight: 500;
    line-height: 1.15;
    color: #1e293b;
    margin: 2px 0;
    max-height: 0.42in;
    overflow: hidden;
    text-overflow: ellipsis;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
}}
.label-footer {{
    display: flex;
    align-items: center;
    gap: 4px;
    font-size: 8.5pt;
    font-weight: 600;
    color: #0f172a;
    background: #f8fafc;
    padding: 1px 4px;
    border-radius: 2px;
}}
.label-bin-tag {{
    font-size: 6.5pt;
    color: #64748b;
    font-weight: 700;
    letter-spacing: 0.5px;
}}
.label-bin {{
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-weight: 700;
    color: #0f172a;
}}
.label-notes {{
    margin-left: auto;
    font-size: 7pt;
    font-weight: normal;
    color: #64748b;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}}

@media print {{
    body {{
        background: none;
    }}
    .no-print-bar {{
        display: none !important;
    }}
    .sheet {{
        margin: 0 !important;
        box-shadow: none !important;
    }}
    .label {{
        border: none !important;
    }}
}}
</style>
</head>
<body>
<div class="no-print-bar">
    <span><strong>Resale SKU Label Sheet</strong> &mdash; 3-column by 10-row grid of 1.000 by 2.625 inch labels (30-up per sheet). Set printer margins to <strong>None</strong> and scale to <strong>100%</strong>.</span>
    <button onclick="window.print()">Print Labels</button>
</div>
{body_content}
</body>
</html>
"""
