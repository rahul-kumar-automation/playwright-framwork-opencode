"""Shopping cart: contents, quantity, removal and navigation."""

from __future__ import annotations

import pytest
from playwright.sync_api import Page, expect

from config.settings import settings
from pages.cart_page import CartPage
from pages.inventory_page import InventoryPage
from testdata.products import BACKPACK, BIKE_LIGHT, ONESIE


@pytest.fixture
def cart_page(inventory_page: InventoryPage) -> CartPage:
    """An open cart holding three different products."""
    inventory_page.add_to_cart(BACKPACK).add_to_cart(BIKE_LIGHT).add_to_cart(ONESIE)
    return inventory_page.open_cart()


def test_cart_is_empty_after_login(inventory_page: InventoryPage) -> None:
    cart_page = inventory_page.open_cart()

    expect(cart_page.title).to_have_text("Your Cart")
    expect(cart_page.items).to_have_count(0)
    assert cart_page.header.cart_count() == 0


@pytest.mark.smoke
def test_cart_lists_added_products(cart_page: CartPage, page: Page) -> None:
    expect(page).to_have_url(settings.url("/cart.html"))
    expect(cart_page.title).to_have_text("Your Cart")
    expect(cart_page.item_names).to_have_text([BACKPACK, BIKE_LIGHT, ONESIE])
    assert cart_page.product_names() == [BACKPACK, BIKE_LIGHT, ONESIE]
    assert cart_page.quantities() == [1, 1, 1]
    assert cart_page.header.cart_count() == 3


def test_remove_product_from_cart(cart_page: CartPage) -> None:
    cart_page.remove(BIKE_LIGHT)

    expect(cart_page.item_names).to_have_text([BACKPACK, ONESIE])
    expect(cart_page.header.cart_badge).to_have_text("2")
    assert cart_page.quantities() == [1, 1]
    assert cart_page.header.cart_count() == 2


def test_continue_shopping_returns_to_catalogue_with_cart_intact(cart_page: CartPage, page: Page) -> None:
    inventory_page = cart_page.continue_shopping()

    expect(page).to_have_url(settings.url("/inventory.html"))
    expect(inventory_page.title).to_have_text("Products")
    expect(inventory_page.header.cart_badge).to_have_text("3")
