import re

_PACK_SIZE_PATTERN = re.compile(r"(\d+)\s*([A-Za-z]+)")


def parse_pack_size(value: str) -> tuple[int, str]:
    match = _PACK_SIZE_PATTERN.fullmatch(value.strip())
    if match is None:
        raise ValueError("pack size must contain a number followed by a unit")

    amount, unit = match.groups()
    return int(amount), unit
