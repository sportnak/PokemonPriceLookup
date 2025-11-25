"""
Utility functions for parsing card numbers and names.
"""

import re
from typing import Optional, Tuple


def extract_card_number(name: str) -> tuple:
    """
    Extracts card number from card name for sorting.
    Returns tuple for sorting (highest first for numeric, alphabetical for alphanumeric).
    Cards without numbers sort last.

    Examples:
        "Pikachu - 130/094" -> (0, -130, 94, "Pikachu - 130/094")
        "Pikachu - TG02/TG30" -> (1, "TG02", "TG30", "Pikachu - TG02/TG30")
    """
    match = re.search(r'([A-Za-z0-9]+)/([A-Za-z0-9]+)', name)
    if match:
        card_num_str = match.group(1)
        total_str = match.group(2)

        if card_num_str.isdigit() and total_str.isdigit():
            card_num = int(card_num_str)
            total = int(total_str)
            return (0, -card_num, total, name)
        else:
            return (1, card_num_str, total_str, name)

    return (2, "", 999999, name)


def parse_card_number(card_string: str) -> Optional[Tuple[Optional[str], Optional[str], bool]]:
    """
    Parses a card number string like '238/091', '/091', 'TG02/TG30', or '/TG30'.
    Returns (card_num, total, is_numeric) tuple.
    - If only /XXX provided, card_num is None.
    - is_numeric indicates if we should do numeric comparison (True) or string matching (False)
    Returns None if not a valid card number format.
    """
    match = re.match(r'^(\d+)?/(\d+)$', card_string.strip())
    if match:
        card_num = match.group(1) if match.group(1) else None
        total = match.group(2)
        return (card_num, total, True)

    match = re.match(r'^([A-Za-z0-9]+)?/([A-Za-z0-9]+)$', card_string.strip())
    if match:
        card_num = match.group(1) if match.group(1) else None
        total = match.group(2)
        return (card_num, total, False)

    return None


def parse_series_filter(command: str) -> Tuple[str, Optional[str]]:
    """
    Parses a command string to extract series filter if present.
    Returns (cleaned_command, series_filter) tuple.

    Examples:
        "/global 103/094 --series SV" -> ("103/094", "SV")
        "/gterm baby shiny --series SWSH" -> ("baby shiny", "SWSH")
        "/global 103/094" -> ("103/094", None)
    """
    parts = command.split('--series')
    if len(parts) == 2:
        cleaned = parts[0].strip()
        series = parts[1].strip().upper()
        return (cleaned, series)
    return (command.strip(), None)
