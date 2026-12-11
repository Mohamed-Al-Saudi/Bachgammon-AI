
"""
ai.py

Implements the Backgammon AI opponent.

The initial implementation uses heuristic evaluation.
"""

import random

from .models import Player
from .rules import Rules


class BackgammonAI:
    """Heuristic-based computer opponent."""

    def __init__(self):
        # Evaluation weights can be tuned through experiments.
        self.weights = {
            "borne_off": 100,
            "bar": 30,
            "blot": 12,
            "made_point": 4,
            "progress": 1,
        }

    def evaluate_board(self, board, player):
        """
        Evaluate a board from the perspective of one player.

        Higher scores indicate better positions.
        """

        opponent = player.opponent

        score = 0

        # 1. Reward borne-off checkers.
        score += (
            board.borne_off[player]
            - board.borne_off[opponent]
        ) * self.weights["borne_off"]

        # 2. Penalize checkers on the bar.
        score -= (
            board.bar[player]
            * self.weights["bar"]
        )

        score += (
            board.bar[opponent]
            * self.weights["bar"]
        )

        # 3. Penalize exposed blots.
        for point in range(24):

            count = board.checker_count(player, point)

            if count == 1:
                score -= self.weights["blot"]

            opponent_count = board.checker_count(
                opponent,
                point
            )

            if opponent_count == 1:
                score += self.weights["blot"]

        # 4. Reward made points.
        for point in range(24):

            own_count = board.checker_count(player, point)

            opponent_count = board.checker_count(
                opponent,
                point
            )

            if own_count >= 2:
                score += self.weights["made_point"]

            if opponent_count >= 2:
                score -= self.weights["made_point"]

        # 5. Reward progress toward bearing off.
        #
        # Human moves toward point 0.
        # Computer moves toward point 23.
        for point in range(24):

            count = board.checker_count(player, point)

            if player == Player.HUMAN:
                progress = 24 - point
            else:
                progress = point + 1

            score += (
                count
                * progress
                * self.weights["progress"]
                * 0.1
            )

        return score

    def choose_move_sequence(self, board, player, dice_values):
        """
        Evaluate all legal complete-turn sequences
        and return the best sequence.
        """

        sequences = Rules.generate_legal_turns(
            board,
            player,
            dice_values
        )

        if not sequences:
            return []

        best_score = float("-inf")
        best_sequences = []

        for sequence in sequences:

            resulting_board = Rules.apply_turn(
                board,
                player,
                sequence
            )

            score = self.evaluate_board(
                resulting_board,
                player
            )

            if score > best_score:
                best_score = score
                best_sequences = [sequence]

            elif score == best_score:
                best_sequences.append(sequence)

        # Randomly break ties between equally scored moves.
        return random.choice(best_sequences)

