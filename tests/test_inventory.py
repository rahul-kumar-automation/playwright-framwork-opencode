"""Product catalogue: listing, sorting and cart badge updates."""

from __future__ import annotations

import pytest
from playwright.sync_api import expect

from pages.inventory_page import InventoryPage, SortOption
from testdata.products import (
    ALL_PRICES,
    ALL_PRODUCTS,
    BACKPACK,
    BIKE_LIGHT,
    BOLT_T_SHIRT,
    FLEECE_JACKET,
    ONESIE,
    RED_T_SHIRT,
)


@pytest.mark.smoke
def test_catalogue_lists_every_product(inventory_page: InventoryPage) -> None:
    expect(inventory_page.title).to_have_text("Products")
    expect(inventory_page.item_names).to_have_text(ALL_PRODUCTS)
    expect(inventory_page.item_prices).to_have_text(ALL_PRICES)
    assert inventory_page.product_names() == ALL_PRODUCTS
    assert inventory_page.product_prices() == [29.99, 9.99, 15.99, 49.99, 7.99, 15.99]


@pytest.mark.parametrize(
    ("option", "expected_names"),
    [
        pytest.param(SortOption.NAME_A_TO_Z, ALL_PRODUCTS, id="name-a-to-z"),
        pytest.param(
            SortOption.NAME_Z_TO_A,
            [RED_T_SHIRT, ONESIE, FLEECE_JACKET, BOLT_T_SHIRT, BIKE_LIGHT, BACKPACK],
            id="name-z-to-a",
        ),
    ],
)
def test_sort_by_name(inventory_page: InventoryPage, option: SortOption, expected_names: list[str]) -> None:
    inventory_page.sort_by(option)

    expect(inventory_page.item_names).to_have_text(expected_names)


@pytest.mark.parametrize(
    ("option", "expected_prices"),
    [
        pytest.param(
            SortOption.PRICE_LOW_TO_HIGH,
            ["$7.99", "$9.99", "$15.99", "$15.99", "$29.99", "$49.99"],
            id="price-low-to-high",
        ),
        pytest.param(
            SortOption.PRICE_HIGH_TO_LOW,
            ["$49.99", "$29.99", "$15.99", "$15.99", "$9.99", "$7.99"],
            id="price-high-to-low",
        ),
    ],
)
def test_sort_by_price(inventory_page: InventoryPage, option: SortOption, expected_prices: list[str]) -> None:
    inventory_page.sort_by(option)

    expect(inventory_page.item_prices).to_have_text(expected_prices)
    prices = inventory_page.product_prices()
    assert prices == sorted(prices, reverse=option is SortOption.PRICE_HIGH_TO_LOW)


@pytest.mark.smoke
def test_add_and_remove_products_updates_cart_badge(inventory_page: InventoryPage) -> None:
    badge = inventory_page.header.cart_badge

    inventory_page.add_to_cart(BACKPACK).add_to_cart(BIKE_LIGHT)
    expect(badge).to_have_text("2")
    assert inventory_page.header.cart_count() == 2

    inventory_page.remove_from_cart(BACKPACK)
    expect(badge).to_have_text("1")
    assert inventory_page.header.cart_count() == 1

    inventory_page.remove_from_cart(BIKE_LIGHT)
    expect(badge).to_have_count(0)
    assert inventory_page.header.cart_count() == 0
