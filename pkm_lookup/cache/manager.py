"""
Cache management for TCG data.
"""

import pickle
from pathlib import Path
from typing import Dict, Optional, Tuple

from pkm_lookup.config.constants import CACHE_DIR


class SetCache:
    """Manages caching of set data to disk."""

    def __init__(self, cache_dir: Path = CACHE_DIR):
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def get_cache_path(self, group_id: int) -> Path:
        return self.cache_dir / f"set_{group_id}.pkl"

    def is_cached(self, group_id: int) -> bool:
        return self.get_cache_path(group_id).exists()

    def save(self, group_id: int, products: Dict, prices: Dict) -> None:
        cache_path = self.get_cache_path(group_id)
        with open(cache_path, 'wb') as f:
            pickle.dump({'products': products, 'prices': prices}, f)

    def load(self, group_id: int) -> Optional[Tuple]:
        cache_path = self.get_cache_path(group_id)
        if not cache_path.exists():
            return None

        try:
            with open(cache_path, 'rb') as f:
                data = pickle.load(f)
                return data['products'], data['prices']
        except Exception as e:
            print(f"Warning: Failed to load cache: {e}")
            return None

    def clear(self, group_id: Optional[int] = None) -> None:
        if group_id:
            cache_path = self.get_cache_path(group_id)
            if cache_path.exists():
                cache_path.unlink()
        else:
            for cache_file in self.cache_dir.glob("set_*.pkl"):
                cache_file.unlink()
