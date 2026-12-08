import pytest
from warmup.parse_pack_size import parse_pack_size


def test_parses_pack_size_with_a_space():
    assert parse_pack_size("200 ml") == (200, "ml")


def test_parses_pack_size_without_a_space():
    assert parse_pack_size("500g") == (500, "g")


def test_rejects_pack_size_without_a_unit():
    with pytest.raises(ValueError):
        parse_pack_size("200")
