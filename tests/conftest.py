"""Shared fixtures: browser configuration, page objects and test data.

The ``playwright``, ``browser``, ``context`` and ``page`` fixtures come from
pytest-playwright (one fresh browser context per test). Everything below builds
on them.
"""

from __future__ import annotations

from typing import Any

import allure
import pytest
from allure_commons.types import AttachmentType
from playwright.sync_api import Page, Playwright, expect

from config.settings import settings
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils.data_loader import load_json

Users = dict[str, dict[str, str]]


@pytest.fixture(scope="session", autouse=True)
def _test_id_attribute(playwright: Playwright) -> None:
    """Tell Playwright which attribute holds test ids (``data-test`` on Swag Labs)."""
    playwright.selectors.set_test_id_attribute(settings.test_id_attribute)


@pytest.fixture(autouse=True)
def _browser_timeouts(page: Page) -> None:
    """Apply the framework's timeout settings to each test's page and to expect()."""
    page.set_default_timeout(settings.default_timeout)
    page.set_default_navigation_timeout(settings.navigation_timeout)
    expect.set_options(timeout=settings.expect_timeout)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[Any]):
    """Attach a failure screenshot and the page URL to the Allure report."""
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" or not report.failed:
        return
    page: Page | None = item.funcargs.get("page")
    if page is None or page.is_closed():
        return
    allure.attach(
        page.screenshot(full_page=True),
        name="Failure screenshot",
        attachment_type=AttachmentType.PNG,
    )
    allure.attach(page.url, name="Page URL", attachment_type=AttachmentType.TEXT)


@pytest.fixture(scope="session")
def users() -> Users:
    """Demo account credentials from ``testdata/users.json``."""
    data: Any = load_json(settings.testdata_dir / "users.json")
    return data


@pytest.fixture
def login_page(page: Page) -> LoginPage:
    """A browser opened on the login screen."""
    return LoginPage(page).open()


@pytest.fixture
def inventory_page(login_page: LoginPage, users: Users) -> InventoryPage:
    """A browser already logged in as the standard user, on the Products page."""
    credentials = users["standard_user"]
    return login_page.login(credentials["username"], credentials["password"])
