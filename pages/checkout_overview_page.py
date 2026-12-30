"""Checkout step 2: order overview (``/checkout-step-two.html``)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage
from pages.components import HeaderComponent
from utils.helpers import parse_price

if TYPE_CHECKING:
    from pages.checkout_complete_page import CheckoutCompletePage
    from pages.inventory_page import InventoryPage


class CheckoutOverviewPage(BasePage):
    PATH = "/checkout-step-two.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.header = HeaderComponent(page)
        self.title = page.get_by_test_id("title")
        self.item_names = page.get_by_test_id("inventory-item-name")
        self.subtotal_label = page.get_by_test_id("subtotal-label")
        self.tax_label = page.get_by_test_id("tax-label")
        self.total_label = page.get_by_test_id("total-label")
        self.finish_button = page.get_by_test_id("finish")
        self.cancel_button = page.get_by_test_id("cancel")

    @property
    def _ready_element(self) -> Locator:
        return self.finish_button

    def product_names(self) -> list[str]:
        return self.get_texts(self.item_names)

    def subtotal(self) -> float:
        """Item total before tax, parsed from the ``Item total: $x`` label."""
        return parse_price(self.get_text(self.subtotal_label))

    def tax(self) -> float:
        """Tax amount, parsed from the ``Tax: $x`` label."""
        return parse_price(self.get_text(self.tax_label))

    def total(self) -> float:
        """Grand total, parsed from the ``Total: $x`` label."""
        return parse_price(self.get_text(self.total_label))

    def finish(self) -> "CheckoutCompletePage":
        from pages.checkout_complete_page import CheckoutCompletePage

        self.click(self.finish_button, "'Finish' button")
        return CheckoutCompletePage(self.page).wait_until_loaded()

    def cancel(self) -> "InventoryPage":
        from pages.inventory_page import InventoryPage

        self.click(self.cancel_button, "'Cancel' button")
        return InventoryPage(self.page).wait_until_loaded()
