# Gomoku AI Game

## Overview
This project implements an interactive Gomoku game featuring two modes:
- **Player vs Player**: Two human players can compete on a 15x15 board.
- **Player vs AI**: A human player competes against an AI opponent that makes intelligent decisions and provides real-time recommendations for improving gameplay.

The AI is designed using advanced techniques such as heuristic evaluation, dynamic boundary management, and Zobrist hashing, ensuring optimal moves with computational efficiency. Additionally, the system offers strategic recommendations to help players learn and improve their gameplay.


---

## Features
1. **Interactive Gameplay**:
   - A user-friendly interface built with Pygame.
   - Real-time feedback on moves and game status.

2. **AI-Powered Opponent**:
   - Implements decision-making using Minimax with Alpha-Beta Pruning.
   - Evaluates board states dynamically to balance attack and defense strategies.

3. **Strategic Recommendations**:
   - Provides actionable feedback to human players to enhance their skills.
   - Categorizes recommendations into attack, defense, and dual-purpose strategies.

4. **Efficient Computation**:
   - Uses Zobrist hashing to optimize state management.
   - Dynamic boundary management reduces unnecessary computations by focusing on relevant areas of the board.


---

## Installation

### Prerequisites
Ensure you have Python 3.8 or higher installed on your system.

### Steps
1. Clone or download the project files into your local directory.
2. Navigate to the project folder in your terminal or command prompt.
3. Install the required libraries using the following command:
   ```bash
   pip install -r requirements.txt


---

# How to Run

## Player vs AI Mode
1. Open a terminal or command prompt in the project directory.
2. Run the following command:
   ```bash
   python main.py 1
   ```
3. Follow the on-screen instructions to start a game against the AI.

## Player vs Player Mode
1. Open a terminal or command prompt in the project directory.
2. Run the following command:
   ```bash
   python main.py 2
   ```
3. Follow the on-screen instructions to start a game between two human players.


---


# Controls and Gameplay Instructions

## Starting the Game:
- For **Player vs AI**, select your color (Black or White) at the start of the game.
- For **Player vs Player**, both players take turns placing pieces on the board.

## Making Moves:
- Click on an empty cell to place your piece during your turn.

## Winning Condition:
- The first player to align five consecutive pieces horizontally, vertically, or diagonally wins.

## AI Recommendations:
- In **Player vs AI** mode, recommendations are displayed to help you make better moves.


---

# File Structure

- `play_ai.py`: Main script for Player vs AI mode.
- `play_human.py`: Main script for Player vs Player mode.
- `gui/`: Contains GUI-related modules for rendering the game interface.
- `source/`: Contains core logic for AI decision-making, utilities, and Gomoku rules.


---

# Key Features of AI

- **Dynamic Boundary Management**: Focuses computations only on relevant areas of the board.
- **Zobrist Hashing**: Efficiently tracks unique board states for faster decision-making.
- **Pattern-Based Evaluation**: Heuristic scoring based on predefined patterns for strategic depth.


---

# Future Enhancements

- Expand recommendation capabilities with more detailed explanations of suggested moves.
- Add support for online multiplayer mode.
- Implement adaptive learning to improve AI performance over time based on player behavior.

