"""
Global search functionality across all Pokemon TCG sets.
"""

import re
import time
from typing import Dict, List, Optional

from pkm_lookup.config.constants import POKEMON_SETS, Colors
from pkm_lookup.api.client import TCGPriceLookup
from pkm_lookup.cache.manager import SetCache
from pkm_lookup.utils.parsing import parse_card_number
from pkm_lookup.utils.series import filter_sets_by_series
from pkm_lookup.display.formatter import display_progressive_result


def global_card_search(card_identifier: str, use_cache: bool = True, series_filter: Optional[str] = None) -> List[Dict]:
    """
    Searches across all sets for a card by number (e.g., '238/091', '/091', 'TG02/TG30', '/TG30').
    Searches from highest group ID to lowest.
    Adds 5 second pause between downloads to avoid rate limiting.

    Args:
        card_identifier: Card number to search for
        use_cache: Whether to use cached data
        series_filter: Optional series filter (e.g., 'SV', 'SWSH', 'SM', 'XY')
    """
    parsed = parse_card_number(card_identifier)
    if not parsed:
        print(f"{Colors.RED}Invalid card number format. Use format like '238/091', '/091', 'TG02/TG30', or '/TG30'{Colors.END}")
        return []

    card_num, total, is_numeric = parsed

    series_msg = f" in {series_filter.upper()} series" if series_filter else ""

    if card_num is None:
        if is_numeric:
            search_pattern = f'/{int(total):03d}'
            print(f"{Colors.CYAN}Searching for cards from sets with /{int(total):03d}{series_msg}...{Colors.END}")
        else:
            search_pattern = f'/{total}'
            print(f"{Colors.CYAN}Searching for cards from sets with /{total}{series_msg}...{Colors.END}")
    else:
        if is_numeric:
            search_pattern = f'{int(card_num):03d}/{int(total):03d}'
            print(f"{Colors.CYAN}Searching for card {int(card_num):03d}/{int(total):03d}{series_msg}...{Colors.END}")
        else:
            search_pattern = f'{card_num}/{total}'
            print(f"{Colors.CYAN}Searching for card {card_num}/{total}{series_msg}...{Colors.END}")

    if series_filter:
        sorted_sets = filter_sets_by_series(series_filter)
        if not sorted_sets:
            print(f"{Colors.RED}No sets found for series '{series_filter}'. Valid series: SV, ME, SWSH, SM, XY, BW, HGSS, DP, EX, ECARD, NEO, GYM, ORIGINAL, POP{Colors.END}")
            return []
        print(f"{Colors.BLUE}Filtering to {len(sorted_sets)} sets in {series_filter.upper()} series{Colors.END}")
    else:
        sorted_sets = sorted(POKEMON_SETS.items(), key=lambda x: x[1], reverse=True)

    results = []
    cache = SetCache()

    for set_name, group_id in sorted_sets:
        needs_download = not cache.is_cached(group_id)

        if needs_download:
            print(f"{Colors.YELLOW}Checking {set_name} (ID: {group_id})...{Colors.END}")

        try:
            lookup = TCGPriceLookup(group_id, use_cache=use_cache)
            lookup.download_data()

            for product in lookup.products.values():
                if card_num is None:
                    if is_numeric:
                        pattern = f'/{int(total):03d}|/{int(total)}'
                    else:
                        pattern = f'/{total}'

                    if re.search(pattern, product.name, re.IGNORECASE):
                        price_variants = lookup.prices.get(product.product_id, [])
                        results.append(_build_result_dict(set_name, group_id, product, price_variants))
                else:
                    if is_numeric:
                        pattern = rf'{int(card_num):03d}/{int(total):03d}|{int(card_num)}/{int(total)}'
                    else:
                        pattern = rf'{re.escape(card_num)}/{re.escape(total)}'

                    if re.search(pattern, product.name, re.IGNORECASE):
                        price_variants = lookup.prices.get(product.product_id, [])
                        results.append(_build_result_dict(set_name, group_id, product, price_variants))

            if results and card_num is not None:
                break

            if needs_download:
                print(f"{Colors.BLUE}Pausing 5 seconds to avoid rate limiting...{Colors.END}")
                time.sleep(5)

        except Exception as e:
            print(f"{Colors.RED}Error searching {set_name}: {e}{Colors.END}")
            continue

    return results


def global_term_search(search_term: str, use_cache: bool = True, series_filter: Optional[str] = None) -> List[Dict]:
    """
    Searches across all sets for cards matching a search term (e.g., 'baby shiny', 'Charizard').
    Displays results progressively as sets are loaded.
    Searches from highest group ID to lowest.
    Adds 5 second pause between downloads to avoid rate limiting.

    Args:
        search_term: Term to search for in card names
        use_cache: Whether to use cached data
        series_filter: Optional series filter (e.g., 'SV', 'SWSH', 'SM', 'XY')
    """
    search_lower = search_term.lower()
    series_msg = f" in {series_filter.upper()} series" if series_filter else " across all sets"
    print(f"{Colors.CYAN}Searching for '{search_term}'{series_msg}...{Colors.END}\n")
    print("=" * 80)

    if series_filter:
        sorted_sets = filter_sets_by_series(series_filter)
        if not sorted_sets:
            print(f"{Colors.RED}No sets found for series '{series_filter}'. Valid series: SV, ME, SWSH, SM, XY, BW, HGSS, DP, EX, ECARD, NEO, GYM, ORIGINAL, POP{Colors.END}")
            return []
        print(f"{Colors.BLUE}Filtering to {len(sorted_sets)} sets in {series_filter.upper()} series{Colors.END}\n")
    else:
        sorted_sets = sorted(POKEMON_SETS.items(), key=lambda x: x[1], reverse=True)

    results = []
    cache = SetCache()
    total_results = 0

    for set_name, group_id in sorted_sets:
        needs_download = not cache.is_cached(group_id)

        if needs_download:
            print(f"\n{Colors.YELLOW}Checking {set_name} (ID: {group_id})...{Colors.END}")

        try:
            lookup = TCGPriceLookup(group_id, use_cache=use_cache)
            lookup.download_data()

            set_results = []
            for product in lookup.products.values():
                if search_lower in product.name.lower() or search_lower in product.clean_name.lower():
                    price_variants = lookup.prices.get(product.product_id, [])
                    result = _build_result_dict(set_name, group_id, product, price_variants)
                    set_results.append(result)

            if set_results:
                for i, result in enumerate(set_results):
                    display_progressive_result(result, set_name, group_id, i == 0)
                    results.append(result)
                    total_results += 1

            if needs_download and set_results:
                print(f"\n{Colors.BLUE}Found {len(set_results)} card(s) in this set. Total so far: {total_results}{Colors.END}")
                print(f"{Colors.BLUE}Pausing 5 seconds before checking next set...{Colors.END}")
                time.sleep(5)
            elif needs_download:
                time.sleep(5)

        except Exception as e:
            print(f"{Colors.RED}Error searching {set_name}: {e}{Colors.END}")
            continue

    print("\n" + "=" * 80)
    if total_results > 0:
        print(f"{Colors.GREEN}{Colors.BOLD}Search complete! Found {total_results} card(s) across {len(set([r['set_id'] for r in results]))} set(s).{Colors.END}")
    else:
        print(f"{Colors.RED}No cards found matching your search.{Colors.END}")
    print("=" * 80)

    return results


def _build_result_dict(set_name: str, group_id: int, product, price_variants: List) -> Dict:
    """Helper function to build a result dictionary."""
    return {
        'set_name': set_name,
        'set_id': group_id,
        'product_id': product.product_id,
        'name': product.name,
        'clean_name': product.clean_name,
        'image_url': product.image_url,
        'is_presale': product.is_presale,
        'released_on': product.released_on,
        'rarity': product.rarity,
        'prices': [
            {
                'subtype': price.subtype_name,
                'low': price.low_price,
                'mid': price.mid_price,
                'high': price.high_price,
                'market': price.market_price,
                'direct_low': price.direct_low_price
            }
            for price in price_variants
        ]
    }
