
"""
test_dice.py

Tests for dice rolling and dice management.
"""

import pytest

from src.models import Dice
from src.dice import DiceManager


def test_dice_values_are_valid():
    """Both dice must have values between 1 and 6."""

    dice = Dice(3, 5)

    assert 1 <= dice.die1 <= 6
    assert 1 <= dice.die2 <= 6


def test_dice_manager_returns_valid_dice():
    """The DiceManager must generate valid dice."""

    manager = DiceManager()

    dice = manager.roll()

    assert isinstance(dice, Dice)
    assert 1 <= dice.die1 <= 6
    assert 1 <= dice.die2 <= 6


def test_normal_roll_has_two_values():
    """A normal roll should provide two movement values."""

    dice = Dice(2, 5)

    assert dice.is_double is False
    assert dice.available_values() == [2, 5]


def test_double_roll_has_four_values():
    """Doubles must provide four identical movements."""

    dice = Dice(4, 4)

    assert dice.is_double is True
    assert dice.available_values() == [4, 4, 4, 4]


def test_double_one():
    """Rolling double ones must provide four ones."""

    dice = Dice(1, 1)

    assert dice.available_values() == [1, 1, 1, 1]


def test_double_six():
    """Rolling double sixes must provide four sixes."""

    dice = Dice(6, 6)

    assert dice.available_values() == [6, 6, 6, 6]


def test_different_values_are_not_doubles():
    """Different dice values must not be considered doubles."""

    dice = Dice(2, 6)

    assert dice.is_double is False


@pytest.mark.parametrize(
    "die1, die2",
    [
        (0, 3),
        (3, 0),
        (7, 2),
        (2, 7),
        (-1, 4),
        (4, -1),
    ]
)
def test_invalid_dice_values_raise_error(die1, die2):
    """Dice values outside the range 1-6 must be rejected."""

    with pytest.raises(ValueError):
        Dice(die1, die2)


def test_roll_values_returns_dice_and_values():
    """roll_values should return both Dice and its movement values."""

    manager = DiceManager()

    dice, values = manager.roll_values()

    assert isinstance(dice, Dice)
    assert values == dice.available_values()
    assert len(values) in (2, 4)


def test_available_values_do_not_modify_dice():
    """Getting movement values must not modify the original dice."""

    dice = Dice(3, 5)

    first_result = dice.available_values()
    second_result = dice.available_values()

    assert first_result == [3, 5]
    assert second_result == [3, 5]

