"""Logging helper so every page-object action is traceable in the test output."""

from __future__ import annotations

import logging

from config.settings import settings

_NAMESPACE = "webauto"
_configured = False


def _configure() -> None:
    global _configured
    if not _configured:
        logging.getLogger(_NAMESPACE).setLevel(settings.log_level)
        _configured = True


def get_logger(name: str) -> logging.Logger:
    """Return a logger under the ``webauto`` namespace, e.g. ``webauto.InventoryPage``.

    No handler is attached here on purpose: pytest's logging plugin captures
    records that propagate to the root logger and prints them live because
    ``log_cli = true`` is set in ``pytest.ini``. Under plain Python, call
    ``logging.basicConfig(level=logging.INFO)`` to see the messages.
    """
    _configure()
    return logging.getLogger(f"{_NAMESPACE}.{name}")
