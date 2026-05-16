from decimal import Decimal, InvalidOperation


class ValidationError(Exception):
    pass


def require(data, *fields):
    missing = [f for f in fields if data.get(f) in (None, "")]
    if missing:
        raise ValidationError(f"Missing required fields: {', '.join(missing)}")


def positive_amount(value):
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError):
        raise ValidationError(f"Invalid amount: {value}")
    if amount <= 0:
        raise ValidationError("Amount must be positive")
    return amount


def luhn_check(pan):
    digits = [int(d) for d in str(pan) if d.isdigit()]
    if len(digits) < 12:
        return False
    checksum = 0
    parity = len(digits) % 2
    for i, d in enumerate(digits):
        if i % 2 == parity:
            d *= 2
            if d > 9:
                d -= 9
        checksum += d
    return checksum % 10 == 0


def expiry_format(month, year):
    try:
        m = int(month)
        y = int(year)
    except (TypeError, ValueError):
        raise ValidationError("Invalid expiry month/year")
    if not 1 <= m <= 12:
        raise ValidationError("Expiry month must be 1-12")
    if y < 100:
        y += 2000
    if y < 2024 or y > 2099:
        raise ValidationError("Invalid expiry year")
    return f"{m:02d}{str(y)[-2:]}"


def mask_pan(pan):
    digits = "".join(c for c in str(pan) if c.isdigit())
    if len(digits) < 10:
        return digits
    return digits[:6] + "*" * (len(digits) - 10) + digits[-4:]


def detect_brand(pan):
    digits = "".join(c for c in str(pan) if c.isdigit())
    if not digits:
        return "UNKNOWN"
    if digits.startswith("4"):
        return "VISA"
    if digits[0] == "5" or (len(digits) >= 4 and 2221 <= int(digits[:4]) <= 2720):
        return "MASTERCARD"
    if digits.startswith(("34", "37")):
        return "AMEX"
    if digits.startswith("9792"):
        return "TROY"
    return "UNKNOWN"
