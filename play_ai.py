from gui.interface import *
from source.AI import *
from gui.button import Button
import source.utils as utils
import source.gomoku as gomoku
import pygame
import yaml
import google.generativeai as genai

# Game initializer function
# Link interface with gomoku moves and AI
# Script to be run


pygame.init()

def startGame():
    pygame.init()
    # Initializations
    ai = GomokuAI()
    game = GameUI(ai)
    game_moves = []  # List to store all moves
    button_black = Button(game.buttonSurf, 200, 290, "BLACK", 22)
    button_white = Button(game.buttonSurf, 340, 290, "WHITE", 22)

    game.drawMenu()
    game.drawButtons(button_black, button_white, game.screen)
    
    run = True
    while run:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.MOUSEBUTTONDOWN and pygame.mouse.get_pressed()[0]:
                mouse_pos = pygame.mouse.get_pos()
                game.checkColorChoice(button_black, button_white, mouse_pos)
                game.screen.blit(game.board, (0,0))
                pygame.display.update()
                
                if game.ai.turn == 1:
                    game.ai.firstMove()
                    game.drawPiece('black', game.ai.currentI, game.ai.currentJ)
                    pygame.display.update()
                    game.ai.turn *= -1
                
                main(game)
                pygame.quit()
                return

        pygame.display.update()   
    pygame.quit()
    
def display_turn(screen, current_turn):
    font = pygame.font.SysFont('Arial', 16)  # Smaller font size
    # Small rectangle at top-left corner
    screen.fill((255, 255, 255), (10, 10, 100, 25))
    turn_text = "Player's Turn" if current_turn == -1 else "AI's Turn"
    text_surface = font.render(turn_text, True, (0, 0, 0))
    screen.blit(text_surface, (15, 15))  # Positioned in top-left corner
    pygame.display.update()

def display_winner(screen, winner):
    font = pygame.font.SysFont('Arial', 16)  # Smaller font size
    screen.fill((255, 255, 255), (10, 10, 100, 25))
    winner_text = f"{winner} Wins!"
    text_surface = font.render(winner_text, True, (0, 0, 0))
    screen.blit(text_surface, (15, 15))
    pygame.display.update()
    
def print_recommendations(game_moves):
    
    # Load the API key from the YAML file
    with open("assets/api_details.yaml", "r") as file:
        config = yaml.safe_load(file)
    
    # Configure the API key
    api_key = config["api_key"]
    prompt_template = config["prompt"]
    genai.configure(api_key=api_key)

    # Load the model
    model = genai.GenerativeModel('gemini-pro')
    # Convert game_moves to a string representation
    moves_str = "\n".join([f"Player: {move['player']}, Move: {move['move']}" for move in game_moves])
    
    # Create the prompt
    prompt = ( prompt_template + f"Moves:\n{moves_str}")
    
    # Generate content using the AI model
    try:
        response = model.generate_content(prompt)
        
        # Strip '**' from the start and end of each line in the AI response
        stripped_response = "\n".join(line.strip("**") for line in response.text.split("\n"))
        
        print("\nRecommendations:\n", stripped_response)
    except Exception as e:
        print("Error generating recommendations:", e)
    

def main(game):
    pygame.init()
    end = False
    result = None  # Initialize result
    game_moves = []  # Initialize moves list

    while not end:
        turn = game.ai.turn
        color = game.colorState[turn]

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                end = True
                return

            # AI's turn
            if turn == 1:
                display_turn(game.screen, turn)
                move_i, move_j = gomoku.ai_move(game.ai)
                game.ai.setState(move_i, move_j, turn)
                game.ai.rollingHash ^= game.ai.zobristTable[move_i][move_j][0]
                game.ai.emptyCells -= 1

                game.drawPiece(color, move_i, move_j)
                pygame.display.update()  # Update display immediately after AI move
                game_moves.append({
                    'player': 'AI',
                    'move': (move_i, move_j)
                })
                result = game.ai.checkResult()
                if result is not None:  # Check if there's a winner
                    break  # Exit event loop to process winner
                game.ai.turn *= -1

            # Human's turn
            if turn == -1:
                display_turn(game.screen, turn)
                if event.type == pygame.MOUSEBUTTONDOWN and pygame.mouse.get_pressed()[0]:
                    mouse_pos = pygame.mouse.get_pos()
                    human_move = utils.pos_pixel2map(mouse_pos[0], mouse_pos[1])
                    move_i = human_move[0]
                    move_j = human_move[1]

                    if game.ai.isValid(move_i, move_j):
                        game.ai.boardValue = game.ai.evaluate(move_i, move_j, game.ai.boardValue, -1, game.ai.nextBound)
                        game.ai.updateBound(move_i, move_j, game.ai.nextBound)
                        game.ai.currentI, game.ai.currentJ = move_i, move_j
                        game.ai.setState(move_i, move_j, turn)
                        game.ai.rollingHash ^= game.ai.zobristTable[move_i][move_j][1]
                        game.ai.emptyCells -= 1

                        game.drawPiece(color, move_i, move_j)
                        pygame.display.update()  # Update display immediately after Human move
                        game_moves.append({
                            'player': 'Human',
                            'move': (move_i, move_j)
                        })
                        result = game.ai.checkResult()
                        if result is not None:  # Check if there's a winner
                            break  # Exit event loop to process winner
                        game.ai.turn *= -1

        if result is not None:  # Process winner outside the event loop
            winner = "Player" if turn == -1 else "AI"
            display_winner(game.screen, winner)  # Display who won on the board
            print("\nGame Moves:", game_moves)  # Print all moves made during the game
            
            print("\nGenerating Recommendations...")
            print_recommendations(game_moves)  # Generate recommendations using AI API
            
            pygame.time.delay(2000)  # Delay before closing (2000 ms = 2 seconds)
            end = True


if __name__ == '__main__':
    startGame()