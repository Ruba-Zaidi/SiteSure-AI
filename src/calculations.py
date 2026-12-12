import math


def _is_positive_number(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and value > 0
    )


# Measurement validation
def validate_measurement(length, width, height, items):
    if not _is_positive_number(length):
        return False, "Length must be greater than zero."

    if not _is_positive_number(width):
        return False, "Width must be greater than zero."

    if not _is_positive_number(height):
        return False, "Height must be greater than zero."

    if not _is_positive_number(items) or int(items) != items:
        return False, "Number of items must be a whole number above zero."

    return True, "Measurement is valid."


def calculate_volume(length, width, height, items):
    return length * width * height * items


def analyze_measurement(length, width, height, items, reported_volume=None):
    """Calculate volume and compare it with a reported volume, if given."""
    is_valid, message = validate_measurement(length, width, height, items)

    if not is_valid:
        return {
            "status": "INVALID",
            "message": message,
            "total_volume": 0,
            "variance": None,
            "variance_percentage": None,
        }

    if reported_volume is not None and not _is_positive_number(reported_volume):
        return {
            "status": "INVALID",
            "message": "Reported volume must be greater than zero, or left blank.",
            "total_volume": 0,
            "variance": None,
            "variance_percentage": None,
        }

    total_volume = calculate_volume(length, width, height, items)

    variance = None
    variance_percentage = None
    if reported_volume is not None:
        variance = reported_volume - total_volume
        variance_percentage = variance / total_volume * 100

    return {
        "status": "VALID",
        "message": "Measurement calculated successfully.",
        "total_volume": total_volume,
        "variance": variance,
        "variance_percentage": variance_percentage,
    }


# Billing validation and calculations
def validate_billing(quantity, rate, billed_amount):
    if not _is_positive_number(quantity):
        return False, "Construction quantity must be greater than zero."

    if not _is_positive_number(rate):
        return False, "Rate per m³ must be greater than zero."

    if not _is_positive_number(billed_amount):
        return False, "Contractor's billed amount must be greater than zero."

    return True, "Billing details are valid."


def calculate_bill(quantity, rate):
    return quantity * rate


def calculate_discrepancy(billed_amount, expected_cost):
    return billed_amount - expected_cost


def audit_bill(quantity, rate, billed_amount):
    """Return the expected cost, discrepancy and audit status together."""
    is_valid, message = validate_billing(quantity, rate, billed_amount)

    if not is_valid:
        return {
            "status": "INVALID",
            "message": message,
            "expected_cost": 0,
            "discrepancy": 0,
            "discrepancy_percentage": 0,
            "audit_status": "Invalid Billing Details",
        }

    expected_cost = calculate_bill(quantity, rate)
    discrepancy = calculate_discrepancy(billed_amount, expected_cost)
    discrepancy_percentage = discrepancy / expected_cost * 100

    # A tiny rounding difference should still count as verified.
    if abs(discrepancy) < 0.01:
        audit_status = "Bill Verified"
    elif discrepancy > 0:
        audit_status = "Overbilling Detected"
    else:
        audit_status = "Underbilling Detected"

    return {
        "status": "VALID",
        "message": "Billing audit completed successfully.",
        "expected_cost": expected_cost,
        "discrepancy": discrepancy,
        "discrepancy_percentage": discrepancy_percentage,
        "audit_status": audit_status,
    }
