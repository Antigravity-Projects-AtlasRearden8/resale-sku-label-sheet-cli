"""CSV parser and validator for resale inventory lists."""

import csv
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple, Union
from resale_labels.models import LabelItem


HEADER_SYNONYMS = {
    "sku": ["sku", "item_sku", "inventory_sku", "item_number", "id", "barcode"],
    "title": ["title", "short_title", "item_title", "description", "name", "product_name"],
    "condition": ["condition", "item_condition", "grade", "state", "status"],
    "bin_location": ["bin_location", "bin", "location", "bin_loc", "shelf", "box", "tote"],
    "notes": ["notes", "note", "comment", "price", "extra"],
}


def _normalize_header(header: str) -> str:
    """Normalize column header for flexible synonym matching."""
    return header.strip().lower().replace(" ", "_").replace("-", "_")


def map_columns(fieldnames: Iterable[str]) -> Dict[str, str]:
    """Map required fields to actual CSV header names based on synonyms.

    Returns:
        Dict mapping canonical field ('sku', 'title', etc.) to actual column name.
    """
    mapped = {}
    normalized_actual = {_normalize_header(f): f for f in fieldnames if f}

    for canonical, synonyms in HEADER_SYNONYMS.items():
        for syn in synonyms:
            if syn in normalized_actual:
                mapped[canonical] = normalized_actual[syn]
                break

    required = ["sku", "title", "condition", "bin_location"]
    missing = [req for req in required if req not in mapped]
    if missing:
        raise ValueError(
            f"Missing required CSV column(s): {', '.join(missing)}. "
            f"CSV must provide columns for SKU, Title, Condition, and Bin Location. "
            f"Detected columns: {list(fieldnames)}"
        )

    return mapped


def parse_inventory_csv(
    file_or_path: Union[str, Path, Iterable[str]],
    delimiter: str = ",",
) -> List[LabelItem]:
    """Parse CSV data into a list of LabelItem instances.

    Args:
        file_or_path: Path to CSV file, or an iterable / file object yielding CSV text lines.
        delimiter: CSV delimiter character (default ',').

    Returns:
        List of LabelItem objects.
    """
    lines: List[str]
    if isinstance(file_or_path, (str, Path)) and Path(str(file_or_path)).is_file():
        with open(file_or_path, mode="r", encoding="utf-8-sig") as f:
            lines = f.readlines()
    elif isinstance(file_or_path, str):
        lines = file_or_path.splitlines()
    else:
        lines = list(file_or_path)

    if not lines or not any(line.strip() for line in lines):
        raise ValueError("CSV input is empty.")

    reader = csv.DictReader(lines, delimiter=delimiter)
    if not reader.fieldnames:
        raise ValueError("CSV has no header row.")

    col_map = map_columns(reader.fieldnames)
    items: List[LabelItem] = []

    for row_idx, row in enumerate(reader, start=2):
        sku = (row.get(col_map["sku"]) or "").strip()
        title = (row.get(col_map["title"]) or "").strip()
        condition = (row.get(col_map["condition"]) or "").strip()
        bin_loc = (row.get(col_map["bin_location"]) or "").strip()
        notes = (row.get(col_map.get("notes", "")) or "").strip() if "notes" in col_map else None

        # Ignore empty lines
        if not (sku or title or condition or bin_loc):
            continue

        if not sku:
            raise ValueError(f"Row {row_idx}: SKU cannot be blank.")
        if not title:
            raise ValueError(f"Row {row_idx} (SKU: {sku}): Title cannot be blank.")

        items.append(
            LabelItem(
                sku=sku,
                title=title,
                condition=condition or "N/A",
                bin_location=bin_loc or "UNASSIGNED",
                notes=notes if notes else None,
            )
        )

    if not items:
        raise ValueError("CSV contains header but no data rows.")

    return items
