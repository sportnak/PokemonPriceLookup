"""
TCGPlayer API client for fetching card data.
"""

import requests
from typing import Dict, List

from pkm_lookup.config.constants import BASE_URL
from pkm_lookup.models.card import CardProduct, CardPrice
from pkm_lookup.cache.manager import SetCache
from pkm_lookup.utils.parsing import extract_card_number


class TCGPriceLookup:
    """Handles downloading and searching TCGPlayer card data."""

    def __init__(self, group_id: int, use_cache: bool = True):
        self.group_id = group_id
        self.use_cache = use_cache
        self.cache = SetCache()
        self.products: Dict[int, CardProduct] = {}
        self.prices: Dict[int, List[CardPrice]] = {}
        self.current_index = 0
        self.sorted_products: List[CardProduct] = []

    def download_data(self) -> None:
        """Downloads product and price data from TCGPlayer or loads from cache."""
        if self.use_cache and self.cache.is_cached(self.group_id):
            print(f"Loading set {self.group_id} from cache...")
            cached_data = self.cache.load(self.group_id)
            if cached_data:
                self.products, self.prices = cached_data
                self.sorted_products = sorted(
                    self.products.values(),
                    key=lambda x: extract_card_number(x.name)
                )
                print(f"Loaded {len(self.products)} products from cache.")
                return

        products_url = f"{BASE_URL}/{self.group_id}/products"
        prices_url = f"{BASE_URL}/{self.group_id}/prices"

        print(f"Downloading product data for set {self.group_id}...")
        products_response = requests.get(products_url)
        products_response.raise_for_status()
        products_data = products_response.json()

        print("Downloading price data...")
        prices_response = requests.get(prices_url)
        prices_response.raise_for_status()
        prices_data = prices_response.json()

        self._load_products(products_data.get('results', []))
        self._load_prices(prices_data.get('results', []))
        self.sorted_products = sorted(
            self.products.values(),
            key=lambda x: extract_card_number(x.name)
        )

        if self.use_cache:
            print("Caching set data...")
            self.cache.save(self.group_id, self.products, self.prices)

        print(f"Loaded {len(self.products)} products with pricing data.")

    def _load_products(self, data: List[Dict]) -> None:
        """Loads product data into memory."""
        for item in data:
            presale_info = item.get('presaleInfo')
            if not isinstance(presale_info, dict):
                presale_info = {}

            card_number = None
            rarity = None
            extended_data = item.get('extendedData', [])
            if extended_data:
                for field in extended_data:
                    if field.get('name') == 'Number':
                        card_number = field.get('value')
                    elif field.get('name') == 'Rarity':
                        rarity = field.get('value')

            name = item['name']
            if card_number and card_number not in name:
                name = f"{name} - {card_number}"

            product = CardProduct(
                product_id=item['productId'],
                name=name,
                clean_name=item['cleanName'],
                category_id=item['categoryId'],
                group_id=item['groupId'],
                image_url=item['imageUrl'],
                is_presale=presale_info.get('isPresale', False),
                released_on=presale_info.get('releasedOn', ''),
                rarity=rarity
            )
            self.products[product.product_id] = product

    def _load_prices(self, data: List[Dict]) -> None:
        """Loads price data into memory."""
        for item in data:
            price = CardPrice(
                product_id=item['productId'],
                low_price=item.get('lowPrice'),
                mid_price=item.get('midPrice'),
                high_price=item.get('highPrice'),
                market_price=item.get('marketPrice'),
                direct_low_price=item.get('directLowPrice'),
                subtype_name=item.get('subTypeName', 'Normal')
            )

            if price.product_id not in self.prices:
                self.prices[price.product_id] = []
            self.prices[price.product_id].append(price)

    def search(self, search_term: str) -> List[Dict]:
        """
        Searches for cards matching the search term.
        Returns list of cards with their price data.
        """
        search_lower = search_term.lower()
        results = []

        for product_id, product in self.products.items():
            if search_lower in product.name.lower() or search_lower in product.clean_name.lower():
                price_variants = self.prices.get(product_id, [])

                results.append({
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
                })

        return results

    def next_card(self):
        """Returns the next card in the list."""
        if not self.sorted_products:
            return None
        self.current_index = (self.current_index + 1) % len(self.sorted_products)
        return self.sorted_products[self.current_index]

    def prev_card(self):
        """Returns the previous card in the list."""
        if not self.sorted_products:
            return None
        self.current_index = (self.current_index - 1) % len(self.sorted_products)
        return self.sorted_products[self.current_index]

    def current_card(self):
        """Returns the current card."""
        if not self.sorted_products:
            return None
        return self.sorted_products[self.current_index]
