
"""
test_rules.py

Tests for the Backgammon Rules engine.
"""

import pytest

from src.models import Player, Move
from src.board import Board
from src.rules import Rules


@pytest.fixture
def board():
    """Create a fresh board for each test."""
    return Board()


def clear_board(board):
    """Remove all checkers and reset the board state."""

    board.points = [0] * 24

    board.bar = {
        Player.HUMAN: 0,
        Player.COMPUTER: 0,
    }

    board.borne_off = {
        Player.HUMAN: 0,
        Player.COMPUTER: 0,
    }


def test_human_moves_toward_zero(board):
    """Human movement must decrease the point number."""

    moves = Rules.generate_single_moves(
        board,
        Player.HUMAN,
        2
    )

    assert any(
        move.start == 23 and move.end == 21
        for move in moves
    )


def test_computer_moves_toward_twenty_three(board):
    """Computer movement must increase the point number."""

    moves = Rules.generate_single_moves(
        board,
        Player.COMPUTER,
        2
    )

    assert any(
        move.start == 0 and move.end == 2
        for move in moves
    )


def test_player_must_enter_from_bar(board):
    """A player with checkers on the bar cannot move other checkers."""

    board.bar[Player.HUMAN] = 1

    moves = Rules.generate_single_moves(
        board,
        Player.HUMAN,
        2
    )

    assert len(moves) == 1

    assert moves[0].start is None
    assert moves[0].end == 22


def test_bar_entry_is_blocked(board):
    """A checker cannot enter onto a point blocked by the opponent."""

    board.bar[Player.HUMAN] = 1

    # Human die 2 enters at point 22.
    board.points[22] = -2

    moves = Rules.generate_single_moves(
        board,
        Player.HUMAN,
        2
    )

    assert moves == []


def test_bar_entry_can_hit_blot(board):
    """Entering onto a single opponent checker must hit it."""

    board.bar[Player.HUMAN] = 1
    board.points[22] = -1

    moves = Rules.generate_single_moves(
        board,
        Player.HUMAN,
        2
    )

    assert any(
        move.start is None and move.end == 22
        for move in moves
    )

    board.apply_move(Player.HUMAN, moves[0])

    assert board.bar[Player.HUMAN] == 0
    assert board.bar[Player.COMPUTER] == 1


def test_cannot_move_to_blocked_point(board):
    """A player cannot land on two or more opponent checkers."""

    clear_board(board)

    board.points[10] = 1
    board.points[8] = -2

    moves = Rules.generate_single_moves(
        board,
        Player.HUMAN,
        2
    )

    assert not any(
        move.start == 10 and move.end == 8
        for move in moves
    )


def test_can_hit_opponent_blot(board):
    """A player can land on a point with one opponent checker."""

    clear_board(board)

    board.points[10] = 1
    board.points[8] = -1

    moves = Rules.generate_single_moves(
        board,
        Player.HUMAN,
        2
    )

    assert any(
        move.start == 10 and move.end == 8
        for move in moves
    )


def test_cannot_bear_off_before_home(board):
    """Bearing off is forbidden while a checker is outside home."""

    assert not Rules.all_checkers_in_home(
        board,
        Player.HUMAN
    )


def test_human_all_checkers_in_home(board):
    """Human checkers must all be in points 0 through 5."""

    clear_board(board)

    board.points[0] = 5
    board.points[2] = 5
    board.points[5] = 5

    assert Rules.all_checkers_in_home(
        board,
        Player.HUMAN
    )


def test_computer_all_checkers_in_home(board):
    """Computer checkers must all be in points 18 through 23."""

    clear_board(board)

    board.points[18] = -5
    board.points[20] = -5
    board.points[23] = -5

    assert Rules.all_checkers_in_home(
        board,
        Player.COMPUTER
    )


def test_bar_prevents_bearing_off(board):
    """A player with a checker on the bar cannot bear off."""

    clear_board(board)

    board.points[2] = 14
    board.bar[Player.HUMAN] = 1

    assert not Rules.all_checkers_in_home(
        board,
        Player.HUMAN
    )


def test_exact_bearing_off_human(board):
    """A human checker can bear off using its exact distance."""

    clear_board(board)

    board.points[2] = 15

    assert Rules.can_bear_off(
        board,
        Player.HUMAN,
        start=2,
        die=3
    )


def test_exact_bearing_off_computer(board):
    """A computer checker can bear off using its exact distance."""

    clear_board(board)

    board.points[21] = -15

    assert Rules.can_bear_off(
        board,
        Player.COMPUTER,
        start=21,
        die=3
    )


def test_oversized_die_can_bear_off_human(board):
    """An oversized die can bear off when no checker is farther away."""

    clear_board(board)

    board.points[2] = 15

    assert Rules.can_bear_off(
        board,
        Player.HUMAN,
        start=2,
        die=5
    )


def test_oversized_die_cannot_skip_farther_human_checker(board):
    """An oversized die cannot skip a checker farther from the exit."""

    clear_board(board)

    board.points[2] = 14
    board.points[4] = 1

    assert not Rules.can_bear_off(
        board,
        Player.HUMAN,
        start=2,
        die=5
    )


def test_oversized_die_cannot_skip_farther_computer_checker(board):
    """Computer cannot skip a checker farther from its exit."""

    clear_board(board)

    board.points[21] = -14
    board.points[19] = -1

    assert not Rules.can_bear_off(
        board,
        Player.COMPUTER,
        start=21,
        die=5
    )


def test_generate_double_moves(board):
    """Doubles should permit four moves when all are possible."""

    clear_board(board)

    board.points[20] = 15

    sequences = Rules.generate_legal_turns(
        board,
        Player.HUMAN,
        [1, 1, 1, 1]
    )

    assert sequences

    assert all(
        len(sequence) == 4
        for sequence in sequences
    )


def test_maximum_dice_usage(board):
    """The player must use as many dice as possible."""

    clear_board(board)

    board.points[10] = 1
    board.points[20] = 14

    sequences = Rules.generate_legal_turns(
        board,
        Player.HUMAN,
        [1, 2]
    )

    assert sequences

    assert all(
        len(sequence) == 2
        for sequence in sequences
    )


def test_higher_die_rule(board):
    """
    If only one of two different dice can be used,
    the higher die must be used if possible.
    """

    clear_board(board)

    # One human checker at point 1.
    # Point 0 is blocked by the opponent.
    # Die 1 cannot be used.
    # Die 2 can be used to bear off.
    board.points[1] = 1
    board.points[0] = -2

    sequences = Rules.generate_legal_turns(
        board,
        Player.HUMAN,
        [1, 2]
    )

    assert sequences

    assert all(
        len(sequence) == 1
        for sequence in sequences
    )

    assert all(
        sequence[0].die == 2
        for sequence in sequences
    )


def test_no_legal_moves_returns_empty_sequence(board):
    """A player with no available moves should pass."""

    clear_board(board)

    board.bar[Player.HUMAN] = 1

    # Block all six possible human entry points.
    for point in range(18, 24):
        board.points[point] = -2

    sequences = Rules.generate_legal_turns(
        board,
        Player.HUMAN,
        [1, 2]
    )

    assert sequences == [[]]


def test_apply_turn_returns_new_board(board):
    """Applying a turn should not modify the original board."""

    clear_board(board)

    board.points[10] = 1

    move = Move(
        start=10,
        end=8,
        die=2
    )

    result = Rules.apply_turn(
        board,
        Player.HUMAN,
        [move]
    )

    assert board.points[10] == 1
    assert result.points[10] == 0
    assert result.points[8] == 1


def test_is_legal_move(board):
    """A move in a legal complete sequence should be accepted."""

    moves = Rules.generate_legal_turns(
        board,
        Player.HUMAN,
        [1, 2]
    )

    first_move = moves[0][0]

    assert Rules.is_legal_move(
        board,
        Player.HUMAN,
        first_move,
        [1, 2]
    )


def test_invalid_move_is_not_legal(board):
    """A move that violates the dice roll should be rejected."""

    invalid_move = Move(
        start=23,
        end=20,
        die=3
    )

    assert not Rules.is_legal_move(
        board,
        Player.HUMAN,
        invalid_move,
        [1, 2]
    )

