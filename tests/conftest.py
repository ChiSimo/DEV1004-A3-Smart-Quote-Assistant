"""Custom logging configuration for automated tests."""

import logging
import pytest


logger = logging.getLogger("smart_quote.tests")


def pytest_sessionstart(session):
    logger.info("Smart Quote Assistant test session started")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()

    if report.when == "call" or report.failed:
        logger.info(
            "Test: %s | Result: %s | Duration: %.4fs",
            item.nodeid,
            report.outcome.upper(),
            report.duration,
        )


def pytest_sessionfinish(session, exitstatus):
    logger.info(
        "Test session completed | Exit status: %s",
        exitstatus,
    )

@pytest.fixture(autouse=True)
def isolate_database(monkeypatch, tmp_path):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.setenv(
        "DATABASE_PATH",
        str(tmp_path / "test_quotes.db")
    )