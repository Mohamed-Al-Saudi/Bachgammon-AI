
"""
models.py

Defines the fundamental data structures used by Backgammon AI.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Player(Enum):
    """Identifies the two Backgammon players."""

    HUMAN = 0
    COMPUTER = 1

    @property
    def opponent(self):
        """Return the opponent of the current player."""
        return (
            Player.COMPUTER
            if self == Player.HUMAN
            else Player.HUMAN
        )

    @property
    def direction(self):
        """
        Return the movement direction.

        Human (Player 0): 23 -> 0
        Computer (Player 1): 0 -> 23
        """
        return -1 if self == Player.HUMAN else 1

    @property
    def home_range(self):
        """Return the player's six home-board points."""
        if self == Player.HUMAN:
            return range(0, 6)

        return range(18, 24)


class GameStatus(Enum):
    """Represents the current state of the game."""

    NOT_STARTED = "not_started"
    PLAYING = "playing"
    FINISHED = "finished"


@dataclass(frozen=True)
class Move:
    """
    Represents one checker movement.

    Attributes:
        start:
            Starting point (0-23).
            None means entering from the bar.

        end:
            Destination point (0-23).
            None means bearing off.

        die:
            Dice value used for this movement.
    """

    start: Optional[int]
    end: Optional[int]
    die: int

    def __str__(self):
        start = "BAR" if self.start is None else str(self.start)
        end = "OFF" if self.end is None else str(self.end)

        return f"{start} -> {end} (die: {self.die})"


@dataclass
class Dice:
    """Stores the two dice values for a turn."""

    die1: int = 0
    die2: int = 0

    def __post_init__(self):
        if not 0 <= self.die1 <= 6:
            raise ValueError("die1 must be between 0 and 6.")

        if not 0 <= self.die2 <= 6:
            raise ValueError("die2 must be between 0 and 6.")

    @property
    def is_double(self):
        """Check whether both dice have the same value."""
        return self.die1 == self.die2 and self.die1 != 0

    def available_values(self):
        """
        Return the movement values available this turn.

        Example:
            Dice(3, 5) -> [3, 5]
            Dice(4, 4) -> [4, 4, 4, 4]
        """
        if self.die1 == 0 or self.die2 == 0:
            return []

        if self.is_double:
            return [self.die1] * 4

        return [self.die1, self.die2]

