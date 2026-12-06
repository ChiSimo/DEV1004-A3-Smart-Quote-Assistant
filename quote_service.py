"""Business logic for the Smart Quote Request Assistant."""

import math
import os


def calculate_estimate(area, damage_present):
    """Calculate the approximate minimum and maximum price."""

    area = float(area)

    if not math.isfinite(area) or area <= 0:
        raise ValueError("Area must be greater than zero.")

    base_rate = float(os.getenv("BASE_RATE", "150"))
    estimated_price = area * base_rate

    if damage_present == "yes":
        estimated_price *= 1.25

    minimum = round(estimated_price * 0.90, 2)
    maximum = round(estimated_price * 1.10, 2)

    return minimum, maximum


def classify_job(condition, finish, damage, photos):
    """Classify job complexity and recommend an inspection."""

    condition = condition.lower()
    finish = finish.lower()

    if damage == "yes":
        return "High", "Yes"

    if photos == "no":
        return "Medium", "Yes"

    if (
        "poor" in condition
        or "damaged" in condition
        or "scratched" in condition
        or "grinding" in finish
    ):
        return "High", "Yes"

    if any(word in finish for word in ["polish", "sealer", "honed"]):
        return "Medium", "No"

    return "Low", "No"


def validate_email(email):
    """Perform basic email validation."""

    return "@" in email and "." in email


def validate_phone(phone):
    """Check that the phone number contains enough digits."""

    return phone.isdigit() and len(phone) >= 8


def validate_text(value):
    """Reject empty and numeric-only text values."""

    value = value.strip()
    return bool(value) and not value.isdigit()