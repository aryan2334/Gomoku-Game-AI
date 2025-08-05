from gui.interface import *
from source.AI import *
from gui.button import Button
import source.utils as utils
import source.gomoku as gomoku
import pygame
import sys
import argparse

pygame.init()

def parse_arguments():
    parser = argparse.ArgumentParser(description='Gomoku Game')
    parser.add_argument('mode', type=int, choices=[1, 2], 
                       help='1 for Player vs Player, 2 for Player vs AI')
    return parser.parse_args()


def display_coordinates(screen):
    """Display row numbers and column letters on the board"""
    font = pygame.font.Font(None, 24)
    # Draw row numbers (0-14)
    for i in range(15):
        text = font.render(str(i), True, (0, 0, 0))
        screen.blit(text, (5, utils.MARGIN + i * utils.GRID - 8))
    
    # Draw column letters (A-O)
    for j in range(15):
        letter = chr(65 + j)  # Convert number to uppercase letter (A=65 in ASCII)
        text = font.render(letter, True, (0, 0, 0))
        screen.blit(text, (utils.MARGIN + j * utils.GRID - 8, 5))
    pygame.display.update()


def generate_recommendations(ai):
    """Generate strategic recommendations with balanced priorities."""
    recommendations = []
    
    def evaluate_line_strength(i, j, player):
        """Evaluate line strength in all directions."""
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        max_score = 0

        for dir in directions:
            count = ai.countDirection(i, j, dir[0], dir[1], player)
            open_ends = 0

            # Check both ends
            if ai.isValid(i - dir[0], j - dir[1], False) and ai.boardMap[i - dir[0]][j - dir[1]] == 0:
                open_ends += 1
            if ai.isValid(i + (count+1)*dir[0], j + (count+1)*dir[1], False) and ai.boardMap[i + (count+1)*dir[0]][j + (count+1)*dir[1]] == 0:
                open_ends += 1

            # Calculate score based on count and open ends
            score = count * 300  # Higher base weight for longer sequences
            if open_ends > 0:
                score *= (1 + open_ends * 0.7)  # Higher weight for open ends
            max_score = max(max_score, score)
        return max_score

    for i in range(15):
        for j in range(15):
            if not ai.isValid(i, j):
                continue

            # Check for winning move
            ai.setState(i, j, -1)
            if ai.isFive(i, j, -1):
                recommendations.append((3000, f"WIN: ({i}, {chr(65+j)}) - Secure victory!"))
                ai.setState(i, j, 0)
                continue
            ai.setState(i, j, 0)

            # Block opponent's winning move
            ai.setState(i, j, 1)
            if ai.isFive(i, j, 1):
                recommendations.append((2500, f"BLOCK: ({i}, {chr(65+j)}) - Critical block needed!"))
                ai.setState(i, j, 0)
                continue
            ai.setState(i, j, 0)

            # Evaluate attack potential
            attack_score = evaluate_line_strength(i, j, -1)
            if attack_score >= 500:
                recommendations.append((attack_score, f"ATTACK: ({i}, {chr(65+j)}) - Create strong threat!"))

            # Evaluate defensive needs
            defend_score = evaluate_line_strength(i, j, 1)
            if defend_score >= 500:
                recommendations.append((defend_score, f"DEFEND: ({i}, {chr(65+j)}) - Block opponent threat!"))

            # Evaluate dual-purpose strategic moves
            dual_score = evaluate_dual_purpose(ai, i, j)
            if dual_score > 600:
                recommendations.append((dual_score, f"DUAL-PURPOSE: ({i}, {chr(65+j)}) - Strong attack and defense!"))

    # Sort recommendations by score
    recommendations.sort(key=lambda x: x[0], reverse=True)

    # Ensure diverse recommendations
    final_recommendations = []
    seen_types = set()

    for score, rec in recommendations:
        move_type = rec.split(':')[0]
        if move_type not in seen_types and len(final_recommendations) < 3:
            final_recommendations.append((score, rec))
            seen_types.add(move_type)

    # Print recommendations to terminal
    print("\nGenerated Recommendations:")
    for score, rec in final_recommendations:
        print(f"{rec} (Score: {score})")

    return [rec for _, rec in final_recommendations]

def draw_recommendation_dots(screen, recommendations):
    """Draw colored dots on recommended positions"""
    dot_radius = 5
    for rec in recommendations:
        # Extract coordinates from recommendation string
        # Format is like "ATTACK: (7, H)" or "DEFEND: (12, B)"
        parts = rec.split(": ")[1].strip("()").split(", ")
        i = int(parts[0])
        j = ord(parts[1]) - 65  # Convert letter back to number (A=0, B=1, etc.)
        
        # Calculate pixel position
        x = utils.MARGIN + j * utils.GRID
        y = utils.MARGIN + i * utils.GRID
        
        # Set color based on recommendation type
        if "ATTACK" in rec:
            color = (0, 255, 0)  # Green for attack
        elif "DEFEND" in rec:
            color = (255, 0, 0)  # Red for defense
        else:
            color = (0, 0, 255)  # Blue for other moves
            
        pygame.draw.circle(screen, color, (x, y), dot_radius)
    pygame.display.update()

def display_recommendations(screen, recommendations):
    """Display recommendations with fixed size and proper text handling."""
    rec_width = 350
    rec_height = 100
    rec_x = 20
    rec_y = utils.SIZE - 110

    # Create recommendation surface
    rec_surface = pygame.Surface((rec_width, rec_height))
    rec_surface.fill((40, 40, 40))

    # Setup fonts
    font = pygame.font.Font(None, 20)
    header_font = pygame.font.Font(None, 22)

    # Draw header
    header = header_font.render("Recommendations:", True, (255, 215, 0))
    rec_surface.blit(header, (10, 5))

    # Draw recommendations
    y_offset = 30
    if not recommendations:
        text = font.render("No recommendations available", True, (255, 255, 255))
        rec_surface.blit(text, (10, y_offset))
    else:
        for i, rec in enumerate(recommendations):
            if y_offset + 20 > rec_height:  # Prevent overflow
                break
            text = font.render(str(rec), True, (255, 255, 255))
            rec_surface.blit(text, (10, y_offset))
            y_offset += 20

    # Display on screen
    screen.blit(rec_surface, (rec_x, rec_y))
    pygame.display.update()


def clear_recommendations(screen):
    """Clear the recommendations area with perfect alignment."""
    clear_surface = pygame.Surface((350, 75))
    clear_surface.fill((40, 40, 40))
    screen.blit(clear_surface, (20, utils.SIZE - 90))
    pygame.display.update()

def evaluate_dual_purpose(ai, i, j):
    """Evaluate moves that serve both attack and defense."""
    score = 0

    # Test our move
    ai.setState(i, j, -1)

    # Check attack potential
    attack_value = ai.countPattern(i, j, (-1, -1), 100, {}, 1)

    # Test opponent's move here (defense potential)
    ai.setState(i, j, 1)
    defense_value = ai.countPattern(i, j, (1, 1), 100, {}, 1)

    # Combine scores for dual-purpose evaluation
    if attack_value > 0 and defense_value > 0:
        score = (attack_value + defense_value) * 150

        # Bonus for center proximity
        center_dist = abs(i - 7) + abs(j - 7)
        score += max(0, (14 - center_dist) * 20)

    ai.setState(i, j, 0)
    return score


def display_turn(screen, text):
    """Display current player's turn"""
    # Create a smaller surface for turn display
    turn_surface = pygame.Surface((150, 25))
    turn_surface.fill((50, 50, 50))
    
    # Use smaller font
    font = pygame.font.Font(None, 25)
    text_surface = font.render(text, True, (255, 255, 255))
    text_rect = text_surface.get_rect(center=(75, 12))
    turn_surface.blit(text_surface, text_rect)
    
    # Position at top center of the board
    screen.blit(turn_surface, (utils.SIZE//2 - 75, 10))
    pygame.display.update()


def startGame():
    pygame.init()
    ai = GomokuAI()
    game = GameUI(ai)
    button_black = Button(game.buttonSurf, 200, 290, "BLACK", 22)
    button_white = Button(game.buttonSurf, 340, 290, "WHITE", 22)
    
    game.colorState = {-1: "black", 1: "white", 0: "black"}
    game.ai.turn = -1
    
    game.drawMenu()
    game.drawButtons(button_black, button_white, game.screen)
    
    run = True
    color_selected = False
    
    while run:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.MOUSEBUTTONDOWN and pygame.mouse.get_pressed()[0]:
                mouse_pos = pygame.mouse.get_pos()
                
                if not color_selected:
                    if button_black.rect.collidepoint(mouse_pos):
                        game.colorState[-1] = "black"
                        game.colorState[1] = "white"
                        color_selected = True
                    elif button_white.rect.collidepoint(mouse_pos):
                        game.colorState[-1] = "white"
                        game.colorState[1] = "black"
                        color_selected = True
                    
                    if color_selected:
                        game.screen.blit(game.board, (0, 0))
                        display_coordinates(game.screen)
                        display_turn(game.screen, "Player 1's Turn")
                        pygame.display.update()
        
        if color_selected:
            main(game)

def main(game):
    end = False
    recommendations_shown = False  # Flag to control recommendations display
    
    while not end:
        turn = game.ai.turn
        color = game.colorState[turn]
        
        # Generate and display recommendations only once at the start of Player 1's turn
        if turn == -1 and not recommendations_shown:
            recommendations = generate_recommendations(game.ai)
            display_recommendations(game.screen, recommendations)
            recommendations_shown = True
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.MOUSEBUTTONDOWN and pygame.mouse.get_pressed()[0]:
                mouse_pos = pygame.mouse.get_pos()
                move_i, move_j = utils.pos_pixel2map(mouse_pos[0], mouse_pos[1])
                
                if game.ai.isValid(move_i, move_j):
                    game.ai.setState(move_i, move_j, turn)
                    game.drawPiece(color, move_i, move_j)
                    
                    # Clear recommendations after move
                    if turn == -1:
                        clear_recommendations(game.screen)
                        recommendations_shown = False
                    
                    # Check for win
                    if game.ai.isFive(move_i, move_j, turn):
                        winner = "Player 1" if turn == -1 else "Player 2"
                        display_turn(game.screen, f"{winner} Wins!")
                        pygame.time.wait(2000)
                        pygame.quit()
                        sys.exit()
                    
                    game.ai.turn *= -1
                    next_player = "Player 2's Turn" if turn == -1 else "Player 1's Turn"
                    display_turn(game.screen, next_player)

if __name__ == '__main__':
    startGame()