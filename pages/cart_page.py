"""Shopping cart (``/cart.html``)."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage
from pages.components import HeaderComponent

if TYPE_CHECKING:
    from pages.checkout_info_page import CheckoutInfoPage
    from pages.inventory_page import InventoryPage


class CartPage(BasePage):
    PATH = "/cart.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.header = HeaderComponent(page)
        self.title = page.get_by_test_id("title")
        self.items = page.get_by_test_id("inventory-item")
        self.item_names = page.get_by_test_id("inventory-item-name")
        self.item_quantities = page.get_by_test_id("item-quantity")
        self.continue_shopping_button = page.get_by_test_id("continue-shopping")
        self.checkout_button = page.get_by_test_id("checkout")

    @property
    def _ready_element(self) -> Locator:
        # The Checkout button is rendered even when the cart is empty.
        return self.checkout_button

    def product_names(self) -> list[str]:
        return self.get_texts(self.item_names)

    def quantities(self) -> list[int]:
        return [int(text) for text in self.get_texts(self.item_quantities)]

    def remove(self, product_name: str) -> "CartPage":
        item = self._item(product_name)
        self.click(item.get_by_role("button", name="Remove"), f"'Remove' for {product_name!r}")
        item.wait_for(state="detached")
        return self

    def continue_shopping(self) -> "InventoryPage":
        from pages.inventory_page import InventoryPage

        self.click(self.continue_shopping_button, "'Continue Shopping' button")
        return InventoryPage(self.page).wait_until_loaded()

    def checkout(self) -> "CheckoutInfoPage":
        from pages.checkout_info_page import CheckoutInfoPage

        self.click(self.checkout_button, "'Checkout' button")
        return CheckoutInfoPage(self.page).wait_until_loaded()

    def _item(self, product_name: str) -> Locator:
        """Locate the cart row whose product name matches ``product_name`` exactly."""
        exact_name = self.page.get_by_test_id("inventory-item-name").filter(
            has_text=re.compile(rf"^{re.escape(product_name)}$")
        )
        return self.items.filter(has=exact_name)
