"""Tests for resale inventory label parser."""

import pytest
from resale_labels.parser import parse_inventory_csv, map_columns
from resale_labels.models import LabelItem


def test_map_columns_exact():
    headers = ["sku", "title", "condition", "bin_location"]
    mapped = map_columns(headers)
    assert mapped["sku"] == "sku"
    assert mapped["title"] == "title"
    assert mapped["condition"] == "condition"
    assert mapped["bin_location"] == "bin_location"


def test_map_columns_synonyms():
    headers = ["Item_Number", "Product Name", "State", "Shelf", "Price"]
    mapped = map_columns(headers)
    assert mapped["sku"] == "Item_Number"
    assert mapped["title"] == "Product Name"
    assert mapped["condition"] == "State"
    assert mapped["bin_location"] == "Shelf"
    assert mapped["notes"] == "Price"


def test_map_columns_missing_required():
    headers = ["sku", "condition", "bin_location"]
    with pytest.raises(ValueError, match="Missing required CSV column"):
        map_columns(headers)


def test_parse_inventory_csv_valid_string():
    csv_data = """sku,short_title,condition,bin_location,notes
WALK-001,Vintage Sony Walkman WM-F10,Tested Working,BIN-A1,$45.00
NIK-D90,Nikon D90 DSLR Camera Body,Used - Good,TOTE-04,Includes battery
"""
    items = parse_inventory_csv(csv_data)
    assert len(items) == 2
    assert items[0] == LabelItem(
        sku="WALK-001",
        title="Vintage Sony Walkman WM-F10",
        condition="Tested Working",
        bin_location="BIN-A1",
        notes="$45.00",
    )
    assert items[1].sku == "NIK-D90"
    assert items[1].bin_location == "TOTE-04"


def test_parse_inventory_csv_empty_input():
    with pytest.raises(ValueError, match="CSV input is empty"):
        parse_inventory_csv("")


def test_parse_inventory_csv_no_data_rows():
    csv_data = "sku,title,condition,bin_location\n"
    with pytest.raises(ValueError, match="contains header but no data rows"):
        parse_inventory_csv(csv_data)


def test_parse_inventory_csv_missing_sku_fails():
    csv_data = """sku,title,condition,bin_location
,Missing SKU Item,Like New,BIN-01
"""
    with pytest.raises(ValueError, match="SKU cannot be blank"):
        parse_inventory_csv(csv_data)


def test_parse_inventory_csv_missing_title_fails():
    csv_data = """sku,title,condition,bin_location
ITEM-123,,Like New,BIN-01
"""
    with pytest.raises(ValueError, match="Title cannot be blank"):
        parse_inventory_csv(csv_data)


def test_parse_inventory_csv_default_fallbacks():
    csv_data = """sku,title,condition,bin_location
SKU-99,Unclassified Item,,
"""
    items = parse_inventory_csv(csv_data)
    assert len(items) == 1
    assert items[0].condition == "N/A"
    assert items[0].bin_location == "UNASSIGNED"
