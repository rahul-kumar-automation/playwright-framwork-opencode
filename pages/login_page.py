"""Login screen (``/``)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage

if TYPE_CHECKING:
    # Cross-page imports live under TYPE_CHECKING and are imported inside the
    # methods that navigate, which keeps page objects free of circular imports.
    from pages.inventory_page import InventoryPage


class LoginPage(BasePage):
    PATH = "/"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.username_input = page.get_by_test_id("username")
        self.password_input = page.get_by_test_id("password")
        self.login_button = page.get_by_test_id("login-button")
        self.error_message = page.get_by_test_id("error")

    @property
    def _ready_element(self) -> Locator:
        return self.username_input

    def open(self) -> "LoginPage":
        self.goto(self.PATH)
        return self.wait_until_loaded()

    def enter_username(self, username: str) -> "LoginPage":
        self.fill(self.username_input, username, "username input")
        return self

    def enter_password(self, password: str) -> "LoginPage":
        self.fill(self.password_input, password, "password input", secret=True)
        return self

    def submit(self) -> "LoginPage":
        """Click Login without assuming the outcome, so failed logins can be inspected."""
        self.click(self.login_button, "'Login' button")
        return self

    def login(self, username: str, password: str) -> "InventoryPage":
        """Log in with credentials expected to be accepted and return the Products page."""
        from pages.inventory_page import InventoryPage

        self.enter_username(username).enter_password(password).submit()
        return InventoryPage(self.page).wait_until_loaded()
