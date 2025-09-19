from dataclasses import dataclass
from typing import List


@dataclass
class MenuItem:
    """Represents a single menu item with its details."""
    name: str
    category: str
    file_path: str
    content: str
    ingredients: List[str]
    steps: List[str]