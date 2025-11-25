"""
Interactive terminal mode for browsing cards.
"""

import re
from typing import Optional

from prompt_toolkit import PromptSession

from pkm_lookup.config.constants import Colors
from pkm_lookup.api.client import TCGPriceLookup
from pkm_lookup.display.formatter import display_card, display_results, display_global_results
from pkm_lookup.search.global_search import global_card_search, global_term_search
from pkm_lookup.utils.series import find_set, list_sets, detect_set_series, filter_sets_by_series
from pkm_lookup.utils.parsing import parse_series_filter


class InteractiveMode:
    """Interactive terminal mode for browsing cards."""

    def __init__(self, lookup: TCGPriceLookup, set_name: str, page_size: int = 20):
        self.lookup = lookup
        self.set_name = set_name
        self.session = PromptSession()
        self.page_size = page_size
        self.current_page = 0

    def show_page(self, page_num: Optional[int] = None) -> None:
        """Shows a page of cards with names and numbers."""
        if page_num is not None:
            self.current_page = page_num

        total_cards = len(self.lookup.sorted_products)
        total_pages = (total_cards + self.page_size - 1) // self.page_size

        if self.current_page < 0:
            self.current_page = 0
        if self.current_page >= total_pages:
            self.current_page = max(0, total_pages - 1)

        start_idx = self.current_page * self.page_size
        end_idx = min(start_idx + self.page_size, total_cards)

        print("\n" + "=" * 80)
        print(f"{Colors.CYAN}{Colors.BOLD}Page {self.current_page + 1}/{total_pages} - {self.set_name}{Colors.END}")
        print("=" * 80)

        for i in range(start_idx, end_idx):
            product = self.lookup.sorted_products[i]
            match = re.search(r'([A-Za-z0-9]+/[A-Za-z0-9]+)', product.name)
            card_num = match.group(1) if match else "N/A"
            print(f"{Colors.YELLOW}{i+1:4d}.{Colors.END} [{Colors.MAGENTA}{card_num:^8s}{Colors.END}] {product.name}")

        print("=" * 80)
        print(f"{Colors.BLUE}Showing cards {start_idx + 1}-{end_idx} of {total_cards}{Colors.END}")

    def run(self) -> None:
        """Runs the interactive terminal interface."""
        self._print_welcome()

        if self.lookup.sorted_products:
            self.show_page(0)

        while True:
            try:
                user_input = self.session.prompt("\n> ").strip()

                if not user_input:
                    continue

                if self._handle_command(user_input):
                    break

            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except EOFError:
                print("\nGoodbye!")
                break

    def _print_welcome(self) -> None:
        """Prints the welcome message and help."""
        print("\n" + "=" * 80)
        print(f"{Colors.CYAN}{Colors.BOLD}Interactive Mode - {self.set_name}{Colors.END}")
        print("=" * 80)
        print(f"\n{Colors.YELLOW}Commands:{Colors.END}")
        print(f"  {Colors.GREEN}/list{Colors.END} or {Colors.GREEN}l{Colors.END}     - Show current page of cards")
        print(f"  {Colors.GREEN}/next{Colors.END} or {Colors.GREEN}n{Colors.END}     - Show next page")
        print(f"  {Colors.GREEN}/prev{Colors.END} or {Colors.GREEN}p{Colors.END}     - Show previous page")
        print(f"  {Colors.GREEN}/page <num>{Colors.END}    - Jump to specific page")
        print(f"  {Colors.GREEN}/card <num>{Colors.END}    - Show details for card number")
        print(f"  {Colors.GREEN}/search <term>{Colors.END} - Search for cards by name in current set")
        print(f"  {Colors.GREEN}/global <card#> [--series XX]{Colors.END} - Search card number across all/filtered sets")
        print(f"  {Colors.GREEN}/gterm <term> [--series XX]{Colors.END}  - Search card name across all/filtered sets")
        print(f"  {Colors.GREEN}/series{Colors.END}        - List all valid series codes")
        print(f"  {Colors.GREEN}/load <set>{Colors.END}    - Load a different set")
        print(f"  {Colors.GREEN}/sets{Colors.END}          - List all available sets")
        print(f"  {Colors.GREEN}/clear{Colors.END}         - Clear cache for current set")
        print(f"  {Colors.GREEN}/help{Colors.END} or {Colors.GREEN}h{Colors.END}     - Show this help")
        print(f"  {Colors.GREEN}/quit{Colors.END} or {Colors.GREEN}q{Colors.END}     - Exit (Ctrl+C also works)")
        print("\n" + "=" * 80)

    def _handle_command(self, user_input: str) -> bool:
        """Handles a command. Returns True if should exit."""
        if user_input.lower() in ['/quit', 'q', '/q', 'quit']:
            print("Goodbye!")
            return True

        elif user_input.lower() in ['/help', 'h', '/h', 'help']:
            self._print_welcome()

        elif user_input.lower() in ['/list', 'l', '/l', 'list']:
            self.show_page()

        elif user_input.lower() in ['/next', 'n', '/n', 'next']:
            self.current_page += 1
            self.show_page()

        elif user_input.lower() in ['/prev', 'p', '/p', 'prev']:
            self.current_page -= 1
            self.show_page()

        elif user_input.lower().startswith('/page '):
            try:
                page_num = int(user_input[6:].strip()) - 1
                self.show_page(page_num)
            except ValueError:
                print("Invalid page number. Use /page <number>")

        elif user_input.lower().startswith('/card '):
            try:
                card_idx = int(user_input[6:].strip()) - 1
                if 0 <= card_idx < len(self.lookup.sorted_products):
                    product = self.lookup.sorted_products[card_idx]
                    display_card(product, self.lookup.prices)
                else:
                    print(f"Invalid card number. Must be 1-{len(self.lookup.sorted_products)}")
            except ValueError:
                print("Invalid card number. Use /card <number>")

        elif user_input.lower().startswith('/search '):
            search_term = user_input[8:].strip()
            if search_term:
                results = self.lookup.search(search_term)
                display_results(results)

        elif user_input.lower().startswith('/global '):
            command_str = user_input[8:].strip()
            if command_str:
                try:
                    card_num, series_filter = parse_series_filter(command_str)
                    results = global_card_search(card_num, use_cache=True, series_filter=series_filter)
                    display_global_results(results)
                except KeyboardInterrupt:
                    print(f"\n{Colors.YELLOW}Search interrupted by user{Colors.END}")
                except Exception as e:
                    print(f"{Colors.RED}Error: {e}{Colors.END}")

        elif user_input.lower().startswith('/gterm '):
            command_str = user_input[7:].strip()
            if command_str:
                try:
                    search_term, series_filter = parse_series_filter(command_str)
                    global_term_search(search_term, use_cache=True, series_filter=series_filter)
                except KeyboardInterrupt:
                    print(f"\n{Colors.YELLOW}Search interrupted by user{Colors.END}")
                except Exception as e:
                    print(f"{Colors.RED}Error: {e}{Colors.END}")

        elif user_input.lower() == '/series':
            self._show_series_list()

        elif user_input.lower() == '/sets':
            list_sets()

        elif user_input.lower().startswith('/load '):
            set_identifier = user_input[6:].strip()
            if set_identifier:
                self._load_new_set(set_identifier)

        elif user_input.lower() == '/clear':
            self.lookup.cache.clear(self.lookup.group_id)
            print(f"Cache cleared for set {self.lookup.group_id}")

        else:
            print(f"Unknown command: {user_input}")
            print("Type /help to see available commands")

        return False

    def _show_series_list(self) -> None:
        """Shows all available series codes with set counts."""
        from pkm_lookup.config.constants import POKEMON_SETS

        print("\n" + "=" * 80)
        print(f"{Colors.CYAN}{Colors.BOLD}Available Series Codes:{Colors.END}\n")

        series_counts = {}
        for set_name in POKEMON_SETS.keys():
            series = detect_set_series(set_name)
            if series:
                series_counts[series] = series_counts.get(series, 0) + 1

        for series in sorted(series_counts.keys()):
            count = series_counts[series]
            print(f"  {Colors.GREEN}{series:8s}{Colors.END} - {count:3d} sets")

        print("\n" + "=" * 80)
        print(f"{Colors.YELLOW}Usage:{Colors.END}")
        print(f"  /global 103/094 --series SV")
        print(f"  /gterm \"baby shiny\" --series SWSH")
        print("=" * 80)

    def _load_new_set(self, set_identifier: str) -> None:
        """Loads a new set by name or ID."""
        from pkm_lookup.config.constants import POKEMON_SETS

        try:
            if set_identifier.isdigit():
                group_id = int(set_identifier)
                if group_id not in POKEMON_SETS.values():
                    print(f"Error: Set ID {group_id} not found. Use /sets to see available sets.")
                    return
            else:
                found_id = find_set(set_identifier)
                if found_id is None:
                    print(f"Error: Set '{set_identifier}' not found. Use /sets to see available sets.")
                    return
                group_id = found_id

            set_name = next((name for name, gid in POKEMON_SETS.items() if gid == group_id), f"Unknown ({group_id})")
            print(f"\nLoading set: {set_name} (ID: {group_id})")

            self.lookup = TCGPriceLookup(group_id)
            self.lookup.download_data()
            self.set_name = set_name
            self.current_page = 0

            if self.lookup.sorted_products:
                self.show_page(0)

        except Exception as e:
            print(f"Error loading set: {e}")
