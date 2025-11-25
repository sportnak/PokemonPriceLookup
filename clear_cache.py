#!/usr/bin/env python3
"""
Cache management utility for TCGPlayer Card Price Lookup Tool.
Allows clearing cache by set name, set ID, or series.
"""

import argparse
import sys
from pathlib import Path

from pkm_lookup.config import POKEMON_SETS, CACHE_DIR
from pkm_lookup.cache import SetCache
from pkm_lookup.utils import detect_set_series, filter_sets_by_series


def clear_by_set_id(set_id: int) -> bool:
    """Clear cache for a specific set ID."""
    cache = SetCache()
    cache_path = cache.get_cache_path(set_id)

    if cache_path.exists():
        cache_path.unlink()
        print(f"✓ Cleared cache for set ID {set_id}")
        return True
    else:
        print(f"✗ No cache found for set ID {set_id}")
        return False


def clear_by_set_name(set_name: str) -> int:
    """Clear cache for sets matching the name (partial match)."""
    matches = []

    for name, group_id in POKEMON_SETS.items():
        if set_name.lower() in name.lower():
            matches.append((name, group_id))

    if not matches:
        print(f"✗ No sets found matching '{set_name}'")
        return 0

    if len(matches) > 1:
        print(f"\nFound {len(matches)} matching sets:")
        for name, group_id in matches:
            print(f"  {group_id:5d} - {name}")
        print("\nClearing cache for all matching sets...")

    cleared = 0
    for name, group_id in matches:
        cache = SetCache()
        cache_path = cache.get_cache_path(group_id)

        if cache_path.exists():
            cache_path.unlink()
            print(f"✓ Cleared: {name} (ID: {group_id})")
            cleared += 1

    return cleared


def clear_by_series(series: str) -> int:
    """Clear cache for all sets in a series."""
    series_upper = series.upper()
    filtered_sets = filter_sets_by_series(series_upper)

    if not filtered_sets:
        print(f"✗ No sets found for series '{series}'")
        print("Valid series: SV, ME, SWSH, SM, XY, BW, HGSS, DP, EX, ECARD, NEO, GYM, ORIGINAL, POP")
        return 0

    print(f"Found {len(filtered_sets)} sets in {series_upper} series")

    cleared = 0
    for set_name, group_id in filtered_sets:
        cache = SetCache()
        cache_path = cache.get_cache_path(group_id)

        if cache_path.exists():
            cache_path.unlink()
            print(f"✓ Cleared: {set_name} (ID: {group_id})")
            cleared += 1

    if cleared == 0:
        print(f"✗ No cached data found for {series_upper} series")

    return cleared


def clear_all() -> int:
    """Clear all cached data."""
    if not CACHE_DIR.exists():
        print("✗ No cache directory found")
        return 0

    cache_files = list(CACHE_DIR.glob("set_*.pkl"))

    if not cache_files:
        print("✗ No cache files found")
        return 0

    print(f"Found {len(cache_files)} cache files")

    for cache_file in cache_files:
        cache_file.unlink()

    print(f"✓ Cleared all {len(cache_files)} cache files")
    return len(cache_files)


def list_cache() -> None:
    """List all cached sets."""
    if not CACHE_DIR.exists():
        print("No cache directory found")
        return

    cache_files = list(CACHE_DIR.glob("set_*.pkl"))

    if not cache_files:
        print("No cache files found")
        return

    print(f"\nCached sets ({len(cache_files)} total):\n")

    id_to_name = {gid: name for name, gid in POKEMON_SETS.items()}

    set_ids = []
    for cache_file in cache_files:
        try:
            set_id = int(cache_file.stem.split('_')[1])
            set_ids.append(set_id)
        except:
            continue

    set_ids.sort(reverse=True)

    for set_id in set_ids:
        set_name = id_to_name.get(set_id, "Unknown")
        series = detect_set_series(set_name)
        series_str = f"[{series}]" if series else "[?]"

        cache_path = CACHE_DIR / f"set_{set_id}.pkl"
        size_mb = cache_path.stat().st_size / 1024 / 1024

        print(f"  {set_id:5d} {series_str:8s} {size_mb:6.2f} MB - {set_name}")


def main():
    parser = argparse.ArgumentParser(
        description="Clear cache for TCGPlayer price lookup",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --all                    # Clear all cache
  %(prog)s --series SV              # Clear all Scarlet & Violet sets
  %(prog)s --series SWSH            # Clear all Sword & Shield sets
  %(prog)s --set "Silver Tempest"   # Clear sets matching name
  %(prog)s --set-id 3170            # Clear specific set ID
  %(prog)s --list                   # List all cached sets
        """
    )

    parser.add_argument('--all', '-a', action='store_true', help='Clear all cache')
    parser.add_argument('--series', '-s', type=str, help='Clear cache for series (e.g., SV, SWSH, SM, XY)')
    parser.add_argument('--set', '-n', type=str, help='Clear cache for set by name (partial match)')
    parser.add_argument('--set-id', '-i', type=int, help='Clear cache for specific set ID')
    parser.add_argument('--list', '-l', action='store_true', help='List all cached sets')

    args = parser.parse_args()

    if args.list:
        list_cache()
        return

    if args.all:
        cleared = clear_all()
        sys.exit(0 if cleared > 0 else 1)

    if args.series:
        cleared = clear_by_series(args.series)
        sys.exit(0 if cleared > 0 else 1)

    if args.set:
        cleared = clear_by_set_name(args.set)
        sys.exit(0 if cleared > 0 else 1)

    if args.set_id:
        success = clear_by_set_id(args.set_id)
        sys.exit(0 if success else 1)

    parser.print_help()
    sys.exit(1)


if __name__ == "__main__":
    main()
