# Pokémon TCG Price Lookup Tool

A Python command-line tool for looking up Pokémon Trading Card Game prices from TCGPlayer. Features an interactive terminal interface with browsing, searching, and global card lookup across all sets.

## Features

- **Interactive Terminal Mode**: Browse cards with pagination and keyboard shortcuts
- **Search Within Sets**: Find cards by name in specific sets
- **Global Search**: Search card numbers or names across all Pokémon TCG sets
- **Series Filtering**: Filter searches by series (SV, SWSH, SM, XY, etc.)
- **Price Information**: View low, market, and high prices for all card variants
- **Smart Caching**: Automatically caches set data to minimize API calls
- **Comprehensive Set Coverage**: Supports 200+ Pokémon TCG sets from Base Set to current releases

## Installation

### Prerequisites

- Python 3.7 or higher
- pip package manager

### Setup

1. Clone or download this repository

2. Create a virtual environment (recommended):
```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
# OR
venv\Scripts\activate  # On Windows
```

3. Install required dependencies:
```bash
pip install requests prompt_toolkit
```

## Usage

### Interactive Mode

Launch the interactive browser to explore cards in a set:

```bash
# Browse most recent set
python3 tcg_price_lookup.py --interactive

# Browse specific set by name
python3 tcg_price_lookup.py --interactive --set "Evolving Skies"

# Browse specific set by ID
python3 tcg_price_lookup.py --interactive --set 2848
```

#### Interactive Commands

Once in interactive mode, use these commands:

- `/list` or `l` - Show current page of cards
- `/next` or `n` - Show next page
- `/prev` or `p` - Show previous page
- `/page <num>` - Jump to specific page number
- `/card <num>` - Show detailed pricing for card number
- `/search <term>` - Search cards by name in current set
- `/global <card#> [--series XX]` - Search card number across all sets
  - Examples: `/global 103/094`, `/global TG02/TG30 --series SV`
- `/gterm <term> [--series XX]` - Search card name across all sets
  - Examples: `/gterm baby shiny`, `/gterm Charizard --series SWSH`
- `/series` - List all valid series codes
- `/load <set>` - Load a different set
- `/sets` - List all available sets
- `/clear` - Clear cache for current set
- `/help` or `h` - Show help
- `/quit` or `q` - Exit (Ctrl+C also works)

### Command-Line Mode

Search for cards without entering interactive mode:

```bash
# Search in specific set
python3 tcg_price_lookup.py --set "Evolving Skies" --card "Rayquaza"

# Search card number across all sets
python3 tcg_price_lookup.py --global-search "238/091"

# Search card name across all sets
python3 tcg_price_lookup.py --global-term "baby shiny"

# Filter global search by series
python3 tcg_price_lookup.py --global-search "103/094" --filter-series SV
python3 tcg_price_lookup.py --global-term "Charizard" --filter-series SWSH
```

### Set Management

```bash
# List all available sets
python3 tcg_price_lookup.py --list-sets

# Clear all cached data
python3 tcg_price_lookup.py --clear-cache

# Disable caching (always fetch fresh data)
python3 tcg_price_lookup.py --no-cache --card "Pikachu"
```

## Cache Management Utility

The `clear_cache.py` script provides advanced cache management:

```bash
# List all cached sets with sizes
python3 clear_cache.py --list

# Clear all cache
python3 clear_cache.py --all

# Clear cache by series
python3 clear_cache.py --series SV      # All Scarlet & Violet sets
python3 clear_cache.py --series SWSH    # All Sword & Shield sets

# Clear cache by set name (partial match)
python3 clear_cache.py --set "Silver Tempest"

# Clear cache by set ID
python3 clear_cache.py --set-id 3170
```

### Supported Series Codes

- **SV** - Scarlet & Violet (2023-Present)
- **ME** - Mega Evolution (2024-Present)
- **SWSH** - Sword & Shield (2020-2023)
- **SM** - Sun & Moon (2017-2019)
- **XY** - XY (2013-2016)
- **BW** - Black & White (2011-2013)
- **HGSS** - HeartGold SoulSilver (2010-2011)
- **DP** - Diamond & Pearl (2007-2009)
- **EX** - EX Series (2003-2007)
- **ECARD** - e-Card Series (2002-2003)
- **NEO** - Neo Series (2000-2001)
- **GYM** - Gym Series (2000)
- **ORIGINAL** - Original Series (1999-2003)
- **POP** - POP Series (2004-2008)

## Data Source

Card data and pricing information is sourced from [tcgcsv.com](https://tcgcsv.com/), which provides TCGPlayer pricing data in CSV/JSON format.

## Project Structure

```
pkm/
├── tcg_price_lookup.py    # Main application
├── clear_cache.py         # Cache management utility
├── pokemon_sets.json      # Set name to ID mappings (optional)
└── venv/                  # Virtual environment (created during setup)
```

## Cache Location

Cached data is stored in:
```
~/.cache/tcg_price_lookup/
```

Each set is cached as a pickle file (`set_<id>.pkl`) to reduce API calls and improve performance.

## Technical Details

### Architecture

The tool consists of several key components:

- **TCGPriceLookup**: Core class that handles downloading and searching card data
- **SetCache**: Manages persistent caching of set data
- **InteractiveMode**: Provides the terminal-based interactive interface
- **CardProduct/CardPrice**: Data classes for card and pricing information

### Rate Limiting

The tool implements a 5-second delay between downloads when performing global searches to avoid overwhelming the TCGPlayer API.

### Card Number Parsing

The tool supports multiple card number formats:
- Numeric: `238/091`, `/091`
- Alphanumeric: `TG02/TG30`, `/TG30`
- Smart sorting: Numeric cards sorted numerically, alphanumeric sorted alphabetically

### Color-Coded Output

The terminal output uses ANSI color codes for improved readability:
- Cyan: Card names and headers
- Green: Low prices and positive information
- Yellow: Market prices and warnings
- Red: High prices and errors
- Magenta: Card variants/rarities
- Blue: Metadata and informational text

## Examples

### Example 1: Quick Price Check
```bash
python3 tcg_price_lookup.py --global-search "238/091"
```
Searches for card 238/091 across all sets and displays pricing.

### Example 2: Browse Recent Set
```bash
python3 tcg_price_lookup.py --interactive
```
Opens interactive mode for the most recent set, allowing you to browse cards page by page.

### Example 3: Find All Versions of a Card
```bash
python3 tcg_price_lookup.py --global-term "Charizard ex" --filter-series SV
```
Finds all Charizard ex cards in the Scarlet & Violet series.

### Example 4: Search Within Specific Set
```bash
python3 tcg_price_lookup.py --interactive --set "Evolving Skies"
# Then use: /search Rayquaza
```
Opens Evolving Skies set and searches for Rayquaza cards.

## Troubleshooting

### No data returned
- Check your internet connection
- The tcgcsv.com API may be temporarily unavailable
- Try clearing cache: `python3 tcg_price_lookup.py --clear-cache`

### Slow performance on global searches
- Global searches require downloading data for multiple sets
- First run will be slower; subsequent runs use cached data
- Use series filters to narrow searches: `--filter-series SV`

### Import errors
- Ensure you've activated the virtual environment
- Reinstall dependencies: `pip install requests prompt_toolkit`

## Contributing

This is a personal utility tool, but suggestions and improvements are welcome.

## License

This tool is provided as-is for personal use. TCGPlayer and Pokémon TCG are trademarks of their respective owners.

## Disclaimer

This tool is not affiliated with or endorsed by TCGPlayer or The Pokémon Company. Price data is provided by tcgcsv.com and may not reflect real-time TCGPlayer prices. Always verify prices on TCGPlayer.com before making purchases.
