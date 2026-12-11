
"""
main.py

Application entry point.

Run the game from the project root using:

    python -m src.main
"""

from src.gui import BackgammonGUI


def main():
    """Initialize and run the Backgammon application."""

    application = BackgammonGUI()
    application.run()


if __name__ == "__main__":
    main()

