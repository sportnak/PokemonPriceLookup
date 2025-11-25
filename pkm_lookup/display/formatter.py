"""
Display and formatting utilities for TCG card data.
"""

from typing import Dict, List, Optional

from pkm_lookup.config.constants import Colors
from pkm_lookup.models.card import CardProduct


def format_rarity_display(subtype: str, rarity: Optional[str] = None) -> str:
    """
    Formats the rarity/subtype for display, showing full rarity names.

    Args:
        subtype: The finish type (Normal, Reverse Holofoil, etc.)
        rarity: The rarity from extendedData (Ultra Rare, Secret Rare, etc.)

    Returns:
        Formatted string with full rarity name
    """
    if not rarity:
        return subtype

    subtype_lower = subtype.lower()

    if subtype != 'Normal' and 'holofoil' in subtype_lower and 'holo' not in rarity.lower():
        return f"{rarity} {subtype}"

    return rarity


def display_card(product: CardProduct, prices: Dict) -> None:
    """Displays a single card with its pricing."""
    print("\n" + "=" * 80)
    print(f"{Colors.CYAN}{Colors.BOLD}Card: {product.name}{Colors.END}")
    print(f"{Colors.BLUE}Product ID: {product.product_id}{Colors.END}")
    print(f"{Colors.BLUE}Image: {product.image_url}{Colors.END}")

    if product.is_presale:
        print(f"{Colors.RED}Status: PRESALE (Releases: {product.released_on}){Colors.END}")

    price_variants = prices.get(product.product_id, [])
    if price_variants:
        print(f"\n{Colors.YELLOW}Pricing:{Colors.END}")
        for price in price_variants:
            print(f"\n  [{Colors.MAGENTA}{price.subtype_name}{Colors.END}]")
            if price.low_price:
                print(f"    {Colors.GREEN}Low:{Colors.END}        ${price.low_price:.2f}")
            if price.mid_price:
                print(f"    {Colors.BLUE}Mid:{Colors.END}        ${price.mid_price:.2f}")
            if price.high_price:
                print(f"    {Colors.RED}High:{Colors.END}       ${price.high_price:.2f}")
            if price.market_price:
                print(f"    {Colors.YELLOW}Market:{Colors.END}     ${price.market_price:.2f}")
            if price.direct_low_price:
                print(f"    {Colors.CYAN}Direct Low:{Colors.END} ${price.direct_low_price:.2f}")
    else:
        print(f"\n{Colors.RED}No pricing data available.{Colors.END}")

    print("=" * 80)


def display_results(results: List[Dict]) -> None:
    """Displays search results in a compressed format."""
    if not results:
        print(f"{Colors.RED}No cards found matching your search.{Colors.END}")
        return

    print(f"\n{Colors.GREEN}{Colors.BOLD}Found {len(results)} card(s):{Colors.END}\n")
    print("=" * 80)

    for result in results:
        print(f"\n{Colors.CYAN}{Colors.BOLD}{result['name']}{Colors.END}")

        if result['prices']:
            for price_variant in result['prices']:
                rarity_display = format_rarity_display(
                    price_variant['subtype'],
                    result.get('rarity')
                )
                low = f"${price_variant['low']:.2f}" if price_variant['low'] else "N/A"
                market = f"${price_variant['market']:.2f}" if price_variant['market'] else "N/A"
                high = f"${price_variant['high']:.2f}" if price_variant['high'] else "N/A"

                print(f"  [{Colors.MAGENTA}{rarity_display:16s}{Colors.END}] "
                      f"Low: {Colors.GREEN}{low:>8s}{Colors.END} | "
                      f"Market: {Colors.YELLOW}{market:>8s}{Colors.END} | "
                      f"High: {Colors.RED}{high:>8s}{Colors.END}")
        else:
            print(f"  {Colors.RED}No pricing data available.{Colors.END}")

    print("=" * 80)


def display_global_results(results: List[Dict]) -> None:
    """Displays global search results with set information."""
    if not results:
        print(f"{Colors.RED}No cards found matching your search.{Colors.END}")
        return

    print(f"\n{Colors.GREEN}{Colors.BOLD}Found {len(results)} card(s) across {len(set([r['set_id'] for r in results]))} set(s):{Colors.END}\n")
    print("=" * 80)

    current_set = None
    for result in results:
        if result['set_id'] != current_set:
            current_set = result['set_id']
            print(f"\n{Colors.CYAN}{Colors.BOLD}>>> {result['set_name']} (ID: {result['set_id']}){Colors.END}")

        print(f"\n{Colors.CYAN}{result['name']}{Colors.END}")

        if result['prices']:
            for price_variant in result['prices']:
                rarity_display = format_rarity_display(
                    price_variant['subtype'],
                    result.get('rarity')
                )
                low = f"${price_variant['low']:.2f}" if price_variant['low'] else "N/A"
                market = f"${price_variant['market']:.2f}" if price_variant['market'] else "N/A"
                high = f"${price_variant['high']:.2f}" if price_variant['high'] else "N/A"

                print(f"  [{Colors.MAGENTA}{rarity_display:16s}{Colors.END}] "
                      f"Low: {Colors.GREEN}{low:>8s}{Colors.END} | "
                      f"Market: {Colors.YELLOW}{market:>8s}{Colors.END} | "
                      f"High: {Colors.RED}{high:>8s}{Colors.END}")
        else:
            print(f"  {Colors.RED}No pricing data available.{Colors.END}")

    print("=" * 80)


def display_progressive_result(result: Dict, set_name: str, set_id: int, is_first_in_set: bool) -> None:
    """Displays a single search result progressively as sets are loaded."""
    if is_first_in_set:
        print(f"\n{Colors.CYAN}{Colors.BOLD}>>> {set_name} (ID: {set_id}){Colors.END}")

    print(f"\n{Colors.CYAN}{result['name']}{Colors.END}")

    if result['prices']:
        for price_variant in result['prices']:
            rarity_display = format_rarity_display(
                price_variant['subtype'],
                result.get('rarity')
            )
            low = f"${price_variant['low']:.2f}" if price_variant['low'] else "N/A"
            market = f"${price_variant['market']:.2f}" if price_variant['market'] else "N/A"
            high = f"${price_variant['high']:.2f}" if price_variant['high'] else "N/A"

            print(f"  [{Colors.MAGENTA}{rarity_display:16s}{Colors.END}] "
                  f"Low: {Colors.GREEN}{low:>8s}{Colors.END} | "
                  f"Market: {Colors.YELLOW}{market:>8s}{Colors.END} | "
                  f"High: {Colors.RED}{high:>8s}{Colors.END}")
    else:
        print(f"  {Colors.RED}No pricing data available.{Colors.END}")
