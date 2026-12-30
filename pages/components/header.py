"""Component object for the shop header that appears on every authenticated page."""

from __future__ import annotations

from playwright.sync_api import Page

from utils.logger import get_logger


class HeaderComponent:
    """Burger menu (logout), cart link and cart badge shared by shop pages.

    Components are not pages: they do not navigate on their own and are
    composed into page objects (``self.header = HeaderComponent(page)``).
    """

    def __init__(self, page: Page) -> None:
        self.page = page
        self.logger = get_logger(type(self).__name__)
        # data-test="open-menu" sits on the icon inside this button, so target
        # the button itself to receive the click.
        self.menu_button = page.locator("#react-burger-menu-btn")
        self.logout_link = page.get_by_test_id("logout-sidebar-link")
        self.cart_link = page.get_by_test_id("shopping-cart-link")
        self.cart_badge = page.get_by_test_id("shopping-cart-badge")

    def cart_count(self) -> int:
        """Items in the cart; the badge is not rendered when the cart is empty."""
        if self.cart_badge.count() == 0:
            return 0
        return int(self.cart_badge.inner_text().strip())

    def open_cart(self) -> None:
        self.logger.info("Open cart from header")
        self.cart_link.click()

    def logout(self) -> None:
        self.logger.info("Log out via burger menu")
        self.menu_button.click()
        self.logout_link.click()
