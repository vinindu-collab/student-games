

import pgzrun
import random
import pygame

# --- Game Variables ---
score = 0
duck_hits = 0
game_over = False
entering_name = False
player_name = ""
leaderboard = []

# --- ADDED BACK: Leaderboard Load/Save Functions ---
def load_leaderboard():
    scores = []
    try:
        with open("highscore.txt", "r") as file:
            for line in file:
                parts = line.strip().split(",")
                if len(parts) == 2:
                    scores.append((parts[0], int(parts[1])))
    except:
        pass
    while len(scores) < 5:
        scores.append(("AAA", 0))
    return sorted(scores, key=lambda x: x[1], reverse=True)[:5]

def save_leaderboard(scores_list):
    with open("highscore.txt", "w") as file:
        for name, sc in scores_list[:5]:
            file.write(f"{name},{sc}\n")

# Load the scoreboard at startup
leaderboard = load_leaderboard()

# --- Game Window Setup ---
pygame.mouse.set_visible(False)
WIDTH = 1200
HEIGHT = 700

target1 = Actor("target_red1")
target2 = Actor("target_red2")
brownduck = Actor("duck_outline_brown")
yellowduck = Actor("duck_outline_yellow")
whiteduck = Actor("duck_white")
cursor = Actor("crosshair_outline_large")

# Set up starting positions
target1.left = 0
target1.bottom = random.randint(0, HEIGHT-target1.height)

target2.right = WIDTH
target2.top = random.randint(0, HEIGHT-target2.height)

brownduck.left = 0
brownduck.top = random.randint(0, HEIGHT-yellowduck.height)

yellowduck.left = 0
yellowduck.top = random.randint(0, HEIGHT-yellowduck.height)

whiteduck.right = WIDTH
whiteduck.top = random.randint(0, HEIGHT-whiteduck.height)

def on_mouse_move(pos):
    cursor.pos = pos

# --- FIXED: Only ONE mouse down function now ---
def on_mouse_down(pos):
    print("Mouse clicked")
    global score, duck_hits, game_over, entering_name

    if game_over:
        return

    if cursor.colliderect(brownduck):
        score -= 50
        duck_hits += 1
        brownduck.right = 0
        brownduck.top = random.randint(0, HEIGHT-brownduck.height)

    elif cursor.colliderect(yellowduck):
        score -= 50
        duck_hits += 1
        yellowduck.right = 0
        yellowduck.top = random.randint(0, HEIGHT-yellowduck.height)

    elif cursor.colliderect(whiteduck):
        score -= 50
        duck_hits += 1
        whiteduck.left = WIDTH
        whiteduck.top = random.randint(0, HEIGHT-whiteduck.height)

    elif cursor.colliderect(target1):
        score += 10
        target1.right = 0
        target1.top = random.randint(0, HEIGHT-target1.height)

    elif cursor.colliderect(target2):
        score += 10
        target2.left = WIDTH
        target2.top = random.randint(0, HEIGHT-target2.height)

    # Check if we ran out of lives
    if duck_hits >= 3:
        game_over = True
        entering_name = True  # Trigger typing screen!

# --- ADDED BACK: Keyboard Event for typing your initials ---
def on_key_down(key, mod, unicode):
    global entering_name, player_name, leaderboard

    if entering_name:
        # Delete characters with Backspace
        if key == pygame.K_BACKSPACE:
            player_name = player_name[:-1]

        # Save score with Enter
        elif key == pygame.K_RETURN and len(player_name) > 0:
            leaderboard.append((player_name, score))
            leaderboard = sorted(leaderboard, key=lambda x: x[1], reverse=True)[:5]
            save_leaderboard(leaderboard)
            entering_name = False

        # Type letters (limit to 3 characters)
        elif unicode and len(player_name) < 10:
            if unicode.isalpha():
                player_name += unicode.upper()

# --- FIXED: Added game_over guard to update ---
def update():
    global game_over
    if game_over:
        return  # Stops moving objects on game over

    target1.x += random.randint(3, 5)
    if target1.left > WIDTH:
        target1.right = 0
        target1.top = random.randint(0, HEIGHT-target1.height)

    target2.x -= random.randint(3, 5)
    if target2.right < 1:
        target2.left = WIDTH
        target2.top = random.randint(0, HEIGHT-target2.height)

    brownduck.x += random.randint(1, 10)
    if brownduck.left > WIDTH:
        brownduck.right = 0
        brownduck.top = random.randint(0, HEIGHT-brownduck.height)

    yellowduck.x += random.randint(1, 10)
    if yellowduck.left > WIDTH:
        yellowduck.right = 0
        yellowduck.top = random.randint(0, HEIGHT-yellowduck.height)

    whiteduck.x -= random.randint(1, 10)
    if whiteduck.right < 1:
        whiteduck.left = WIDTH
        whiteduck.top = random.randint(0, HEIGHT-whiteduck.height)

# --- ADDED BACK: Drawing logic for Name Entry & Leaderboard list ---
def draw():
    screen.clear()

    if game_over:
        if entering_name:
            # Typing screen
            screen.draw.text("GAME OVER", (220, 80), color="red", fontsize=50)
            screen.draw.text(f"Your Score: {score}", (260, 150), color="white", fontsize=30)
            screen.draw.text("Enter Initials:", (240, 220), color="yellow", fontsize=30)
            screen.draw.text(player_name + "_", (320, 280), color="gold", fontsize=50)
            screen.draw.text("Press ENTER to save", (210, 360), color="gray", fontsize=25)
        else:
            # High score list screen
            screen.draw.text("LEADERBOARD", (200, 50), color="gold", fontsize=50)

            for index, (name, sc) in enumerate(leaderboard):
                y_pos = 130 + (index * 45)
                row_color = "green" if (name == player_name and sc == score) else "white"

                screen.draw.text(f"{index + 1}. {name}", (200, y_pos), color=row_color, fontsize=35)
                screen.draw.text(f"{sc} pts", (450, y_pos), color=row_color, fontsize=35)
    else:
        # Regular active gameplay
        target1.draw()
        target2.draw()
        brownduck.draw()
        yellowduck.draw()
        whiteduck.draw()
        cursor.draw()

        screen.draw.text(f"Score: {score}", (10, 20), color="red", fontsize=30)
        screen.draw.text(f"Strikes: {duck_hits}/3", (10, 55), color="orange", fontsize=20)

pgzrun.go()


