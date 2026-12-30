"""Product catalogue shown after login (``/inventory.html``)."""

from __future__ import annotations

import re
from enum import Enum
from typing import TYPE_CHECKING

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage
from pages.components import HeaderComponent
from utils.helpers import parse_price

if TYPE_CHECKING:
    from pages.cart_page import CartPage
    from pages.login_page import LoginPage


class SortOption(str, Enum):
    """Values of the product sort dropdown."""

    NAME_A_TO_Z = "az"
    NAME_Z_TO_A = "za"
    PRICE_LOW_TO_HIGH = "lohi"
    PRICE_HIGH_TO_LOW = "hilo"


class InventoryPage(BasePage):
    PATH = "/inventory.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.header = HeaderComponent(page)
        self.title = page.get_by_test_id("title")
        self.inventory_list = page.get_by_test_id("inventory-list")
        self.items = page.get_by_test_id("inventory-item")
        self.item_names = page.get_by_test_id("inventory-item-name")
        self.item_prices = page.get_by_test_id("inventory-item-price")
        self.sort_dropdown = page.get_by_test_id("product-sort-container")

    @property
    def _ready_element(self) -> Locator:
        return self.inventory_list

    def product_names(self) -> list[str]:
        """Product names in the order they are currently displayed."""
        return self.get_texts(self.item_names)

    def product_prices(self) -> list[float]:
        """Product prices, in display order, as numbers."""
        return [parse_price(text) for text in self.get_texts(self.item_prices)]

    def sort_by(self, option: SortOption) -> "InventoryPage":
        self.logger.info("Sort products: %s", option.name.replace("_", " ").lower())
        self.sort_dropdown.select_option(option.value)
        return self

    def add_to_cart(self, product_name: str) -> "InventoryPage":
        item = self._item(product_name)
        self.click(
            item.get_by_role("button", name="Add to cart"),
            f"'Add to cart' for {product_name!r}",
        )
        # The button flips to "Remove" once React has committed the new cart
        # state, so waiting for it keeps the cart badge and cart page in sync.
        item.get_by_role("button", name="Remove").wait_for(state="visible")
        return self

    def remove_from_cart(self, product_name: str) -> "InventoryPage":
        item = self._item(product_name)
        self.click(item.get_by_role("button", name="Remove"), f"'Remove' for {product_name!r}")
        item.get_by_role("button", name="Add to cart").wait_for(state="visible")
        return self

    def open_cart(self) -> "CartPage":
        from pages.cart_page import CartPage

        self.header.open_cart()
        return CartPage(self.page).wait_until_loaded()

    def logout(self) -> "LoginPage":
        from pages.login_page import LoginPage

        self.header.logout()
        return LoginPage(self.page).wait_until_loaded()

    def _item(self, product_name: str) -> Locator:
        """Locate the product row whose name matches ``product_name`` exactly."""
        exact_name = self.page.get_by_test_id("inventory-item-name").filter(
            has_text=re.compile(rf"^{re.escape(product_name)}$")
        )
        return self.items.filter(has=exact_name)
