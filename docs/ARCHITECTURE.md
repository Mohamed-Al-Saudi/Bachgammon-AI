
# System Architecture — Backgammon AI

## 1. Introduction

Backgammon AI is a Python-based implementation of the traditional Backgammon board game.

The system allows a human player to compete against a computer-controlled opponent powered by Artificial Intelligence.

The application follows a modular architecture, separating game logic, data models, AI decision-making, and graphical interface components.

This separation makes the project easier to understand, test, maintain, and develop collaboratively.

## 2. High-Level Architecture

The application consists of five main layers:

1. Data Models
2. Game Board and State Management
3. Game Rules and Move Validation
4. Artificial Intelligence
5. Graphical User Interface

### Architecture Diagram

```text
                  HUMAN PLAYER
                       |
                       v
              +------------------+
              |   Graphical UI   |
              |     gui.py       |
              +------------------+
                       |
                       v
              +------------------+
              |   Game Manager   |
              |     game.py      |
              +------------------+
                       |
          +------------+------------+
          |            |            |
          v            v            v
     +---------+  +---------+  +---------+
     |  Board  |  |  Dice   |  |  Rules  |
     | board.py|  | dice.py |  |rules.py |
     +---------+  +---------+  +---------+
          |            |            |
          +------------+------------+
                       |
                       v
              +------------------+
              |   AI Engine      |
              |     ai.py        |
              +------------------+
                       |
                       v
              +------------------+
              |  Data Models     |
              |    models.py     |
              +------------------+
```

## 3. Project Modules

### 3.1 models.py

Purpose: Define the fundamental data structures used throughout the game.

Responsibilities:

- Represent checkers and player information.
- Represent game state.
- Represent dice values.
- Represent individual moves.
- Define shared data structures and enumerations.

### 3.2 board.py

Purpose: Manage the Backgammon board.

Responsibilities:

- Represent the 24 board points.
- Track checker positions.
- Track checkers on the bar.
- Track borne-off checkers.
- Initialize the standard starting position.
- Provide board-state access and update operations.

### 3.3 dice.py

Purpose: Handle dice operations.

Responsibilities:

- Generate two random dice values.
- Detect doubles.
- Convert dice results into available movement values.
- Track remaining dice during a turn.

### 3.4 rules.py

Purpose: Implement the official Backgammon rules.

Responsibilities:

- Determine whether a move is legal.
- Validate checker movement.
- Enforce movement direction.
- Enforce bar-entry priority.
- Handle hitting opponent blots.
- Validate bearing-off moves.
- Enforce maximum dice usage.
- Enforce the higher-die rule when applicable.
- Generate all legal complete-turn move sequences.

### 3.5 ai.py

Purpose: Implement the computer opponent.

Responsibilities:

- Analyze available legal moves.
- Evaluate possible resulting board positions.
- Assign heuristic scores to positions.
- Select the move sequence with the highest evaluation.
- Support future AI improvements.

Initial AI strategy:

Heuristic evaluation considers:

- Checkers borne off.
- Checkers on the bar.
- Number of blots.
- Made points.
- Progress toward bearing off.
- Overall checker distribution.

### 3.6 game.py

Purpose: Coordinate the complete game.

Responsibilities:

- Manage turns.
- Manage current player.
- Handle dice rolling.
- Coordinate legal move generation.
- Apply selected moves.
- Detect game completion.
- Communicate with the AI engine.

### 3.7 gui.py

Purpose: Provide the graphical user interface.

Responsibilities:

- Draw the Backgammon board.
- Display checkers.
- Display dice.
- Handle mouse interactions.
- Highlight selectable checkers and legal destinations.
- Display game status.
- Show the winner.

### 3.8 main.py

Purpose: Application entry point.

Responsibilities:

- Initialize the game.
- Initialize the graphical interface.
- Start the main application loop.

## 4. Data Flow

The following describes a normal human turn:

1. The human player requests a dice roll.
2. The Dice module generates the dice values.
3. The Game Manager requests legal moves from the Rules module.
4. The GUI displays available legal moves.
5. The human selects a checker and destination.
6. The Rules module validates the selected move.
7. The Board module updates the game state.
8. The Game Manager checks whether the turn is complete.
9. The game switches to the computer player.

For a computer turn:

1. The Game Manager requests legal moves.
2. The Rules module generates all legal complete-turn sequences.
3. The AI evaluates each available sequence.
4. The AI selects the best sequence.
5. The Game Manager applies the selected moves.
6. The Board is updated.
7. The game checks for a winner.

## 5. Design Principles

The project follows these principles:

### Modularity

Every module has a specific responsibility.

### Separation of Concerns

Game rules should not depend on graphical interface code.

The AI should not directly manipulate graphical objects.

### Reusability

Game logic should be usable independently of the GUI.

### Testability

Core functionality should be testable without launching the graphical interface.

### Maintainability

Functions and classes should have clear names and explanatory comments.

## 6. AI Design

The initial AI implementation uses heuristic evaluation.

The AI does not simply choose a random legal move.

Instead, it:

1. Generates legal move sequences.
2. Simulates the resulting positions.
3. Evaluates each resulting position.
4. Compares the evaluation scores.
5. Selects the highest-scoring move.

A possible evaluation function is:

```text
Score =
    (Borne Off × Weight 1)
  - (Bar Checkers × Weight 2)
  - (Blots × Weight 3)
  + (Made Points × Weight 4)
  + (Progress × Weight 5)
```

The weights should be adjusted through testing.

## 7. Testing Strategy

The project uses Pytest.

Tests are organized into separate files:

- test_board.py: Board initialization and state updates.
- test_dice.py: Dice generation and doubles.
- test_rules.py: Legal moves and special rules.

The AI should also be tested against known board positions.

## 8. Future Architecture Improvements

Possible improvements include:

- Minimax search.
- Alpha-beta pruning.
- Monte Carlo Tree Search.
- Reinforcement Learning.
- Difficulty levels.
- Save and load game functionality.

