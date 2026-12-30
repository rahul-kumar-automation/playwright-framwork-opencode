"""Base class shared by every page object."""

from __future__ import annotations

from typing import Self

from playwright.sync_api import Locator, Page

from config.settings import settings
from utils.logger import get_logger


class BasePage:
    """Common behaviour every page object inherits.

    Subclasses set :attr:`PATH` and implement :attr:`_ready_element` with a
    locator that only exists on that page. Page objects describe *how* to
    interact with a screen and expose intent-revealing methods; they never
    assert, so expectations stay in the tests where failures are reported.
    """

    PATH: str = "/"

    def __init__(self, page: Page) -> None:
        self.page = page
        self.logger = get_logger(type(self).__name__)

    @property
    def _ready_element(self) -> Locator:
        """A locator that proves this page has rendered."""
        raise NotImplementedError

    # --- navigation and state ------------------------------------------------

    def goto(self, path: str) -> Self:
        """Navigate to ``path`` on the configured base URL."""
        url = settings.url(path)
        self.logger.info("Navigate to %s", url)
        self.page.goto(url, wait_until="domcontentloaded")
        return self

    def wait_until_loaded(self) -> Self:
        """Wait for the page's URL and for its own ready element to be visible.

        Both checks are needed: single-page apps can update the URL before the
        new screen has replaced the old DOM, so the URL alone is not enough.
        """
        self.page.wait_for_url(f"**{self.PATH}")
        self._ready_element.wait_for(state="visible")
        return self

    # --- actions -------------------------------------------------------------

    def click(self, locator: Locator, description: str) -> None:
        self.logger.info("Click %s", description)
        locator.click()

    def fill(
        self,
        locator: Locator,
        value: str,
        description: str,
        *,
        secret: bool = False,
    ) -> None:
        self.logger.info("Fill %s with %s", description, "********" if secret else repr(value))
        locator.fill(value)

    # --- readers -------------------------------------------------------------

    def get_text(self, locator: Locator) -> str:
        return locator.inner_text().strip()

    def get_texts(self, locator: Locator) -> list[str]:
        """Return the trimmed text of every element matched by ``locator``."""
        return [text.strip() for text in locator.all_inner_texts()]
