
"""
board.py

Manages the Backgammon board and checker positions.
"""

from copy import deepcopy

from .models import Player, Move


class Board:
    """Represents the complete Backgammon board."""

    NUMBER_OF_POINTS = 24
    CHECKERS_PER_PLAYER = 15

    def __init__(self):
        # Positive values = Human checkers.
        # Negative values = Computer checkers.
        self.points = [0] * self.NUMBER_OF_POINTS

        # Number of captured checkers for each player.
        self.bar = {
            Player.HUMAN: 0,
            Player.COMPUTER: 0,
        }

        # Number of checkers successfully borne off.
        self.borne_off = {
            Player.HUMAN: 0,
            Player.COMPUTER: 0,
        }

        self.setup_initial_position()

    def setup_initial_position(self):
        """Set the standard Backgammon starting position."""

        self.points = [0] * self.NUMBER_OF_POINTS

        # Human: moves from 23 toward 0.
        self.points[23] = 2
        self.points[12] = 5
        self.points[7] = 3
        self.points[5] = 5

        # Computer: moves from 0 toward 23.
        self.points[0] = -2
        self.points[11] = -5
        self.points[16] = -3
        self.points[18] = -5

        self.bar = {
            Player.HUMAN: 0,
            Player.COMPUTER: 0,
        }

        self.borne_off = {
            Player.HUMAN: 0,
            Player.COMPUTER: 0,
        }

    def clone(self):
        """Create an independent copy of the board."""
        return deepcopy(self)

    def owner_at(self, point):
        """
        Return the owner of a point.

        Returns:
            Player.HUMAN
            Player.COMPUTER
            None if the point is empty.
        """
        count = self.points[point]

        if count > 0:
            return Player.HUMAN

        if count < 0:
            return Player.COMPUTER

        return None

    def checker_count(self, player, point):
        """Return the number of a player's checkers at a point."""
        count = self.points[point]

        if player == Player.HUMAN:
            return max(0, count)

        return max(0, -count)

    def total_checkers(self, player):
        """Count all checkers belonging to a player."""

        on_board = sum(
            self.checker_count(player, point)
            for point in range(self.NUMBER_OF_POINTS)
        )

        return (
            on_board
            + self.bar[player]
            + self.borne_off[player]
        )

    def apply_move(self, player, move):
        """
        Apply a previously validated move to the board.

        The Rules module is responsible for validating moves
        before this method is called.
        """

        if move.start is None:
            if self.bar[player] <= 0:
                raise ValueError("No checker available on the bar.")

            self.bar[player] -= 1

        else:
            if self.checker_count(player, move.start) <= 0:
                raise ValueError("The starting point has no own checker.")

            if player == Player.HUMAN:
                self.points[move.start] -= 1
            else:
                self.points[move.start] += 1

        # Bearing off.
        if move.end is None:
            self.borne_off[player] += 1
            return

        destination_owner = self.owner_at(move.end)

        # Hit an opponent's single checker.
        if destination_owner == player.opponent:
            self.bar[player.opponent] += 1
            self.points[move.end] = 0

        # Place the moving checker.
        if player == Player.HUMAN:
            self.points[move.end] += 1
        else:
            self.points[move.end] -= 1

    def is_winner(self, player):
        """Check whether all 15 checkers have been borne off."""
        return self.borne_off[player] == self.CHECKERS_PER_PLAYER

    def is_point_blocked(self, player, point):
        """
        A point is blocked when the opponent has at least
        two checkers on it.
        """
        return self.owner_at(point) == player.opponent and (
            abs(self.points[point]) >= 2
        )

    def get_player_points(self, player):
        """Return all points occupied by a player's checkers."""
        return [
            point
            for point in range(self.NUMBER_OF_POINTS)
            if self.checker_count(player, point) > 0
        ]

    def display(self):
        """Print a simple textual representation of the board."""

        print("\n" + "=" * 55)

        print("Point numbers:")
        print(" ".join(f"{i:3}" for i in range(24)))

        print("Checkers:")
        print(" ".join(f"{value:3}" for value in self.points))

        print("-" * 55)

        print(
            f"Human  | Bar: {self.bar[Player.HUMAN]} "
            f"| Off: {self.borne_off[Player.HUMAN]}"
        )

        print(
            f"Computer | Bar: {self.bar[Player.COMPUTER]} "
            f"| Off: {self.borne_off[Player.COMPUTER]}"
        )

        print("=" * 55)

