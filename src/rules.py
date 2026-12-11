
"""
rules.py

Implements the official Backgammon movement rules.

The main responsibility of this module is to generate
all legal move sequences for a player's complete turn.
"""

from .models import Player, Move
from .board import Board


class Rules:
    """Validates and generates Backgammon moves."""

    @staticmethod
    def all_checkers_in_home(board, player):
        """
        Check whether all of a player's remaining checkers
        are inside their home board.

        A checker on the bar prevents bearing off.
        """

        if board.bar[player] > 0:
            return False

        for point in range(24):
            if board.checker_count(player, point) == 0:
                continue

            if point not in player.home_range:
                return False

        return True

    @staticmethod
    def destination_for(start, die, player):
        """Calculate the destination point for a normal move."""

        return start + player.direction * die

    @staticmethod
    def can_bear_off(board, player, start, die):
        """
        Determine whether a checker can be borne off.

        Exact roll:
            The die matches the distance to the exit.

        Oversized roll:
            Allowed only if there are no checkers
            farther from the exit.
        """

        if not Rules.all_checkers_in_home(board, player):
            return False

        if board.checker_count(player, start) == 0:
            return False

        if player == Player.HUMAN:
            distance = start + 1

            if die == distance:
                return True

            if die > distance:
                # A checker on a higher point is farther
                # from the exit for the Human player.
                for point in range(start + 1, 6):
                    if board.checker_count(player, point) > 0:
                        return False

                return True

        else:
            distance = 24 - start

            if die == distance:
                return True

            if die > distance:
                # A checker on a lower point is farther
                # from the exit for the Computer player.
                for point in range(18, start):
                    if board.checker_count(player, point) > 0:
                        return False

                return True

        return False

    @staticmethod
    def generate_single_moves(board, player, die):
        """
        Generate all legal individual moves using one die.

        This method does not decide which dice must be used.
        That is handled by generate_legal_turns().
        """

        if die < 1 or die > 6:
            return []

        moves = []

        # Rule: a player must enter checkers from the bar
        # before moving any other checker.
        if board.bar[player] > 0:

            if player == Player.HUMAN:
                destination = 24 - die
            else:
                destination = die - 1

            if not board.is_point_blocked(player, destination):
                moves.append(
                    Move(
                        start=None,
                        end=destination,
                        die=die
                    )
                )

            return moves

        # Check every point for available checkers.
        for start in range(24):

            if board.checker_count(player, start) == 0:
                continue

            destination = Rules.destination_for(
                start,
                die,
                player
            )

            # Normal movement.
            if 0 <= destination < 24:

                if not board.is_point_blocked(player, destination):
                    moves.append(
                        Move(
                            start=start,
                            end=destination,
                            die=die
                        )
                    )

            # Movement beyond the board means bearing off.
            elif Rules.can_bear_off(
                board,
                player,
                start,
                die
            ):
                moves.append(
                    Move(
                        start=start,
                        end=None,
                        die=die
                    )
                )

        return moves

    @staticmethod
    def generate_legal_turns(board, player, dice_values):
        """
        Generate all legal complete-turn sequences.

        The returned structure looks like:

        [
            [Move(...), Move(...)],
            [Move(...), Move(...)],
            ...
        ]

        Each inner list represents one possible complete turn.

        The method enforces:
        - Maximum possible dice usage.
        - Higher die rule when only one of two different
          dice can be used.
        - Four moves for doubles.
        """

        dice_values = list(dice_values)

        if not dice_values:
            return [[]]

        all_sequences = []

        def search(current_board, remaining_dice, sequence):
            """Explore every possible legal sequence recursively."""

            if not remaining_dice:
                all_sequences.append(sequence)
                return

            found_move = False

            # Duplicate dice values are treated as separate
            # dice so that doubles can be used four times.
            for index, die in enumerate(remaining_dice):

                legal_moves = Rules.generate_single_moves(
                    current_board,
                    player,
                    die
                )

                for move in legal_moves:
                    found_move = True

                    next_board = current_board.clone()

                    next_board.apply_move(player, move)

                    next_dice = (
                        remaining_dice[:index]
                        + remaining_dice[index + 1:]
                    )

                    search(
                        next_board,
                        next_dice,
                        sequence + [move]
                    )

            # No remaining die can produce a legal move.
            if not found_move:
                all_sequences.append(sequence)

        search(board, dice_values, [])

        if not all_sequences:
            return [[]]

        # Rule 1: use the maximum possible number of dice.
        max_moves = max(
            len(sequence)
            for sequence in all_sequences
        )

        best_sequences = [
            sequence
            for sequence in all_sequences
            if len(sequence) == max_moves
        ]

        # Rule 2: if only one of two different dice can be
        # played, the higher die must be used if possible.
        #
        # This rule applies to an ordinary two-dice roll,
        # not doubles.
        if (
            len(dice_values) == 2
            and dice_values[0] != dice_values[1]
            and max_moves == 1
        ):

            higher_die = max(dice_values)

            higher_die_sequences = [
                sequence
                for sequence in best_sequences
                if sequence[0].die == higher_die
            ]

            if higher_die_sequences:
                best_sequences = higher_die_sequences

        # Remove duplicate sequences.
        unique_sequences = []
        seen = set()

        for sequence in best_sequences:
            key = tuple(sequence)

            if key not in seen:
                seen.add(key)
                unique_sequences.append(sequence)

        return unique_sequences

    @staticmethod
    def is_legal_move(board, player, move, dice_values):
        """
        Check whether a move is part of at least one
        legal complete-turn sequence.
        """

        sequences = Rules.generate_legal_turns(
            board,
            player,
            dice_values
        )

        return any(
            move in sequence
            for sequence in sequences
        )

    @staticmethod
    def apply_turn(board, player, sequence):
        """Apply a complete sequence of already validated moves."""

        result = board.clone()

        for move in sequence:
            result.apply_move(player, move)

        return result

