#!/usr/bin/env python3
"""
TCGPlayer Card Price Lookup Tool - Refactored
Interactive terminal interface for browsing Pokemon TCG cards with pricing.
"""

import argparse
import sys

import requests

from pkm_lookup.config import POKEMON_SETS, DEFAULT_SET_ID, Colors
from pkm_lookup.api import TCGPriceLookup
from pkm_lookup.cache import SetCache
from pkm_lookup.display import display_global_results, display_results
from pkm_lookup.search import global_card_search, global_term_search
from pkm_lookup.utils import find_set, list_sets
from pkm_lookup.interactive import InteractiveMode


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(
        description="TCGPlayer Pokemon Card Price Lookup Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --interactive
  %(prog)s --interactive --set "Evolving Skies"
  %(prog)s --card "Charizard"
  %(prog)s --set "Evolving Skies" --card "Rayquaza"
  %(prog)s --set 2848 --card "Umbreon"
  %(prog)s --global-search "238/091"
  %(prog)s --global-search "/091"
  %(prog)s --global-search "TG02/TG30"
  %(prog)s --global-term "baby shiny"
  %(prog)s --global-term "Charizard VMAX"
  %(prog)s --list-sets
  %(prog)s --clear-cache
        """
    )

    parser.add_argument('--card', '-c', type=str, help='Card name to search for (non-interactive mode)')
    parser.add_argument('--set', '-s', type=str, help='Set name or group ID (defaults to most recent set)')
    parser.add_argument('--global-search', '-g', type=str, help='Search for card by number across all sets')
    parser.add_argument('--global-term', '-t', type=str, help='Search for cards by name across all sets')
    parser.add_argument('--filter-series', '-f', type=str, help='Filter global searches to specific series')
    parser.add_argument('--list-sets', '-l', action='store_true', help='List all available sets')
    parser.add_argument('--interactive', '-i', action='store_true', help='Start interactive terminal mode')
    parser.add_argument('--no-cache', action='store_true', help='Disable caching')
    parser.add_argument('--clear-cache', action='store_true', help='Clear all cached data')

    args = parser.parse_args()

    if args.clear_cache:
        cache = SetCache()
        cache.clear()
        print("All cache data cleared.")
        return

    if args.list_sets:
        list_sets()
        return

    if args.global_search:
        try:
            results = global_card_search(args.global_search, use_cache=not args.no_cache, series_filter=args.filter_series)
            display_global_results(results)
        except Exception as e:
            print(f"{Colors.RED}Error: {e}{Colors.END}", file=sys.stderr)
            sys.exit(1)
        return

    if args.global_term:
        try:
            global_term_search(args.global_term, use_cache=not args.no_cache, series_filter=args.filter_series)
        except Exception as e:
            print(f"{Colors.RED}Error: {e}{Colors.END}", file=sys.stderr)
            sys.exit(1)
        return

    group_id = DEFAULT_SET_ID

    if args.set:
        if args.set.isdigit():
            group_id = int(args.set)
            if group_id not in POKEMON_SETS.values():
                print(f"Error: Set ID {group_id} not found. Use --list-sets to see available sets.", file=sys.stderr)
                sys.exit(1)
        else:
            found_id = find_set(args.set)
            if found_id is None:
                print(f"Error: Set '{args.set}' not found. Use --list-sets to see available sets.", file=sys.stderr)
                sys.exit(1)
            group_id = found_id

    set_name = next((name for name, gid in POKEMON_SETS.items() if gid == group_id), f"Unknown ({group_id})")

    try:
        lookup = TCGPriceLookup(group_id, use_cache=not args.no_cache)
        lookup.download_data()

        if args.interactive:
            interactive = InteractiveMode(lookup, set_name)
            interactive.run()
        elif args.card:
            print(f"Searching set: {set_name} (ID: {group_id})")
            print(f"\nSearching for: '{args.card}'...")
            results = lookup.search(args.card)
            display_results(results)
        else:
            parser.error("Either --interactive, --card, --global-search, --global-term, --list-sets, or --clear-cache is required")

    except requests.RequestException as e:
        print(f"Error downloading data: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
