
"""
test_board.py

Tests for the Backgammon Board module.
"""

import pytest

from src.board import Board
from src.models import Player, Move


@pytest.fixture
def board():
    """Create a fresh board for every test."""
    return Board()


def test_initial_board_has_24_points(board):
    """The board must contain exactly 24 points."""
    assert len(board.points) == 24


def test_initial_board_has_15_checkers_per_player(board):
    """Each player must start with 15 checkers."""

    assert board.total_checkers(Player.HUMAN) == 15
    assert board.total_checkers(Player.COMPUTER) == 15


def test_initial_checker_distribution(board):
    """Check the standard Backgammon starting position."""

    # Human checkers.
    assert board.points[23] == 2
    assert board.points[12] == 5
    assert board.points[7] == 3
    assert board.points[5] == 5

    # Computer checkers.
    assert board.points[0] == -2
    assert board.points[11] == -5
    assert board.points[16] == -3
    assert board.points[18] == -5


def test_initial_bar_and_borne_off_are_zero(board):
    """No checkers should start on the bar or borne off."""

    for player in Player:
        assert board.bar[player] == 0
        assert board.borne_off[player] == 0


def test_owner_at(board):
    """Check ownership of occupied and empty points."""

    assert board.owner_at(23) == Player.HUMAN
    assert board.owner_at(0) == Player.COMPUTER
    assert board.owner_at(10) is None


def test_checker_count(board):
    """Check the number of checkers at different points."""

    assert board.checker_count(Player.HUMAN, 23) == 2
    assert board.checker_count(Player.COMPUTER, 0) == 2

    assert board.checker_count(Player.HUMAN, 0) == 0
    assert board.checker_count(Player.COMPUTER, 23) == 0


def test_apply_human_move(board):
    """A human checker should move correctly."""

    move = Move(start=23, end=22, die=1)

    board.apply_move(Player.HUMAN, move)

    assert board.checker_count(Player.HUMAN, 23) == 1
    assert board.checker_count(Player.HUMAN, 22) == 1


def test_apply_computer_move(board):
    """A computer checker should move correctly."""

    move = Move(start=0, end=1, die=1)

    board.apply_move(Player.COMPUTER, move)

    assert board.checker_count(Player.COMPUTER, 0) == 1
    assert board.checker_count(Player.COMPUTER, 1) == 1


def test_hit_opponent_blot(board):
    """Landing on a single opponent checker must hit it."""

    # Clear the destination and place one computer checker.
    board.points[22] = -1

    move = Move(start=23, end=22, die=1)

    board.apply_move(Player.HUMAN, move)

    assert board.checker_count(Player.HUMAN, 22) == 1
    assert board.bar[Player.COMPUTER] == 1
    assert board.checker_count(Player.COMPUTER, 22) == 0


def test_cannot_hit_two_opponent_checkers(board):
    """A point with two opponent checkers is blocked."""

    board.points[22] = -2

    assert board.is_point_blocked(Player.HUMAN, 22)


def test_bar_entry_updates_board(board):
    """Entering from the bar must reduce the bar count."""

    board.bar[Player.HUMAN] = 1

    move = Move(start=None, end=22, die=2)

    board.apply_move(Player.HUMAN, move)

    assert board.bar[Player.HUMAN] == 0
    assert board.checker_count(Player.HUMAN, 22) == 1


def test_bearing_off_updates_counter(board):
    """Bearing off must increase the borne-off counter."""

    board.points[23] -= 1

    move = Move(start=23, end=None, die=6)

    board.apply_move(Player.HUMAN, move)

    assert board.borne_off[Player.HUMAN] == 1
    assert board.checker_count(Player.HUMAN, 23) == 1


def test_clone_creates_independent_board(board):
    """Changing a cloned board must not change the original."""

    cloned = board.clone()

    cloned.points[23] = 0

    assert board.points[23] == 2
    assert cloned.points[23] == 0


def test_winner_detection(board):
    """A player wins after bearing off all 15 checkers."""

    board.borne_off[Player.HUMAN] = 15

    assert board.is_winner(Player.HUMAN)
    assert not board.is_winner(Player.COMPUTER)


def test_total_checker_count_after_hit(board):
    """Hitting must not change the total number of checkers."""

    human_before = board.total_checkers(Player.HUMAN)
    computer_before = board.total_checkers(Player.COMPUTER)

    board.points[22] = -1

    move = Move(start=23, end=22, die=1)

    board.apply_move(Player.HUMAN, move)

    assert board.total_checkers(Player.HUMAN) == human_before
    assert board.total_checkers(Player.COMPUTER) == computer_before

