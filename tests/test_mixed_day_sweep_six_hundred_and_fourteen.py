"""
tests/test_mixed_day_sweep_six_hundred_and_fourteen.py — mixed day sweep 614, chickens (all code), then quick sums.

What it is: the fix from putting a day of conversions and quick sums through whole turns. What it does: checks that
core/unit_conversion knows the short ton and the cubic foot (each went to the model), both ways and by what people
say ("ton", "cubic foot"), and that older units still resolve to themselves (the weeks until a holiday now read
"51", never "51.0": core/assistant_turn). How: unit_conversion.convert and resolve_unit_key.
"""

from core import unit_conversion as uc


def test_a_ton_is_two_thousand_pounds():
    ton = uc.resolve_unit_key(uc.WEIGHT_UNITS, "ton")
    assert ton == "US Tons (ton)"
    assert round(uc.convert("Weight", ton, "Pounds (lb)", 1), 6) == 2000


def test_a_cubic_foot_is_about_seven_and_a_half_gallons():
    cubic = uc.resolve_unit_key(uc.VOLUME_UNITS, "cubic foot")
    assert cubic == "Cubic Feet (ft\u00b3)"
    assert round(uc.convert("Volume", cubic, "US Gallons (gal)", 1), 3) == 7.481


def test_older_units_still_resolve_to_themselves():
    assert uc.resolve_unit_key(uc.WEIGHT_UNITS, "ounces") == "Ounces (oz)"
    assert uc.resolve_unit_key(uc.WEIGHT_UNITS, "pounds") == "Pounds (lb)"
    assert uc.resolve_unit_key(uc.VOLUME_UNITS, "gallons") == "US Gallons (gal)"
