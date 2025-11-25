"""
Utilities for detecting and filtering Pokemon TCG series.
"""

from typing import Optional, List, Tuple

from pkm_lookup.config.constants import POKEMON_SETS


def detect_set_series(set_name: str) -> Optional[str]:
    """
    Detects which series a set belongs to based on its name.
    Returns series code like 'SV', 'SWSH', 'SM', 'XY', 'ME', etc.
    """
    name_upper = set_name.upper()

    if any(x in name_upper for x in ['SV10', 'SV09', 'SV08', 'SV07', 'SV06', 'SV05', 'SV04', 'SV03', 'SV02', 'SV01',
                                      'SVE:', 'SV:', 'SCARLET & VIOLET', 'PALDEA', 'OBSIDIAN', 'TEMPORAL',
                                      'TWILIGHT', 'STELLAR', 'SURGING', 'PRISMATIC', 'DESTINED', 'JOURNEY',
                                      'BLACK BOLT', 'WHITE FLARE', 'SHROUDED']):
        return 'SV'

    if any(x in name_upper for x in ['ME01', 'ME02', 'MEE:', 'ME:', 'MEGA EVOLUTION']):
        return 'ME'

    if any(x in name_upper for x in ['SWSH12', 'SWSH11', 'SWSH10', 'SWSH09', 'SWSH08', 'SWSH07', 'SWSH06',
                                      'SWSH05', 'SWSH04', 'SWSH03', 'SWSH02', 'SWSH01', 'SWSH:', 'SWORD & SHIELD',
                                      'CROWN ZENITH', 'SILVER TEMPEST', 'LOST ORIGIN', 'ASTRAL RADIANCE',
                                      'BRILLIANT STARS', 'FUSION STRIKE', 'CELEBRATIONS', 'EVOLVING SKIES',
                                      'CHILLING REIGN', 'BATTLE STYLES', 'SHINING FATES', 'VIVID VOLTAGE',
                                      "CHAMPION'S PATH", 'DARKNESS ABLAZE', 'REBEL CLASH', 'POKEMON GO']):
        return 'SWSH'

    if any(x in name_upper for x in ['SM -', 'SM BASE', 'SM PROMO', 'SM TRAINER KIT', 'COSMIC ECLIPSE',
                                      'UNIFIED MINDS', 'UNBROKEN BONDS', 'TEAM UP', 'LOST THUNDER',
                                      'CELESTIAL STORM', 'FORBIDDEN LIGHT', 'ULTRA PRISM', 'CRIMSON INVASION',
                                      'SHINING LEGENDS', 'BURNING SHADOWS', 'GUARDIANS RISING', 'DETECTIVE PIKACHU',
                                      'DRAGON MAJESTY', 'HIDDEN FATES']):
        return 'SM'

    if any(x in name_upper for x in ['XY -', 'XY BASE', 'XY PROMO', 'XY TRAINER KIT', 'EVOLUTIONS', 'STEAM SIEGE',
                                      'FATES COLLIDE', 'BREAKPOINT', 'BREAKTHROUGH', 'ANCIENT ORIGINS',
                                      'ROARING SKIES', 'PRIMAL CLASH', 'PHANTOM FORCES', 'FURIOUS FISTS',
                                      'FLASHFIRE', 'GENERATIONS', 'DOUBLE CRISIS', 'KALOS']):
        return 'XY'

    if any(x in name_upper for x in ['BLACK AND WHITE', 'PLASMA', 'BOUNDARIES CROSSED', 'DRAGONS EXALTED',
                                      'DARK EXPLORERS', 'NEXT DESTINIES', 'NOBLE VICTORIES', 'EMERGING POWERS',
                                      'LEGENDARY TREASURES', 'BW TRAINER']):
        return 'BW'

    if any(x in name_upper for x in ['HEARTGOLD', 'SOULSILVER', 'HGSS', 'UNLEASHED', 'UNDAUNTED',
                                      'TRIUMPHANT', 'CALL OF LEGENDS']):
        return 'HGSS'

    if any(x in name_upper for x in ['DIAMOND AND PEARL', 'DP ', 'PLATINUM', 'STORMFRONT', 'LEGENDS AWAKENED',
                                      'MAJESTIC DAWN', 'GREAT ENCOUNTERS', 'SECRET WONDERS', 'MYSTERIOUS TREASURES',
                                      'ARCEUS', 'SUPREME VICTORS', 'RISING RIVALS']):
        return 'DP'

    if any(x in name_upper for x in ['EX ', 'POWER KEEPERS', 'DRAGON FRONTIERS', 'CRYSTAL GUARDIANS',
                                      'HOLON PHANTOMS', 'LEGEND MAKER', 'DELTA SPECIES', 'UNSEEN FORCES',
                                      'EMERALD', 'DEOXYS', 'TEAM ROCKET RETURNS', 'FIRERED', 'LEAFGREEN',
                                      'HIDDEN LEGENDS', 'TEAM MAGMA', 'TEAM AQUA', 'DRAGON', 'SANDSTORM',
                                      'RUBY AND SAPPHIRE']):
        return 'EX'

    if any(x in name_upper for x in ['SKYRIDGE', 'AQUAPOLIS', 'EXPEDITION', 'E-READER']):
        return 'ECARD'

    if any(x in name_upper for x in ['NEO DESTINY', 'NEO REVELATION', 'NEO DISCOVERY', 'NEO GENESIS']):
        return 'NEO'

    if any(x in name_upper for x in ['GYM CHALLENGE', 'GYM HEROES']):
        return 'GYM'

    if any(x in name_upper for x in ['BASE SET', 'JUNGLE', 'FOSSIL', 'TEAM ROCKET', 'BASE SET 2',
                                      'LEGENDARY COLLECTION', 'SOUTHERN ISLANDS']):
        return 'ORIGINAL'

    if 'POP SERIES' in name_upper:
        return 'POP'

    return None


def filter_sets_by_series(series_filter: str) -> List[Tuple[str, int]]:
    """
    Filters POKEMON_SETS to only include sets from the specified series.
    Returns list of (set_name, group_id) tuples sorted by group_id descending.

    Args:
        series_filter: Series code like 'SV', 'SWSH', 'SM', 'XY', etc.
    """
    series_upper = series_filter.upper()
    filtered = []

    for set_name, group_id in POKEMON_SETS.items():
        set_series = detect_set_series(set_name)
        if set_series == series_upper:
            filtered.append((set_name, group_id))

    return sorted(filtered, key=lambda x: x[1], reverse=True)


def find_set(search_term: str) -> Optional[int]:
    """Finds a set by partial name match."""
    search_lower = search_term.lower()
    matches = []

    for name, group_id in POKEMON_SETS.items():
        if search_lower in name.lower():
            matches.append((name, group_id))

    if not matches:
        return None

    if len(matches) == 1:
        return matches[0][1]

    print(f"\nMultiple sets match '{search_term}':")
    for name, group_id in matches:
        print(f"  {group_id:5d} - {name}")
    print("\nPlease be more specific.")
    return None


def list_sets():
    """Lists all available Pokemon TCG sets."""
    print("\nAvailable Pokemon TCG Sets (oldest to newest):")
    print("=" * 80)

    sorted_sets = sorted(POKEMON_SETS.items(), key=lambda x: x[1])
    for name, group_id in sorted_sets:
        print(f"  {group_id:5d} - {name}")

    print("=" * 80)
