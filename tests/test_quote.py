"""Automated tests for the Smart Quote Request Assistant."""

import pytest

from quote_service import (
    calculate_estimate,
    classify_job,
    validate_email,
    validate_phone,
    validate_text,
)


@pytest.fixture(autouse=True)
def configure_test_environment(monkeypatch):
    monkeypatch.setenv("BASE_RATE", "150")


def test_estimate_without_damage():
    assert calculate_estimate(50, "no") == (6750.00, 8250.00)


def test_estimate_with_damage():
    assert calculate_estimate(50, "yes") == (8437.50, 10312.50)


@pytest.mark.parametrize("area", [0, -10, "abc", "nan", "inf"])
def test_invalid_area(area):
    with pytest.raises(ValueError):
        calculate_estimate(area, "no")


def test_custom_base_rate(monkeypatch):
    monkeypatch.setenv("BASE_RATE", "200")
    assert calculate_estimate(10, "no") == (1800.00, 2200.00)


def test_high_complexity_damage():
    assert classify_job(
        "good", "polished", "yes", "yes"
    ) == ("High", "Yes")


def test_medium_complexity_no_photos():
    assert classify_job(
        "good", "polished", "no", "no"
    ) == ("Medium", "Yes")


def test_high_complexity_poor_condition():
    assert classify_job(
        "poor", "polished", "no", "yes"
    ) == ("High", "Yes")


def test_medium_complexity_polishing():
    assert classify_job(
        "good", "polished", "no", "yes"
    ) == ("Medium", "No")


def test_low_complexity():
    assert classify_job(
        "good", "natural", "no", "yes"
    ) == ("Low", "No")


def test_valid_email():
    assert validate_email("test@example.com")


def test_invalid_email():
    assert not validate_email("invalid-email")


def test_valid_phone():
    assert validate_phone("0400000000")


def test_invalid_phone():
    assert not validate_phone("abc123")


def test_short_phone():
    assert not validate_phone("123")


def test_valid_text():
    assert validate_text("Marble")


def test_numeric_text():
    assert not validate_text("12345")


def test_empty_text():
    assert not validate_text("   ")