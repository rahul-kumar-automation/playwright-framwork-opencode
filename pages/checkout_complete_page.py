"""Order confirmation (``/checkout-complete.html``)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage

if TYPE_CHECKING:
    from pages.inventory_page import InventoryPage


class CheckoutCompletePage(BasePage):
    PATH = "/checkout-complete.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.title = page.get_by_test_id("title")
        self.complete_header = page.get_by_test_id("complete-header")
        self.complete_text = page.get_by_test_id("complete-text")
        self.back_to_products_button = page.get_by_test_id("back-to-products")

    @property
    def _ready_element(self) -> Locator:
        return self.complete_header

    def back_to_products(self) -> "InventoryPage":
        from pages.inventory_page import InventoryPage

        self.click(self.back_to_products_button, "'Back to products' button")
        return InventoryPage(self.page).wait_until_loaded()
