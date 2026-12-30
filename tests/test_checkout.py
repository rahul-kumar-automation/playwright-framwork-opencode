"""Checkout journey: customer information, order overview and confirmation."""

from __future__ import annotations

import pytest
from playwright.sync_api import Page, expect

from config.settings import settings
from pages.checkout_info_page import CheckoutInfoPage
from pages.inventory_page import InventoryPage
from testdata.products import BACKPACK, BIKE_LIGHT, ONESIE

CUSTOMER = {"first_name": "Ada", "last_name": "Lovelace", "postal_code": "SW1A 1AA"}


@pytest.fixture
def checkout_info_page(inventory_page: InventoryPage) -> CheckoutInfoPage:
    """Checkout step 1, reached with three products in the cart."""
    inventory_page.add_to_cart(BACKPACK).add_to_cart(BIKE_LIGHT).add_to_cart(ONESIE)
    return inventory_page.open_cart().checkout()


def test_checkout_requires_postal_code(checkout_info_page: CheckoutInfoPage, page: Page) -> None:
    incomplete_customer = {**CUSTOMER, "postal_code": ""}
    checkout_info_page.fill_customer_info(**incomplete_customer).click_continue()

    expect(checkout_info_page.error_message).to_contain_text("Postal Code is required")
    expect(page).to_have_url(settings.url("/checkout-step-one.html"))


def test_cancel_on_info_step_returns_to_cart(checkout_info_page: CheckoutInfoPage, page: Page) -> None:
    cart_page = checkout_info_page.cancel()

    expect(page).to_have_url(settings.url("/cart.html"))
    expect(cart_page.item_names).to_have_text([BACKPACK, BIKE_LIGHT, ONESIE])


def test_overview_lists_items_and_calculates_total(checkout_info_page: CheckoutInfoPage, page: Page) -> None:
    overview = checkout_info_page.fill_customer_info(**CUSTOMER).continue_to_overview()

    expect(page).to_have_url(settings.url("/checkout-step-two.html"))
    expect(overview.title).to_have_text("Checkout: Overview")
    expect(overview.item_names).to_have_text([BACKPACK, BIKE_LIGHT, ONESIE])

    subtotal = overview.subtotal()
    tax = overview.tax()
    total = overview.total()
    assert subtotal == pytest.approx(29.99 + 9.99 + 7.99)  # $47.97
    assert tax == pytest.approx(round(subtotal * 0.08, 2))  # 8% sales tax -> $3.84
    assert total == pytest.approx(subtotal + tax)  # $51.81
    expect(overview.total_label).to_have_text("Total: $51.81")


def test_cancel_on_overview_returns_to_catalogue(checkout_info_page: CheckoutInfoPage, page: Page) -> None:
    overview = checkout_info_page.fill_customer_info(**CUSTOMER).continue_to_overview()

    inventory_page = overview.cancel()

    expect(page).to_have_url(settings.url("/inventory.html"))
    expect(inventory_page.header.cart_badge).to_have_text("3")


@pytest.mark.smoke
@pytest.mark.e2e
def test_customer_can_complete_a_purchase(checkout_info_page: CheckoutInfoPage, page: Page) -> None:
    overview = checkout_info_page.fill_customer_info(**CUSTOMER).continue_to_overview()

    complete = overview.finish()

    expect(page).to_have_url(settings.url("/checkout-complete.html"))
    expect(complete.title).to_have_text("Checkout: Complete!")
    expect(complete.complete_header).to_have_text("Thank you for your order!")

    inventory_page = complete.back_to_products()

    expect(inventory_page.title).to_have_text("Products")
    expect(inventory_page.header.cart_badge).to_have_count(0)
