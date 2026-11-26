"""Tests for generator and CLI."""

import tempfile
from pathlib import Path
from resale_labels.models import LabelItem, SheetConfig
from resale_labels.generator import generate_text_preview, generate_html_sheet
from resale_labels.cli import main


def test_sheet_config_defaults():
    config = SheetConfig()
    assert config.columns == 3
    assert config.rows == 10
    assert config.labels_per_sheet == 30
    assert config.label_width_in == 2.625
    assert config.label_height_in == 1.0


def test_generate_text_preview():
    items = [
        LabelItem(sku="SKU1", title="Item One", condition="New", bin_location="BIN-01"),
        LabelItem(sku="SKU2", title="Item Two", condition="Used", bin_location="BIN-02"),
    ]
    preview = generate_text_preview(items, start_offset=1)
    assert "RESALE INVENTORY LABEL PREVIEW" in preview
    assert "Note: Skipping first 1 used slot(s) on Sheet 1." in preview
    assert "[EMPTY SLOT]" in preview
    assert "SKU1" in preview
    assert "BIN-01" in preview


def test_generate_html_sheet():
    items = [
        LabelItem(sku="SKU1", title="Item One", condition="New", bin_location="BIN-01", notes="Test note"),
    ]
    html_output = generate_html_sheet(items, start_offset=0, title="My Labels")
    assert "<!DOCTYPE html>" in html_output
    assert "<title>My Labels</title>" in html_output
    assert "SKU1" in html_output
    assert "Test note" in html_output
    assert "empty-label" in html_output
    assert "3-column by 10-row grid of 1.000 by 2.625 inch labels" in html_output


def test_cli_execution_and_offset():
    csv_content = """sku,title,condition,bin_location
ITEM-1,Vintage Camera,Good,BIN-10
ITEM-2,Audio Receiver,Fair,BIN-11
"""
    with tempfile.TemporaryDirectory() as tmpdir:
        csv_path = Path(tmpdir) / "inventory.csv"
        csv_path.write_text(csv_content, encoding="utf-8")
        out_html = Path(tmpdir) / "output.html"

        # Run preview only
        exit_code = main([str(csv_path), "--preview-only", "-s", "2"])
        assert exit_code == 0
        assert not out_html.exists()

        # Run full generation
        exit_code = main([str(csv_path), "-o", str(out_html), "-s", "5", "-t", "Inventory Batch"])
        assert exit_code == 0
        assert out_html.exists()
        content = out_html.read_text(encoding="utf-8")
        assert "ITEM-1" in content
        assert "Inventory Batch" in content


def test_cli_invalid_offset():
    with tempfile.TemporaryDirectory() as tmpdir:
        csv_path = Path(tmpdir) / "inventory.csv"
        csv_path.write_text("sku,title,condition,bin_location\n1,2,3,4\n", encoding="utf-8")
        exit_code = main([str(csv_path), "-s", "30"])
        assert exit_code == 1
