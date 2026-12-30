# Playwright Python Web Automation Framework (Page Object Model)

A ready-to-run UI test framework built with [Playwright for Python](https://playwright.dev/python/), `pytest` and `pytest-playwright`. The tests drive the public [Swag Labs demo shop](https://www.saucedemo.com) (Sauce Demo), so the suite runs as-is with no application to host.

## Highlights

- **Page Object Model** — one class per screen in `pages/`, built on a thin `BasePage`. A reusable `HeaderComponent` shows how shared UI is modelled as a component object.
- **Fluent navigation** — actions that navigate return the next page object (`login_page.login(...)` → `InventoryPage`, `cart_page.checkout()` → `CheckoutInfoPage`, …), so tests read like user journeys.
- **Reliable synchronisation** — Playwright auto-waiting and web-first assertions (`expect`), plus a `wait_until_loaded()` that checks both the URL and a page-unique element.
- **Typed configuration** — `config/settings.py`, overridable through environment variables or a local `.env` file.
- **Reusable fixtures** — `login_page` (browser on the login screen) and `inventory_page` (already logged in as the standard user), plus a session-scoped `users` fixture loaded from JSON.
- **Diagnostics** — every failure saves a screenshot and a Playwright trace under `test-results/`; page-object actions are logged live with passwords masked.
- **Allure reporting** — every run writes Allure results to `allure-results/` (failure screenshots and the page URL are attached automatically); `allure serve allure-results` opens the HTML report.
- **Parametrised and marked tests** — a negative-login matrix, all four catalogue sort orders, and `smoke` / `e2e` markers for selective runs.

## Project structure

```text
.
├── config/
│   ├── __init__.py
│   └── settings.py                  # Typed config from env / .env (BASE_URL, timeouts, ...)
├── pages/                           # Page objects: one class per screen
│   ├── __init__.py
│   ├── base_page.py                 # BasePage: goto, wait_until_loaded, logged click/fill
│   ├── login_page.py                # /                        LoginPage
│   ├── inventory_page.py            # /inventory.html          InventoryPage + SortOption
│   ├── cart_page.py                 # /cart.html               CartPage
│   ├── checkout_info_page.py        # /checkout-step-one.html  CheckoutInfoPage
│   ├── checkout_overview_page.py    # /checkout-step-two.html  CheckoutOverviewPage
│   ├── checkout_complete_page.py    # /checkout-complete.html  CheckoutCompletePage
│   └── components/
│       ├── __init__.py
│       └── header.py                # HeaderComponent: burger menu/logout, cart link, badge
├── tests/
│   ├── __init__.py
│   ├── conftest.py                  # Fixtures: test-id attribute, timeouts, users, page objects
│   ├── test_login.py                # Login (valid + 4 negative cases) and logout
│   ├── test_inventory.py            # Catalogue listing, sorting, add/remove + cart badge
│   ├── test_cart.py                 # Cart contents, removal, continue shopping, empty cart
│   └── test_checkout.py             # Validation, totals, cancel paths, full purchase (e2e)
├── testdata/
│   ├── __init__.py
│   ├── users.json                   # Demo account credentials
│   └── products.py                  # Product names, default prices and order
├── allure-results/                  # Generated Allure results (gitignored)
├── utils/
│   ├── __init__.py
│   ├── data_loader.py               # load_json
│   ├── helpers.py                   # parse_price
│   └── logger.py                    # Namespaced "webauto.*" loggers
├── .env.example                     # Template for optional local configuration
├── .gitignore
├── pytest.ini                       # pytest / pytest-playwright options, markers, logging
├── requirements.txt
└── README.md
```

## Prerequisites

- Python 3.11 or newer (the framework uses `typing.Self`)
- Internet access (tests run against `https://www.saucedemo.com`)

## Setup

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
playwright install chromium
```

**macOS / Linux**

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

`requirements.txt` pins the versions the suite was verified with: Playwright 1.66.1, pytest 9.2.0, pytest-playwright 0.10.0, python-dotenv 1.2.5 and allure-pytest 2.17.0.

Viewing the Allure HTML report additionally requires the [Allure Commandline](https://allurereport.org/docs/install/) (Java 8+); generating raw results into `allure-results/` needs nothing extra.

Configuration is optional — the defaults already target Swag Labs. To change something, copy `.env.example` to `.env` and edit it.

## Running the tests

Run from the project root with the virtual environment active (or replace `pytest` with `.venv\Scripts\python -m pytest` on Windows / `.venv/bin/python -m pytest` on macOS and Linux):

| Command | What it does |
| --- | --- |
| `pytest` | Runs all 21 tests headless in Chromium (~20 s). |
| `pytest -m smoke` | Runs the 6 critical-path tests across login, catalogue, cart and checkout (~6 s). |
| `pytest -m e2e` | Runs only the end-to-end purchase journey. |
| `pytest tests/test_checkout.py` | Runs a single file. |
| `pytest -k "sort and price"` | Runs tests whose name matches the expression. |
| `pytest --headed --slowmo 300` | Watch the browser in slow motion (needs a desktop session). |
| `pytest --browser firefox` | Runs in another engine — install it first with `playwright install firefox` (same for `webkit`). |
| `pytest --tracing on --video on` | Captures a trace and video for every test. |
| `allure serve allure-results` | Builds and opens the Allure HTML report (needs the Allure CLI). |
| `allure generate allure-results -o allure-report --clean` | Writes a static Allure report to `allure-report/`. |

pytest-playwright also provides `--browser-channel`, `--device`, `--viewport-size` and `--base-url`; the framework itself reads the application URL from `BASE_URL` (see [Configuration](#configuration)).

### Live action log

`pytest.ini` enables live logging, so each page-object action is printed as the test runs:

```text
tests/test_checkout.py::test_customer_can_complete_a_purchase[chromium]
01:42:07 | INFO    | webauto.LoginPage | Navigate to https://www.saucedemo.com/
01:42:08 | INFO    | webauto.LoginPage | Fill username input with 'standard_user'
01:42:08 | INFO    | webauto.LoginPage | Fill password input with ********
01:42:08 | INFO    | webauto.LoginPage | Click 'Login' button
01:42:08 | INFO    | webauto.InventoryPage | Click 'Add to cart' for 'Sauce Labs Backpack'
01:42:08 | INFO    | webauto.HeaderComponent | Open cart from header
...
PASSED
```

### Failure artefacts

`pytest.ini` sets `--tracing=retain-on-failure`, `--screenshot=only-on-failure` and `--output=test-results`. When a test fails, its folder `test-results/<test-name>/` contains `test-failed-1.png` and `trace.zip`. Inspect the trace with:

```bash
playwright show-trace test-results/<test-name>/trace.zip
```

Passing tests keep no artefacts (the folder is recreated on every run).

### Allure report

`pytest.ini` passes `--alluredir=allure-results --clean-alluredir`, so every run writes fresh Allure results. `tests/conftest.py` attaches a full-page failure screenshot and the page URL to the report when a test fails. To view it:

```bash
allure serve allure-results
```

The `allure-results/` and `allure-report/` folders are gitignored.

## Configuration

| Variable | Default | Purpose |
| --- | --- | --- |
| `BASE_URL` | `https://www.saucedemo.com` | Application under test. A trailing slash is optional. |
| `TEST_ID_ATTRIBUTE` | `data-test` | Attribute used by `page.get_by_test_id(...)`. Swag Labs marks elements with `data-test`; Playwright's own default is `data-testid`. |
| `DEFAULT_TIMEOUT` | `10000` | Default timeout in milliseconds for Playwright actions on each page. |
| `EXPECT_TIMEOUT` | `5000` | Timeout in milliseconds for web-first `expect(...)` assertions. |
| `NAVIGATION_TIMEOUT` | `30000` | Timeout in milliseconds for navigations. |
| `LOG_LEVEL` | `INFO` | Framework log level (`DEBUG`, `INFO`, `WARNING`, `ERROR`). |

All settings are defined in `config/settings.py`. Real environment variables win over values in `.env`.

## How the framework fits together

```text
tests/            intent and assertions (expect, assert)
  │  fixtures in tests/conftest.py hand page objects to tests
  ▼
pages/            locators, actions and navigation; no assertions
  │  composes
  ▼
components/       reusable fragments such as the shop header
  │  inherits
  ▼
BasePage          goto / wait_until_loaded / click / fill / get_text(s), with logging
  │  uses
  ▼
config + utils    settings, logging, price parsing, JSON loading
```

Conventions worth knowing before extending the framework:

1. **Page objects never assert.** They expose intent-revealing actions (`add_to_cart`, `remove`, `finish`) and state readers (`product_prices`, `subtotal`, `cart_count`). Tests decide what "correct" means, using `expect(...)` (auto-retrying) or plain `assert`.
2. **Locators are attributes created once in `__init__`.** Prefer `page.get_by_test_id(...)`; fall back to CSS only when the markup leaves no usable test id. For example, the burger button is `#react-burger-menu-btn` because `data-test="open-menu"` sits on the icon *inside* the button, so clicking the icon is intercepted by the button.
3. **Navigating actions return the next page object.** The import happens inside the method, with a `TYPE_CHECKING` import for the return type, so page modules never import each other circularly at runtime.
4. **`wait_until_loaded()` waits for the URL *and* a page-unique ready element.** Swag Labs is a single-page app: the URL changes slightly before the new screen replaces the old DOM, so the URL alone would let the next action run against the previous page. Each page supplies its own `_ready_element` — e.g. the Checkout button (present even for an empty cart) or the Finish button.
5. **Wait for the state change that matters.** After "Add to cart", `InventoryPage.add_to_cart` waits for the button to flip to "Remove", which guarantees the cart badge has been re-rendered before the method returns. `CartPage.remove` waits for the row to detach. `LoginPage.login` and `CheckoutInfoPage.continue_to_overview` wait for the destination page, while `submit()` and `click_continue()` deliberately do not, so failed-login and validation tests can inspect the error message.
6. **Test data lives in `testdata/`**, never hard-coded in page objects. Credentials come from `users.json` through the `users` fixture; product names and prices come from `testdata/products.py`.
7. **Fixture choice per test.** Use `login_page` when the test starts on the login screen, `inventory_page` when it starts logged in, and define small local fixtures (see `cart_page` in `tests/test_cart.py` or `checkout_info_page` in `tests/test_checkout.py`) for common starting states that need several steps.

## Writing a new page object and test

A page object needs a `PATH`, locators, a `_ready_element`, and methods that express user intent:

```python
# pages/order_history_page.py
from __future__ import annotations

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


class OrderHistoryPage(BasePage):
    PATH = "/order-history.html"

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.title = page.get_by_test_id("title")
        self.orders = page.get_by_test_id("order-item")

    @property
    def _ready_element(self) -> Locator:
        return self.title  # only exists on this screen

    def order_count(self) -> int:
        return self.orders.count()
```

If a method navigates to another page, import that page object inside the method and return it already loaded:

```python
    def open_first_order(self) -> "OrderDetailsPage":
        from pages.order_details_page import OrderDetailsPage

        self.orders.first.click()
        return OrderDetailsPage(self.page).wait_until_loaded()
```

Tests then stay short: request a starting-state fixture, call page-object methods, assert with `expect` or `assert`:

```python
# tests/test_cart.py
from playwright.sync_api import expect

from pages.inventory_page import InventoryPage


def test_badge_is_absent_before_anything_is_added(inventory_page: InventoryPage) -> None:
    expect(inventory_page.header.cart_badge).to_have_count(0)
```

When the application is not Swag Labs, change `BASE_URL` and `TEST_ID_ATTRIBUTE` in `.env`, and reuse `BasePage`, the fixtures and the conventions above unchanged.

## Test coverage

| File | Tests | What is covered |
| --- | --- | --- |
| `tests/test_login.py` | 6 | Standard login lands on Products; locked-out, wrong-password, missing-username and missing-password cases show the right error and stay on the login page; logout returns to the login page. |
| `tests/test_inventory.py` | 6 | Catalogue lists all six products with prices; sorting by name (A–Z, Z–A) and by price (low–high, high–low); adding and removing products updates the cart badge. |
| `tests/test_cart.py` | 4 | Empty cart after login; cart lists added products with quantities; removing a product updates rows and badge; Continue Shopping returns to the catalogue with the cart intact. |
| `tests/test_checkout.py` | 5 | Postal code is required; Cancel on step 1 returns to the cart; overview lists items and computes item total, 8% tax and grand total; Cancel on the overview returns to the catalogue with the cart intact; full purchase journey from cart to confirmation and back to an empty cart (`smoke`, `e2e`). |

Markers: `smoke` selects 6 tests across all four files; `e2e` selects the single full-journey test.

## Troubleshooting

- **`Executable doesn't exist at ...`** — the browser binary is missing: run `playwright install chromium` (or `python -m playwright install chromium`).
- **`get_by_test_id(...)` times out although the element is visible** — the application probably uses a different attribute. Set `TEST_ID_ATTRIBUTE` accordingly (Swag Labs needs `data-test`, which is the default here).
- **A page appears to load, but the next action reads stale content** — the URL changed before the new screen rendered. Wait for a locator that only exists on the destination page, as `BasePage.wait_until_loaded()` does.
- **Want to see what the browser is doing?** Run `pytest --headed --slowmo 250`, or inspect the `trace.zip` saved for a failed test.
