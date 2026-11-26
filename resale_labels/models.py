"""Data models for resale inventory items and label layout."""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class LabelItem:
    """Represents a single inventory label item."""

    sku: str
    title: str
    condition: str
    bin_location: str
    notes: Optional[str] = None

    def display_title(self, max_length: int = 40) -> str:
        """Truncates title neatly if it exceeds max_length."""
        if len(self.title) <= max_length:
            return self.title
        return self.title[: max_length - 3] + "..."


@dataclass(frozen=True)
class SheetConfig:
    """Configuration for a standard 30-up label sheet (3-column by 10-row grid of 1.000 by 2.625 inch labels)."""

    columns: int = 3
    rows: int = 10
    label_width_in: float = 2.625
    label_height_in: float = 1.0
    margin_top_in: float = 0.5
    margin_bottom_in: float = 0.5
    margin_left_in: float = 0.1875
    margin_right_in: float = 0.1875
    col_gap_in: float = 0.125
    row_gap_in: float = 0.0

    @property
    def labels_per_sheet(self) -> int:
        return self.columns * self.rows
