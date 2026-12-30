"""Checkout step 1: customer information form (``/checkout-step-one.html``)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage
from pages.components import HeaderComponent

if TYPE_CHECKING:
    from pages.cart_page import CartPage
    from pages.checkout_overview_page import CheckoutOverviewPage


class CheckoutInfoPage(BasePage):
    PATH = "/checkout-step-one.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.header = HeaderComponent(page)
        self.title = page.get_by_test_id("title")
        self.first_name_input = page.get_by_test_id("firstName")
        self.last_name_input = page.get_by_test_id("lastName")
        self.postal_code_input = page.get_by_test_id("postalCode")
        self.continue_button = page.get_by_test_id("continue")
        self.cancel_button = page.get_by_test_id("cancel")
        self.error_message = page.get_by_test_id("error")

    @property
    def _ready_element(self) -> Locator:
        return self.first_name_input

    def fill_customer_info(self, first_name: str, last_name: str, postal_code: str) -> "CheckoutInfoPage":
        """Fill the form. No validation is implied; see :meth:`click_continue`."""
        self.fill(self.first_name_input, first_name, "first name input")
        self.fill(self.last_name_input, last_name, "last name input")
        self.fill(self.postal_code_input, postal_code, "postal code input")
        return self

    def click_continue(self) -> "CheckoutInfoPage":
        """Submit the form without assuming it was accepted (inspect ``error_message``)."""
        self.click(self.continue_button, "'Continue' button")
        return self

    def continue_to_overview(self) -> "CheckoutOverviewPage":
        """Submit valid customer information and return checkout step 2."""
        from pages.checkout_overview_page import CheckoutOverviewPage

        self.click_continue()
        return CheckoutOverviewPage(self.page).wait_until_loaded()

    def cancel(self) -> "CartPage":
        from pages.cart_page import CartPage

        self.click(self.cancel_button, "'Cancel' button")
        return CartPage(self.page).wait_until_loaded()
