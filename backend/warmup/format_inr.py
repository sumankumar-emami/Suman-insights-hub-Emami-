from decimal import ROUND_HALF_UP, Decimal, InvalidOperation


def format_inr(amount: Decimal | float | int) -> str:
    try:
        value = Decimal(str(amount))
    except (InvalidOperation, ValueError) as error:
        raise ValueError("amount must be a finite number") from error

    if not value.is_finite():
        raise ValueError("amount must be a finite number")

    rounded = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    whole, fraction = f"{abs(rounded):.2f}".split(".")

    if len(whole) > 3:
        last_group = whole[-3:]
        remaining = whole[:-3]
        groups = []
        while remaining:
            groups.insert(0, remaining[-2:])
            remaining = remaining[:-2]
        whole = ",".join(groups + [last_group])

    sign = "-" if rounded.is_signed() else ""
    return f"{sign}{whole}.{fraction}"
