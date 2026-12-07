
"""
dice.py

Handles dice rolling and available dice values.
"""

import random

from .models import Dice


class DiceManager:
    """Responsible for generating and managing dice rolls."""

    MIN_VALUE = 1
    MAX_VALUE = 6

    def roll(self):
        """Roll two independent six-sided dice."""

        die1 = random.randint(self.MIN_VALUE, self.MAX_VALUE)
        die2 = random.randint(self.MIN_VALUE, self.MAX_VALUE)

        return Dice(die1, die2)

    def roll_values(self):
        """Roll the dice and return their available movement values."""

        dice = self.roll()

        return dice, dice.available_values()

