"""Login and logout behaviour."""

from __future__ import annotations

import pytest
from playwright.sync_api import Page, expect

from config.settings import settings
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


@pytest.mark.smoke
def test_standard_user_can_log_in(
    login_page: LoginPage,
    users: dict[str, dict[str, str]],
    page: Page,
) -> None:
    credentials = users["standard_user"]

    inventory_page = login_page.login(credentials["username"], credentials["password"])

    expect(page).to_have_url(settings.url("/inventory.html"))
    expect(inventory_page.title).to_have_text("Products")
    expect(inventory_page.items).to_have_count(6)


@pytest.mark.parametrize(
    ("user_key", "password", "expected_error"),
    [
        pytest.param(
            "locked_out_user",
            "secret_sauce",
            "Sorry, this user has been locked out.",
            id="locked-out-user",
        ),
        pytest.param(
            "standard_user",
            "not-the-real-password",
            "Username and password do not match any user in this service",
            id="wrong-password",
        ),
        pytest.param(None, "", "Username is required", id="missing-username"),
        pytest.param("standard_user", "", "Password is required", id="missing-password"),
    ],
)
def test_invalid_credentials_are_rejected(
    login_page: LoginPage,
    users: dict[str, dict[str, str]],
    page: Page,
    user_key: str | None,
    password: str,
    expected_error: str,
) -> None:
    username = users[user_key]["username"] if user_key else ""

    login_page.enter_username(username).enter_password(password).submit()

    expect(login_page.error_message).to_be_visible()
    expect(login_page.error_message).to_contain_text(expected_error)
    expect(page).to_have_url(settings.url("/"))


@pytest.mark.smoke
def test_user_can_log_out(inventory_page: InventoryPage, page: Page) -> None:
    login_page = inventory_page.logout()

    expect(page).to_have_url(settings.url("/"))
    expect(login_page.login_button).to_be_visible()
    expect(login_page.username_input).to_have_value("")
