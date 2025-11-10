import pygame
import random
import sqlite3
import time

# Initialize Pygame
pygame.init()

# Screen dimensions
START_SCREEN_WIDTH, START_SCREEN_HEIGHT = 600, 400  # Tablet-sized start screen
GAME_SCREEN = pygame.display.set_mode((0, 0), pygame.FULLSCREEN | pygame.HWSURFACE | pygame.DOUBLEBUF)
SCREEN_WIDTH, SCREEN_HEIGHT = pygame.display.get_surface().get_size()
pygame.display.set_caption("Flappy Bird with Leaderboard")

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
SKY_COLOR = (135, 206, 235)

# Bird settings
BIRD_WIDTH = 75
BIRD_HEIGHT = 75
BIRD_X = SCREEN_WIDTH // 4
BIRD_Y = SCREEN_HEIGHT // 2
BIRD_IMG = pygame.image.load('bird.png').convert_alpha()  # Load bird image
BIRD_IMG = pygame.transform.scale(BIRD_IMG, (BIRD_WIDTH, BIRD_HEIGHT))  # Scale bird image

# Pipe settings
PIPE_WIDTH = 50
PIPE_GAP = 200 
PIPE_SPEED = 5

# Game variables
gravity = 0.6
bird_movement = 0
score = 0
game_active = True
show_leaderboard = False
show_admin_panel = False
show_login_screen = False

# Font
font = pygame.font.Font(None, 36)

# Initialize the database
conn = sqlite3.connect('leaderboard.db')
c = conn.cursor()
c.execute('''
    CREATE TABLE IF NOT EXISTS leaderboard (
        first_name TEXT,
        last_name TEXT,
        country TEXT,
        score INTEGER,
        UNIQUE(first_name, last_name, country)
    )
''')
conn.commit()

# Functions to interact with the database
def insert_score(first_name, last_name, country, score):
    c.execute('SELECT score FROM leaderboard WHERE first_name = ? AND last_name = ? AND country = ?', (first_name, last_name, country))
    result = c.fetchone()
    if result is None:
        c.execute('INSERT INTO leaderboard (first_name, last_name, country, score) VALUES (?, ?, ?, ?)', (first_name, last_name, country, score))
    else:
        if score > result[0]:
            c.execute('UPDATE leaderboard SET score = ? WHERE first_name = ? AND last_name = ? AND country = ?', (score, first_name, last_name, country))
    conn.commit()

def get_leaderboard():
    c.execute('SELECT first_name, last_name, country, score FROM leaderboard ORDER BY score DESC LIMIT 10')
    return c.fetchall()

def get_all_players():
    c.execute('SELECT first_name, last_name, country, score FROM leaderboard ORDER BY score DESC')
    return c.fetchall()

def get_top_3_players():
    c.execute('SELECT first_name, last_name, country, score FROM leaderboard ORDER BY score DESC LIMIT 3')
    return c.fetchall()

def delete_all_players():
    c.execute('DELETE FROM leaderboard')
    conn.commit()

# Loading screen with progress bar
def display_loading_screen():
    loading_start_time = time.time()
    loading_duration = 5  # seconds
    while time.time() - loading_start_time < loading_duration:
        GAME_SCREEN.fill(WHITE)
        
        # Display loading text
        loading_text = font.render("Loading...", True, BLACK)
        GAME_SCREEN.blit(loading_text, (SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT // 2 - 50))
        
        # Draw progress bar
        progress = (time.time() - loading_start_time) / loading_duration
        pygame.draw.rect(GAME_SCREEN, BLACK, (SCREEN_WIDTH // 4, SCREEN_HEIGHT // 2, SCREEN_WIDTH // 2, 30), 2)
        pygame.draw.rect(GAME_SCREEN, BLUE, (SCREEN_WIDTH // 4, SCREEN_HEIGHT // 2, (SCREEN_WIDTH // 2) * progress, 30))
        
        pygame.display.flip()
        pygame.time.delay(50)

# Get player information
def get_player_info():
    info = {'first_name': '', 'last_name': '', 'country': ''}
    fields = ['first_name', 'last_name', 'country']
    field_idx = 0
    input_active = True
    cursor_visible = True
    cursor_timer = 0
    cursor_switch_interval = 500  # milliseconds
    cursor_position = 0  # Cursor position within the text

    while input_active:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    if field_idx < len(fields) - 1:
                        field_idx += 1
                        cursor_position = 0  # Reset cursor position
                    else:
                        input_active = False
                elif event.key == pygame.K_BACKSPACE:
                    info[fields[field_idx]] = info[fields[field_idx]][:-1]
                    cursor_position = max(0, cursor_position - 1)  # Move cursor back
                else:
                    info[fields[field_idx]] += event.unicode
                    cursor_position += 1

        # Handle cursor blinking
        current_time = pygame.time.get_ticks()
        if current_time - cursor_timer > cursor_switch_interval:
            cursor_visible = not cursor_visible
            cursor_timer = current_time

        GAME_SCREEN.fill(BLACK)  # Set background to black
        for i, field in enumerate(fields):
            text = f"Enter {field.replace('_', ' ').title()}: " + info[field]
            if field_idx == i:  # Only show cursor on the active field
                if cursor_visible:
                    text += "|"  # Add cursor
            text_surface = font.render(text, True, WHITE)  # White text
            text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, START_SCREEN_HEIGHT // 2 - 60 + i * 30))  # Center align
            GAME_SCREEN.blit(text_surface, text_rect)
        pygame.display.flip()

    return info['first_name'], info['last_name'], info['country']

def display_leaderboard():
    leaderboard = get_leaderboard()
    leaderboard_background = pygame.image.load('leaderboard_background.png')
    leaderboard_background = pygame.transform.scale(leaderboard_background, (SCREEN_WIDTH, SCREEN_HEIGHT))
    GAME_SCREEN.blit(leaderboard_background, (0, 0))

    # Sort players by score (highest to lowest)
    leaderboard.sort(key=lambda x: x[3], reverse=True)

    # Calculate text positions dynamically
    text_height = 30
    top_margin = (SCREEN_HEIGHT - len(leaderboard) * text_height) // 2

    # Add player names and scores
    for idx, (first_name, _, _, scr) in enumerate(leaderboard):
        text = f"{idx + 1}. {first_name}: {scr}"
        text_surface = font.render(text, True, WHITE)
        text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, top_margin + idx * text_height))
        GAME_SCREEN.blit(text_surface, text_rect)
    
    # Add prompts
    continue_surface = font.render("Press Enter to Restart", True, WHITE)
    exit_surface = font.render("Press Esc to Exit", True, WHITE)
    admin_surface = font.render("Press Shift to Enter Admin Panel", True, WHITE)
    
    continue_rect = continue_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 150))
    exit_rect = exit_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 100))
    admin_rect = admin_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
    
    GAME_SCREEN.blit(continue_surface, continue_rect)
    GAME_SCREEN.blit(exit_surface, exit_rect)
    GAME_SCREEN.blit(admin_surface, admin_rect)

    pygame.display.flip()

# Display admin login screen
def display_login_screen():
    info = {'username': '', 'password': ''}
    fields = ['username', 'password']
    field_idx = 0
    input_active = True
    cursor_visible = True
    cursor_timer = 0
    cursor_switch_interval = 500  # milliseconds
    cursor_position = 0  # Cursor position within the text

    while input_active:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    if field_idx < len(fields) - 1:
                        field_idx += 1
                        cursor_position = 0  # Reset cursor position
                    else:
                        input_active = False
                elif event.key == pygame.K_BACKSPACE:
                    info[fields[field_idx]] = info[fields[field_idx]][:-1]
                    cursor_position = max(0, cursor_position - 1)  # Move cursor back
                else:
                    info[fields[field_idx]] += event.unicode
                    cursor_position += 1

        # Handle cursor blinking
        current_time = pygame.time.get_ticks()
        if current_time - cursor_timer > cursor_switch_interval:
            cursor_visible = not cursor_visible
            cursor_timer = current_time

        GAME_SCREEN.fill(BLACK)  # Set background to black
        for i, field in enumerate(fields):
            text = f"Enter {field}: " + ('*' * len(info[field]) if field == 'password' else info[field])
            if field_idx == i:  # Only show cursor on the active field
                if cursor_visible:
                    text += "|"  # Add cursor
                text_surface = font.render(text, True, WHITE)  # White text
            else:
                text_surface = font.render(text, True, WHITE)  # White text
            text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, START_SCREEN_HEIGHT // 2 - 60 + i * 30))  # Center align
            GAME_SCREEN.blit(text_surface, text_rect)
        pygame.display.flip()

    if info['username'] == 'Gojo' and info['password'] == 'satoru':
        return True
    return False

# Display admin panel
def display_admin_panel():
    global show_admin_panel, show_leaderboard
    
    GAME_SCREEN.fill(BLACK)  # Set background to black
    admin_surface = font.render('Admin Panel', True, WHITE)  # White text
    admin_rect = admin_surface.get_rect(center=(SCREEN_WIDTH // 2, START_SCREEN_HEIGHT // 4))  # Center align
    GAME_SCREEN.blit(admin_surface, admin_rect)

    options = ["1. Show all Players", "2. Show Top 3 Scoring Players", "3. Delete all Players and Clear Database", "4. Back to the Game"]
    for idx, option in enumerate(options):
        option_surface = font.render(option, True, WHITE)  # White text
        option_rect = option_surface.get_rect(center=(SCREEN_WIDTH // 2, START_SCREEN_HEIGHT // 2 + idx * 50))  # Center align
        GAME_SCREEN.blit(option_surface, option_rect)
    
    pygame.display.flip()
    
    # Admin panel loop
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    show_all_players()
                elif event.key == pygame.K_2:
                    show_top_3_players()
                elif event.key == pygame.K_3:
                    delete_all_players()
                    display_admin_panel()
                elif event.key == pygame.K_4:
                    show_admin_panel = False
                    show_leaderboard = True
                    return

# Show all players
def show_all_players():
    global show_admin_panel, show_leaderboard

    players = get_all_players()
    GAME_SCREEN.fill(BLACK)  # Set background to black
    all_players_surface = font.render('All Players', True, WHITE)  # White text
    GAME_SCREEN.blit(all_players_surface, (SCREEN_WIDTH // 2 - 50, 50))

    for idx, (first_name, last_name, country, scr) in enumerate(players):
        text = f"{idx + 1}. {first_name} {last_name} ({country}): {scr}"
        text_surface = font.render(text, True, WHITE)  # White text
        text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4 + idx * 30))  # Center align
        GAME_SCREEN.blit(text_surface, text_rect)
    
    # Add prompts at the bottom center
    options_text = [
        "Press 2 to check top 3 Players",
        "Press 3 to delete database",
        "Press 4 to go back to game"
    ]
    y_position = SCREEN_HEIGHT - 150
    for option in options_text:
        option_surface = font.render(option, True, RED)
        option_rect = option_surface.get_rect(center=(SCREEN_WIDTH // 2, y_position))
        GAME_SCREEN.blit(option_surface, option_rect)
        y_position += 50

    pygame.display.flip()

    # Event handling loop
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_2:  # Check top 3 Players
                    show_admin_panel = False
                    show_leaderboard = True
                    return
                elif event.key == pygame.K_3:  # Delete database
                    delete_all_players()
                    show_all_players()
                    return
                elif event.key == pygame.K_4:  # Go back to game
                    show_admin_panel = False
                    show_leaderboard = True
                    return


# Show top 3 scoring players
def show_top_3_players():
    players = get_top_3_players()
    GAME_SCREEN.fill(BLACK)  # Set background to black
    top_3_surface = font.render('Top 3 Scoring Players', True, WHITE)  # White text
    GAME_SCREEN.blit(top_3_surface, (SCREEN_WIDTH // 2 - 100, 50))

    if len(players) < 3:
        text_surface = font.render("Less than 3 Players", True, WHITE)  # White text
        GAME_SCREEN.blit(text_surface, (SCREEN_WIDTH // 2 - 100, 150))
    else:
        for idx, (first_name, last_name, country, scr) in enumerate(players):
            text = f"{idx + 1}. {first_name} {last_name} ({country}): {scr}"
            text_surface = font.render(text, True, WHITE)  # White text
            text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 4 + idx * 30))  # Center align
            GAME_SCREEN.blit(text_surface, text_rect)
    
    # Add prompts at the bottom center
    options_text = [
        "Press 1 to Show All Players",
        "Press 2 to Show Top 3 Players",
        "Press 3 to Delete Database",
        "Press 4 to Go Back to Game"
    ]
    y_position = SCREEN_HEIGHT - 180
    for option in options_text:
        option_surface = font.render(option, True, RED)
        option_rect = option_surface.get_rect(center=(SCREEN_WIDTH // 2, y_position))
        GAME_SCREEN.blit(option_surface, option_rect)
        y_position += 50

    pygame.display.flip()

# Main game loop
def main():
    global game_active, bird_movement, score, show_leaderboard, show_admin_panel, show_login_screen
    
    display_loading_screen()
    first_name, last_name, country = get_player_info()

    # Initial settings
    bird_rect = BIRD_IMG.get_rect(center=(BIRD_X, BIRD_Y))
    pipes = []
    spawn_pipe = pygame.USEREVENT
    pygame.time.set_timer(spawn_pipe, 1200)
    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()
            if game_active:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        bird_movement = 0
                        bird_movement -= 8
                if event.type == spawn_pipe:
                    pipe_height = random.randint(150, 450)
                    pipes.append((SCREEN_WIDTH, pipe_height))
            elif show_leaderboard:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        show_leaderboard = False
                        game_active = True
                        pipes.clear()
                        bird_rect.center = (BIRD_X, BIRD_Y)
                        bird_movement = 0
                        score = 0
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        quit()
                    elif event.key == pygame.K_LSHIFT or event.key == pygame.K_RSHIFT:
                        show_leaderboard = False
                        show_login_screen = True
            elif show_login_screen:
                if display_login_screen():
                    show_login_screen = False
                    show_admin_panel = True
                else:
                    show_login_screen = False
                    show_leaderboard = True

        if game_active:
            bird_movement += gravity
            bird_rect.centery += bird_movement
            if bird_rect.top <= 0 or bird_rect.bottom >= SCREEN_HEIGHT:
                game_active = False
                show_leaderboard = True

            # Move pipes
            pipes = [(x - PIPE_SPEED, y) for (x, y) in pipes]
            if pipes and pipes[0][0] < -PIPE_WIDTH:
                pipes.pop(0)

            # Check for collisions
            for pipe_x, pipe_y in pipes:
                if bird_rect.colliderect(pygame.Rect(pipe_x, 0, PIPE_WIDTH, pipe_y)) or bird_rect.colliderect(pygame.Rect(pipe_x, pipe_y + PIPE_GAP, PIPE_WIDTH, SCREEN_HEIGHT - pipe_y - PIPE_GAP)):
                    game_active = False
                    show_leaderboard = True

            # Check for score
            for pipe_x, pipe_y in pipes:
                if bird_rect.centerx == pipe_x + PIPE_WIDTH // 2:
                    score += 1

        if game_active:
            GAME_SCREEN.fill(SKY_COLOR)
            for pipe_x, pipe_y in pipes:
                pygame.draw.rect(GAME_SCREEN, BLACK, (pipe_x, 0, PIPE_WIDTH, pipe_y))
                pygame.draw.rect(GAME_SCREEN, BLACK, (pipe_x, pipe_y + PIPE_GAP, PIPE_WIDTH, SCREEN_HEIGHT - pipe_y - PIPE_GAP))

            GAME_SCREEN.blit(BIRD_IMG, bird_rect)
            score_surface = font.render(str(score), True, BLACK)
            GAME_SCREEN.blit(score_surface, (SCREEN_WIDTH // 2, 50))
            pygame.display.flip()
        elif show_leaderboard:
            insert_score(first_name, last_name, country, score)
            display_leaderboard()
        elif show_admin_panel:
            display_admin_panel()

        clock.tick(60)

if __name__ == "__main__":
    try:
        main()
    finally:
        conn.close()
