
# 🎲 Backgammon AI

An intelligent Backgammon game developed using Python as a collaborative university project by a team of six students.

The project combines traditional Backgammon game mechanics with Artificial Intelligence to create a playable Human vs Computer experience.

## 📌 Project Overview

Backgammon AI is a Python-based implementation of the traditional Backgammon board game.

The project allows a human player to compete against an AI opponent that analyzes possible moves and selects actions using a heuristic evaluation strategy.

### Main Objectives

- Implement the standard Backgammon game rules.
- Develop a complete and interactive graphical interface.
- Build an AI opponent capable of selecting strategic moves.
- Practice Artificial Intelligence concepts and software engineering principles.
- Develop a modular application collaboratively using Git and GitHub.

## ✨ Features

### Game Mechanics
- Standard Backgammon board setup.
- Two players: Human and Computer.
- Dice rolling.
- Doubles handling.
- Legal move generation.
- Checker movement.
- Hitting opponent blots.
- Bar entry rules.
- Bearing off.
- Turn management.
- Win detection.

### Artificial Intelligence
- Heuristic-based move evaluation.
- Legal move analysis.
- Strategic move selection.
- Basic positional evaluation.

### Graphical User Interface
- Interactive Backgammon board.
- Dice display.
- Checker selection and movement.
- Game status information.
- Human vs Computer gameplay.

## 🛠️ Technologies

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Pygame | Graphical interface |
| NumPy | Numerical operations |
| Pytest | Automated testing |
| Git | Version control |
| GitHub | Team collaboration |

## 📂 Project Structure

```text
backgammon-ai/
│
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── board.py
│   ├── dice.py
│   ├── rules.py
│   ├── ai.py
│   ├── game.py
│   └── gui.py
│
├── tests/
│   ├── test_board.py
│   ├── test_dice.py
│   └── test_rules.py
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DEVELOPMENT_PLAN.md
│   └── GITHUB_GUIDE.md
│
├── .gitignore
├── README.md
└── requirements.txt
```

## ⚙️ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Mohamed-Al-Saudi/Backgammon-AI.git
```

### 2. Navigate to the Project

```bash
cd Backgammon-AI
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

## ▶️ How to Run

From the project root directory:

```bash
python -m src.main
```

## 🧪 Running Tests

Run the automated tests using:

```bash
pytest -v
```

## 🧠 AI Approach

The AI opponent uses heuristic evaluation to compare possible game states.

The evaluation strategy can consider:

- Number of made points.
- Number of blots.
- Number of checkers on the bar.
- Number of borne-off checkers.
- Progress toward bearing off.
- Board positioning and strategic safety.

The AI evaluates available legal moves and chooses the move with the best estimated outcome.

## 👥 Team Members

This project is developed collaboratively by six team members.

| Member | Responsibility |
|---|---|
| Islam Soliman | Game Board and Data Models |
| Saif Hossam | Dice and Game Mechanics |
| Ahmed Omar | Backgammon Rules and Legal Moves |
| Mohamed Al-Saudi | Artificial Intelligence |
| Saif Khalifa | Graphical User Interface |
| Zaid Wael | Integration, Testing and Documentation |

Replace these placeholders with the actual team members and their assigned responsibilities.

## 🚀 Future Improvements

- Advanced AI strategies.
- Minimax search.
- Alpha-beta pruning.
- Reinforcement Learning.
- Difficulty levels.
- Player statistics.
- Game history and replay.
- Improved graphical design.

## 📚 Learning Outcomes

Through this project, the team aims to gain practical experience in:

- Artificial Intelligence.
- Search algorithms.
- Heuristic evaluation.
- Object-oriented programming.
- Software architecture.
- Testing and debugging.
- Git and GitHub collaboration.

## 📄 License

This project is developed for educational and academic purposes.
