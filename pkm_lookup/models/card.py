"""
Data models for TCG cards and pricing.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class CardProduct:
    """Represents a TCG product with its details."""
    product_id: int
    name: str
    clean_name: str
    category_id: int
    group_id: int
    image_url: str
    is_presale: bool
    released_on: str
    rarity: Optional[str] = None


@dataclass
class CardPrice:
    """Represents pricing data for a TCG product."""
    product_id: int
    low_price: Optional[float]
    mid_price: Optional[float]
    high_price: Optional[float]
    market_price: Optional[float]
    direct_low_price: Optional[float]
    subtype_name: str
