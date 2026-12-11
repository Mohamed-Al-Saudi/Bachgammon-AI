
"""
game.py

Coordinates the Backgammon game.

Connects the board, dice, rules, and AI modules.
"""

from .models import Player, GameStatus
from .board import Board
from .dice import DiceManager
from .rules import Rules
from .ai import BackgammonAI


class BackgammonGame:
    """Main controller for the Backgammon game."""

    def __init__(self):
        self.board = Board()
        self.dice_manager = DiceManager()
        self.ai = BackgammonAI()

        self.current_player = Player.HUMAN
        self.status = GameStatus.PLAYING

        self.dice = None
        self.dice_values = []

        # Every entry is a possible remaining turn sequence.
        self.legal_sequences = []

        self.winner = None
        self.message = "Game started!"

        self.start_turn()

    def start_turn(self):
        """Roll dice and generate legal turn sequences."""

        if self.status == GameStatus.FINISHED:
            return

        self.dice = self.dice_manager.roll()
        self.dice_values = self.dice.available_values()

        self.legal_sequences = Rules.generate_legal_turns(
            self.board,
            self.current_player,
            self.dice_values
        )

        # If no move is possible, the player loses the turn.
        if not self.legal_sequences or all(
            len(sequence) == 0
            for sequence in self.legal_sequences
        ):
            self.message = (
                f"{self.player_name(self.current_player)} "
                "has no legal moves."
            )

            self.finish_turn()

        else:
            self.message = (
                f"{self.player_name(self.current_player)}'s turn. "
                f"Dice: {self.dice.die1}, {self.dice.die2}"
            )

    @staticmethod
    def player_name(player):
        """Return a readable player name."""
        return "Human" if player == Player.HUMAN else "Computer"

    def get_available_moves(self):
        """
        Return the distinct moves that can legally be played next.

        Only the first move of each remaining sequence is available.
        """

        moves = []

        for sequence in self.legal_sequences:

            if sequence:
                move = sequence[0]

                if move not in moves:
                    moves.append(move)

        return moves

    def play_human_move(self, move):
        """
        Apply one human move.

        The move must be the first move of at least one
        remaining legal sequence.
        """

        if self.status != GameStatus.PLAYING:
            return False

        if self.current_player != Player.HUMAN:
            return False

        matching_sequences = [
            sequence
            for sequence in self.legal_sequences
            if sequence and sequence[0] == move
        ]

        if not matching_sequences:
            self.message = "That move is not legal."
            return False

        # Apply the move to the real board.
        self.board.apply_move(Player.HUMAN, move)

        # Keep only sequences that begin with this move.
        # Remove the move already played from each sequence.
        self.legal_sequences = [
            sequence[1:]
            for sequence in matching_sequences
        ]

        if self.board.is_winner(Player.HUMAN):
            self.end_game(Player.HUMAN)
            return True

        self.message = f"Human played: {move}"

        # If every remaining sequence is empty,
        # the human has completed the turn.
        if all(
            len(sequence) == 0
            for sequence in self.legal_sequences
        ):
            self.finish_turn()

        return True

    def play_computer_turn(self):
        """Let the AI play its complete turn."""

        if self.status != GameStatus.PLAYING:
            return

        if self.current_player != Player.COMPUTER:
            return

        best_sequence = self.ai.choose_move_sequence(
            self.board,
            Player.COMPUTER,
            self.dice_values
        )

        if not best_sequence:
            self.message = "Computer has no legal moves."
            self.finish_turn()
            return

        for move in best_sequence:

            self.board.apply_move(
                Player.COMPUTER,
                move
            )

            self.message = f"Computer played: {move}"

            if self.board.is_winner(Player.COMPUTER):
                self.end_game(Player.COMPUTER)
                return

        self.finish_turn()

    def finish_turn(self):
        """Switch to the other player and begin their turn."""

        if self.status == GameStatus.FINISHED:
            return

        self.current_player = self.current_player.opponent

        self.start_turn()

    def end_game(self, winner):
        """Finish the game and record the winner."""

        self.status = GameStatus.FINISHED
        self.winner = winner

        self.message = (
            f"{self.player_name(winner)} wins!"
        )

    def reset(self):
        """Start a completely new game."""

        self.__init__()
