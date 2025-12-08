import sys
import random
import pygame

# -------------------------------
# Pygame Maze Game with Coins + Simple Animated Background
# -------------------------------

def create_stars(num_stars, screen_width, screen_height):
    """Generate a list of star positions for the animated background."""
    return [
        [random.randint(0, screen_width), random.randint(0, screen_height)]
        for _ in range(num_stars)
    ]


def update_stars(stars, speed, screen_height, screen_width):
    """Move stars down then back to the top"""
    for star in stars:
        star[1] += speed
        if star[1] > screen_height:
            star[0] = random.randint(0, screen_width)
            star[1] = 0


def draw_stars(screen, stars):
    """Draw backround"""
    for star in stars:
        pygame.draw.circle(screen, (255, 255, 255), star, 2)


def load_maze():
    """
    Maze layout.
    
      # = wall
      . = open path
      P = player start
      E = exit
      C = coin
    """
    raw_maze = [
        "####################",
        "#P.##C...###.C.....#",
        "##.##.##C....#####.#",
        "##.##.######.##C...#",
        "##.#C.###....#C.####",
        "#..##.###.#####.####",
        "#.#C..###.#####C####",
        "#...#####.####.....#",
        "####.####C####.###.#",
        "#C...###C.....##C.C#",
        "#C.#.#...###.....#.#",
        "##.#...#..##.#####.#",
        "##.######C##.#####.#",
        "##.##........#####.#",
        "##.##.###########..#",
        "##.C..######C...C.##",
        "##C##########E######",
        "####################",
    ]
    maze = [list(row) for row in raw_maze]
    return maze
    """For each row in raw_maze, turn that string into a list of characters."""

def find_player(maze):
    """turns the text maze into a 2D grid, and find_player searches that grid to 
       find the coordinates of "P", the starting player position."""
    for y, row in enumerate(maze):
        for x, cell in enumerate(row):
            if cell == "P":
                return x, y
    raise ValueError("No player start 'P' found in maze!")


def move_player(maze, player_pos, direction):
    """
    Try to move the player; return (new_position, status).

    status:
      'invalid'  - key not recognized
      'blocked'  - hit a wall, no move
      'moved'    - moved to a normal tile
      'coin'     - moved onto a coin
      'exit'     - reached the exit
    """
    x, y = player_pos

    deltas = {
        "w": (0, -1),  # up
        "s": (0, 1),   # down
        "a": (-1, 0),  # left
        "d": (1, 0),   # right
    }

    if direction not in deltas:
        return player_pos, "invalid"

    dx, dy = deltas[direction]
    new_x = x + dx
    new_y = y + dy

    target_cell = maze[new_y][new_x]

##checks what kind of tile the player is trying to move onto
    if target_cell == "#":
        return player_pos, "blocked"
    elif target_cell == "E":
        maze[y][x] = "."
        maze[new_y][new_x] = "P"
        return (new_x, new_y), "exit"
    elif target_cell == "C":
        # stepping on a coin: collect it
        maze[y][x] = "."
        maze[new_y][new_x] = "P"
        return (new_x, new_y), "coin"
    else:
        # normal move onto open path
        maze[y][x] = "."
        maze[new_y][new_x] = "P"
        return (new_x, new_y), "moved"


def draw_maze(screen, maze, moves_count, coins_collected, total_coins, win, font):
    """Draw the maze and HUD using Pygame."""
    TILE_SIZE = 32
    HUD_HEIGHT = 48

    WALL_COLOR = (60, 60, 90)
    PATH_COLOR = (20, 20, 40)
    PLAYER_COLOR = (66, 226, 184)
    EXIT_COLOR = (0, 180, 255)
    COIN_COLOR = (255, 215, 0)  # gold
    HUD_TEXT_COLOR = (230, 230, 240)

    # Draw maze tiles (slightly smaller than the grid to let the background peek through)
    for y, row in enumerate(maze):
        for x, cell in enumerate(row):
            base_rect = pygame.Rect(
                x * TILE_SIZE,
                y * TILE_SIZE + HUD_HEIGHT,
                TILE_SIZE,
                TILE_SIZE,
            )

            # Shrink the tile rect so we see animated background between cells
            rect = base_rect.inflate(-6, -6)

            if cell == "#":
                color = WALL_COLOR
            elif cell == "P":
                color = PLAYER_COLOR
            elif cell == "E":
                color = EXIT_COLOR
            elif cell == "C":
                color = COIN_COLOR
            else:
                color = PATH_COLOR

            pygame.draw.rect(screen, color, rect)

    
    hud_rect = pygame.Rect(0, 0, screen.get_width(), HUD_HEIGHT)
    pygame.draw.rect(screen, (15, 20, 35), hud_rect)


    moves_text = font.render(f"Moves: {moves_count}", True, HUD_TEXT_COLOR)
    screen.blit(moves_text, (10, 10))


    coins_text = font.render(f"Coins: {coins_collected}/{total_coins}", True, HUD_TEXT_COLOR)
    screen.blit(coins_text, (200, 10))


    inst_text = font.render("W/A/S/D or Arrows to move • ESC to quit", True, HUD_TEXT_COLOR)
    screen.blit(inst_text, (10, HUD_HEIGHT - 28))

    if win:
        msg = font.render("You reached the exit! Press ESC to quit.", True, (255, 230, 100))
        msg_rect = msg.get_rect(center=(screen.get_width() // 2, HUD_HEIGHT // 2))
        screen.blit(msg, msg_rect)

    pygame.display.flip()


def main():
    pygame.init()
    pygame.mixer.init()  # helps avoid mixer errors on Windows
    pygame.display.set_caption("Pygame Maze Game with Coins")

    # Try to load music, but don't crash if it's missing
    try:
        pygame.mixer.music.load("maze_music.mp3")  # <-- put this file next to this script
        pygame.mixer.music.set_volume(0.5)        # 0.0 = mute, 1.0 = max
        pygame.mixer.music.play(-1)               # -1 = loop forever
    except pygame.error:
        print("Warning: Could not load 'maze_music.mp3'. Continuing without music.")

    # Maze setup
    maze = load_maze()
    player_pos = find_player(maze)

    # Count total coins in the maze
    total_coins = sum(row.count("C") for row in maze)

    TILE_SIZE = 32
    HUD_HEIGHT = 48
    rows = len(maze)
    cols = len(maze[0])

    SCREEN_WIDTH = cols * TILE_SIZE
    SCREEN_HEIGHT = rows * TILE_SIZE + HUD_HEIGHT

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 20)

    # Animated background setup
    BG_COLOR = (10, 10, 20)
    stars = create_stars(120, SCREEN_WIDTH, SCREEN_HEIGHT)
    STAR_SPEED = 1

    moves_count = 0
    coins_collected = 0
    win = False
    running = True

    while running:
        clock.tick(60)  # 60 FPS

        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                if not win:
                    direction = None

                    if event.key in (pygame.K_w, pygame.K_UP):
                        direction = "w"
                    elif event.key in (pygame.K_s, pygame.K_DOWN):
                        direction = "s"
                    elif event.key in (pygame.K_a, pygame.K_LEFT):
                        direction = "a"
                    elif event.key in (pygame.K_d, pygame.K_RIGHT):
                        direction = "d"

                    if direction:
                        new_pos, status = move_player(maze, player_pos, direction)

                        if status == "moved":
                            moves_count += 1
                            player_pos = new_pos
                        elif status == "coin":
                            moves_count += 1
                            coins_collected += 1
                            player_pos = new_pos
                        elif status == "exit":
                            moves_count += 1
                            player_pos = new_pos
                            win = True

        # Update animated background
        update_stars(stars, STAR_SPEED, SCREEN_HEIGHT, SCREEN_WIDTH)

        # Clear screen and draw animated background
        screen.fill(BG_COLOR)
        draw_stars(screen, stars)

        # Draw maze and HUD on top
        draw_maze(screen, maze, moves_count, coins_collected, total_coins, win, font)

    # Cleanup
    pygame.mixer.music.stop()
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()


