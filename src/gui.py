
"""
gui.py

Graphical user interface for Backgammon AI.

Uses Pygame to display the board and handle mouse interaction.
"""

import pygame

from .game import BackgammonGame
from .models import Player, GameStatus


class BackgammonGUI:
    """Handles the graphical interface and user interaction."""

    WIDTH = 1100
    HEIGHT = 750

    FPS = 60

    BACKGROUND = (35, 28, 35)
    BOARD_COLOR = (191, 135, 88)
    BOARD_BORDER = (75, 43, 30)
    LIGHT_POINT = (238, 205, 160)
    DARK_POINT = (130, 55, 48)

    HUMAN_COLOR = (245, 235, 210)
    COMPUTER_COLOR = (45, 45, 55)

    TEXT_COLOR = (245, 245, 245)
    SELECTED_COLOR = (40, 190, 110)
    LEGAL_COLOR = (60, 180, 230)

    def __init__(self):
        pygame.init()

        pygame.display.set_caption("Backgammon AI")

        self.screen = pygame.display.set_mode(
            (self.WIDTH, self.HEIGHT)
        )

        self.clock = pygame.time.Clock()

        self.title_font = pygame.font.SysFont(
            "Arial", 32, bold=True
        )

        self.font = pygame.font.SysFont(
            "Arial", 21
        )

        self.small_font = pygame.font.SysFont(
            "Arial", 16
        )

        self.game = BackgammonGame()

        self.selected_start = "not_selected"

        self.running = True

        self.margin = 70
        self.board_top = 110
        self.board_bottom = 640

        self.point_width = 45
        self.column_gap = 55

        self.top_y = 120
        self.bottom_y = 630

        self.board_rect = pygame.Rect(
            40, 90, 1020, 570
        )

        self.new_game_rect = pygame.Rect(
            850, 680, 180, 45
        )

    def point_position(self, point):
        """
        Convert a logical point number into screen coordinates.

        Top row:
            12, 13, 14, 15, 16, 17
            18, 19, 20, 21, 22, 23

        Bottom row:
            11, 10, 9, 8, 7, 6
            5, 4, 3, 2, 1, 0
        """

        if 12 <= point <= 17:
            column = point - 12
            x = 105 + column * 75
            y = self.top_y
            return x, y, True

        if 18 <= point <= 23:
            column = point - 18
            x = 625 + column * 75
            y = self.top_y
            return x, y, True

        if 6 <= point <= 11:
            column = 11 - point
            x = 105 + column * 75
            y = self.bottom_y
            return x, y, False

        if 0 <= point <= 5:
            column = 5 - point
            x = 625 + column * 75
            y = self.bottom_y
            return x, y, False

        raise ValueError("Invalid point number.")

    def get_point_from_mouse(self, position):
        """Find the board point nearest to the mouse click."""

        mouse_x, mouse_y = position

        # Clicks near the board's center bar do not represent points.
        if 535 <= mouse_x <= 595:
            return None

        # Decide whether the click belongs to the upper
        # or lower half of the board.
        if mouse_y < self.HEIGHT // 2:
            upper = True
        else:
            upper = False

        candidates = []

        for point in range(24):
            x, y, is_upper = self.point_position(point)

            if is_upper == upper:
                candidates.append(
                    (abs(mouse_x - x), point)
                )

        if not candidates:
            return None

        distance, point = min(candidates)

        if distance > 42:
            return None

        return point

    def draw_board(self):
        """Draw the board and its 24 triangular points."""

        pygame.draw.rect(
            self.screen,
            self.BOARD_COLOR,
            self.board_rect,
            border_radius=15
        )

        pygame.draw.rect(
            self.screen,
            self.BOARD_BORDER,
            self.board_rect,
            width=8,
            border_radius=15
        )

        for point in range(24):

            x, y, upper = self.point_position(point)

            color = (
                self.LIGHT_POINT
                if point % 2 == 0
                else self.DARK_POINT
            )

            if upper:
                triangle = [
                    (x - 25, y),
                    (x + 25, y),
                    (x, y + 210)
                ]
            else:
                triangle = [
                    (x - 25, y),
                    (x + 25, y),
                    (x, y - 210)
                ]

            pygame.draw.polygon(
                self.screen,
                color,
                triangle
            )

            # Point number.
            number_surface = self.small_font.render(
                str(point),
                True,
                self.BOARD_BORDER
            )

            number_y = 95 if upper else 645

            self.screen.blit(
                number_surface,
                (x - 7, number_y)
            )

        # Center bar.
        pygame.draw.rect(
            self.screen,
            self.BOARD_BORDER,
            (535, 110, 60, 530)
        )

    def draw_checkers(self):
        """Draw all checkers currently on the board."""

        for point in range(24):

            count = abs(self.game.board.points[point])

            if count == 0:
                continue

            x, y, upper = self.point_position(point)

            color = (
                self.HUMAN_COLOR
                if self.game.board.points[point] > 0
                else self.COMPUTER_COLOR
            )

            direction = 1 if upper else -1

            for index in range(min(count, 5)):

                checker_y = (
                    y + direction * (28 + index * 34)
                )

                pygame.draw.circle(
                    self.screen,
                    color,
                    (x, checker_y),
                    15
                )

                pygame.draw.circle(
                    self.screen,
                    self.BOARD_BORDER,
                    (x, checker_y),
                    15,
                    2
                )

            if count > 5:

                count_surface = self.small_font.render(
                    str(count),
                    True,
                    self.TEXT_COLOR
                )

                offset = 185 if upper else -185

                self.screen.blit(
                    count_surface,
                    (x - 6, y + offset)
                )

    def draw_selection(self):
        """Highlight the selected checker and legal destinations."""

        if self.selected_start == "not_selected":
            return

        available_moves = self.game.get_available_moves()

        # Highlight legal destination points.
        for move in available_moves:

            if move.start != self.selected_start:
                continue

            if move.end is None:
                continue

            x, y, upper = self.point_position(move.end)

            pygame.draw.circle(
                self.screen,
                self.LEGAL_COLOR,
                (x, y),
                24,
                4
            )

        # Highlight the selected starting point.
        if self.selected_start is not None:

            x, y, upper = self.point_position(
                self.selected_start
            )

            pygame.draw.circle(
                self.screen,
                self.SELECTED_COLOR,
                (x, y),
                30,
                4
            )

    def draw_dice(self):
        """Display the current dice values."""

        if self.game.dice is None:
            return

        die1 = self.game.dice.die1
        die2 = self.game.dice.die2

        dice_text = f"Dice: {die1} and {die2}"

        surface = self.font.render(
            dice_text,
            True,
            self.TEXT_COLOR
        )

        self.screen.blit(
            surface,
            (440, 35)
        )

    def draw_information(self):
        """Display player information and game messages."""

        current = self.game.player_name(
            self.game.current_player
        )

        title = self.title_font.render(
            "BACKGAMMON AI",
            True,
            self.TEXT_COLOR
        )

        self.screen.blit(title, (40, 30))

        turn_text = self.font.render(
            f"Current Turn: {current}",
            True,
            self.TEXT_COLOR
        )

        self.screen.blit(turn_text, (40, 680))

        human_text = self.font.render(
            (
                f"Human | Bar: "
                f"{self.game.board.bar[Player.HUMAN]} "
                f"| Off: "
                f"{self.game.board.borne_off[Player.HUMAN]}"
            ),
            True,
            self.TEXT_COLOR
        )

        computer_text = self.font.render(
            (
                f"Computer | Bar: "
                f"{self.game.board.bar[Player.COMPUTER]} "
                f"| Off: "
                f"{self.game.board.borne_off[Player.COMPUTER]}"
            ),
            True,
            self.TEXT_COLOR
        )

        self.screen.blit(human_text, (40, 710))
        self.screen.blit(computer_text, (600, 710))

        message = self.small_font.render(
            self.game.message,
            True,
            (255, 220, 100)
        )

        self.screen.blit(
            message,
            (40, 655)
        )

    def draw_bar(self):
        """Display the number of checkers on the bar."""

        human_count = self.game.board.bar[Player.HUMAN]
        computer_count = self.game.board.bar[Player.COMPUTER]

        text = self.small_font.render(
            f"C:{computer_count} | H:{human_count}",
            True,
            self.TEXT_COLOR
        )

        self.screen.blit(
            text,
            (540, 360)
        )

    def draw_new_game_button(self):
        """Draw the button used to restart the game."""

        pygame.draw.rect(
            self.screen,
            (50, 130, 90),
            self.new_game_rect,
            border_radius=8
        )

        text = self.font.render(
            "New Game",
            True,
            self.TEXT_COLOR
        )

        self.screen.blit(
            text,
            (875, 690)
        )

    def draw_winner(self):
        """Display the winner when the game ends."""

        if self.game.status != GameStatus.FINISHED:
            return

        overlay = pygame.Surface(
            (self.WIDTH, self.HEIGHT),
            pygame.SRCALPHA
        )

        overlay.fill((0, 0, 0, 170))

        self.screen.blit(overlay, (0, 0))

        winner_text = self.title_font.render(
            self.game.message,
            True,
            (255, 230, 100)
        )

        rectangle = winner_text.get_rect(
            center=(self.WIDTH // 2, self.HEIGHT // 2)
        )

        self.screen.blit(
            winner_text,
            rectangle
        )

    def draw(self):
        """Draw all graphical components."""

        self.screen.fill(self.BACKGROUND)

        self.draw_board()
        self.draw_checkers()
        self.draw_selection()
        self.draw_bar()
        self.draw_dice()
        self.draw_information()
        self.draw_new_game_button()
        self.draw_winner()

        pygame.display.flip()

    def handle_point_click(self, point):
        """Handle selecting a checker or moving it."""

        if point is None:
            return

        if self.game.current_player != Player.HUMAN:
            return

        if self.game.status != GameStatus.PLAYING:
            return

        available_moves = self.game.get_available_moves()

        # If a checker is already selected, try moving it.
        if self.selected_start != "not_selected":

            matching_moves = [
                move
                for move in available_moves
                if move.start == self.selected_start
                and move.end == point
            ]

            if matching_moves:

                self.game.play_human_move(
                    matching_moves[0]
                )

                self.selected_start = "not_selected"
                return

        # Otherwise, select a checker at this point.
        if self.game.board.checker_count(
            Player.HUMAN,
            point
        ) > 0:

            has_legal_move = any(
                move.start == point
                for move in available_moves
            )

            if has_legal_move:
                self.selected_start = point
                return

        # Clicking somewhere else cancels the selection.
        self.selected_start = "not_selected"

    def handle_bar_click(self, position):
        """Allow the human to select a checker from the bar."""

        x, y = position

        if not (535 <= x <= 595):
            return

        if self.game.current_player != Player.HUMAN:
            return

        if self.game.board.bar[Player.HUMAN] <= 0:
            return

        has_entry_move = any(
            move.start is None
            for move in self.game.get_available_moves()
        )

        if has_entry_move:
            self.selected_start = None

    def handle_mouse_click(self, position):
        """Process mouse clicks."""

        if self.new_game_rect.collidepoint(position):
            self.game.reset()
            self.selected_start = "not_selected"
            return

        if (
            self.game.status == GameStatus.FINISHED
            or self.game.current_player != Player.HUMAN
        ):
            return

        # The central bar is used to select a bar checker.
        self.handle_bar_click(position)

        # Try selecting a destination or another checker.
        point = self.get_point_from_mouse(position)

        self.handle_point_click(point)

    def run(self):
        """Start the main graphical application loop."""

        while self.running:

            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    self.running = False

                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        self.handle_mouse_click(
                            event.pos
                        )

            # Automatically play the computer's turn.
            if (
                self.game.status == GameStatus.PLAYING
                and self.game.current_player == Player.COMPUTER
            ):
                self.draw()

                pygame.time.delay(500)

                self.game.play_computer_turn()

                self.selected_start = "not_selected"

            self.draw()

            self.clock.tick(self.FPS)

        pygame.quit()

