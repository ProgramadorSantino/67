#pgzero
import random
import time
import pygame
# ---------------------------------
# Constants
# ---------------------------------

MAP_W = 20
MAP_H = 17

ZOMBIE_MAX = 20



LEVEL_REWARD = 6767

COLOR_TEXT = "white"

# --- Shop Constants ---
SKIN_COST = 1000
LIFE_COST = 150
LEVELS_FOR_SHOP = 5 # Shop every 5 levels

zombie_skin_icon = Actor("classdzombie") 
life_heart_icon = Actor("heart")
# --- Define the Shop Actors (Images) ---
# This automatically handles the image size. We will position them in draw_shop()


# ---------------------------------
# Map Generation
# ---------------------------------

# ---------------------------------
# Map Generation Logic
# ---------------------------------
def generate_map(w, h):
    mapa = []
    mapa.append([0] * w) # Top Border
    for _ in range(h - 2):
        row = [0] + [1] * (w - 2) + [0] # Floor rows
        mapa.append(row)
    mapa.append([0] * w) # Bottom Border
    return mapa

# 1. Generate the map data first
game_map = generate_map(MAP_W, MAP_H)

# 2. Define the tiles to get their dimensions
SCALE = 1.2 # Change this one number to make everything bigger or smaller

tile_border = Actor("border")
tile_floor = Actor("floor")
TILE_W = tile_border.width * SCALE
TILE_H = tile_border.height * SCALE

# 3. NOW calculate the window size
WIDTH = MAP_W * TILE_W
HEIGHT = len(game_map) * TILE_H

PROJECTILE_SPEED      = 8  * SCALE
SUPER_PROJECTILE_SPEED = 12 * SCALE
ZOMBIE_SPEED_LIMIT = 1.1 * SCALE

DIFFICULTY_SETTINGS = {
    "easy":   {"speed_mult": 0.8, "coin_mult": 0.5},
    "normal": {"speed_mult": 1.0, "coin_mult": 1.0},
    "hard":   {"speed_mult": 1.25, "coin_mult": 2.0},
}

# ---------------------------------
# Game State
# ---------------------------------
 
        
class GameState(object):
    def __init__(self):
        self.score = 0
        self.money = 0
        self.lives = 3
        self.zombie_speed = 0.3 * SCALE
        self.min_zombies = 0
        self.state = "playing"
        self.super_ready = True
        self.regular_ready = True
        self.last_super = 0
        self.last_regular = 0
        self.REGULAR_COOLDOWN = 2.0 
        self.SUPER_COOLDOWN = 15.0
        self.paused = False  
        self.shop_open = False 
        self.skin_unlocked = False 
        self.lives_max = 10
        self.difficulty = "normal"  # "easy", "normal", or "hard"
        self.state = "menu"         # Change from "playing" to "menu"
        self.coin_multiplier = 1.0
      
        

game = GameState()

# ---------------------------------
# Projectile class
# ---------------------------------

class Projectile(object):
    def __init__(self, x, y, direction, super_shot):
        self.direction = direction
        if super_shot:
            self.actor = Actor("meteor", center=(x, y))
            self.speed = SUPER_PROJECTILE_SPEED
            self.damage = 3
            self.piercing = True
        else:
            self.actor = Actor("meteorsmall", center=(x, y))
            self.speed = PROJECTILE_SPEED
            self.damage = 2
            self.piercing = False

    def move(self):
        if self.direction == "right":
            self.actor.x += self.speed
        else:
            self.actor.x -= self.speed

    def draw(self):
        draw_scaled(self.actor)

    def is_offscreen(self):
        return self.actor.right < 0 or self.actor.left > WIDTH

# ---------------------------------
# Player
# ---------------------------------

PLAYER_DEFAULT = "classd"
PLAYER_FLIPPED = "classdflipped"

PLAYER_ZOMBIE = "classdzombie"
PLAYER_ZOMBIE_FLIPPED = "classdzombieflipped"

using_skin = False

classd = Actor(PLAYER_DEFAULT)
classd.topleft = (TILE_W, TILE_H * (MAP_H - 3))

facing = "right"

def update_player_sprite():
    # your sprites: default (classd) faces right, flipped faces left (adjusted)
    if using_skin:
        classd.image = PLAYER_ZOMBIE if facing == "right" else PLAYER_ZOMBIE_FLIPPED
    else:
        classd.image = PLAYER_DEFAULT if facing == "right" else PLAYER_FLIPPED

# ---------------------------------
# door and Doctor
# ---------------------------------

door = Actor("door", topleft=(TILE_W * 9, TILE_H))
doctor = Actor("plague_doctor", topleft=(TILE_W * 4, TILE_H * 3))
DOCTOR_SPEED          = 1.5 * SCALE

# ---------------------------------
# Entities
# ---------------------------------

class Zombie(object):
    def __init__(self, x, y, speed):
        self.actor = Actor("zombie", topleft=(x, y))
        self.health = 2
        self.speed = speed

    def move(self, target):
        if self.actor.x < target.x:
            self.actor.x += self.speed
            self.actor.image = "zombie"
        elif self.actor.x > target.x:
            self.actor.x -= self.speed
            self.actor.image = "zombieflippedl"
        if self.actor.y < target.y:
            self.actor.y += self.speed
        elif self.actor.y > target.y:
            self.actor.y -= self.speed

    def draw(self):
        draw_scaled(self.actor)

# ---------------------------------
# Entity Lists (start empty)
# ---------------------------------

zombies = []
projectiles = []
key_items = []

# ---------------------------------
# Utility: spawn a key
# ---------------------------------

def spawn_key():
    # returns an Actor positioned on a floor tile
    while True:
        x = random.randint(1, MAP_W - 2)
        y = random.randint(1, MAP_H - 4)
        if game_map[y][x] == 1:
            return Actor("key", topleft=(x * TILE_W, y * TILE_H))

# ensure at least one key on start
key_items.append(spawn_key())

# ---------------------------------
# Drawing
# ---------------------------------
def draw_scaled(actor):
    """Scales any actor by SCALE, preserving its original aspect ratio."""
    orig_w = actor._surf.get_width()
    orig_h = actor._surf.get_height()
    new_w = int(orig_w * SCALE)
    new_h = int(orig_h * SCALE)
    surf = pygame.transform.scale(actor._surf, (new_w, new_h))
    screen.surface.blit(surf, (actor.left, actor.top))


def draw_map():
    for y in range(len(game_map)):
        for x in range(len(game_map[0])):
            tile = game_map[y][x]
            pos = (x * TILE_W, y * TILE_H)
            if tile == 0:
                surf = pygame.transform.scale(tile_border._surf, (TILE_W, TILE_H))
                screen.surface.blit(surf, pos)
            elif tile == 1:
                surf = pygame.transform.scale(tile_floor._surf, (TILE_W, TILE_H))
                screen.surface.blit(surf, pos)
                
                

def update_shop_icon_positions():
    life_heart_icon.center = (WIDTH // 2 - 70, HEIGHT // 2)
    zombie_skin_icon.center = (WIDTH // 2 + 70, HEIGHT // 2)


def draw_shop():
    update_shop_icon_positions()

    # 1. Background
    rect = Rect((WIDTH // 2 - 180, HEIGHT // 2 - 140), (360, 280))
    screen.draw.filled_rect(rect, (0, 0, 0, 200))
    screen.draw.rect(rect, COLOR_TEXT)

    # 2. Draw Icons FIRST
    

    # 2. Draw Icons FIRST
    draw_scaled(life_heart_icon)
    draw_scaled(zombie_skin_icon)
    
   

    # 3. Draw all Text LAST (so it stays on top)
    screen.draw.text("SCP Vending Terminal", center=(WIDTH // 2, HEIGHT // 2 - 110), 
                     fontsize=35, color="yellow", shadow=(1,1))
    

    # Labels for icons
    color_l = "green" if game.money >= LIFE_COST else "red"
    screen.draw.text("+" + str(LIFE_COST), center=(WIDTH // 2 - 70, HEIGHT // 2 + 50), 
                     fontsize=25, color=color_l)
    
    # ... rest of your text lines ...

    # 4. Draw Shop Icons (Position them relative to the shop center)
    
  
  
    # Cost/Instructions below
    color_l = "green" if game.money >= LIFE_COST else "red"
    screen.draw.text("+" + str(LIFE_COST), center=(WIDTH // 2 - 70, HEIGHT // 2 + 50), 
                     fontsize=25, color=color_l)
    screen.draw.text("(Click to buy)", center=(WIDTH // 2 - 70, HEIGHT // 2 + 70), 
                     fontsize=18, color="white")


    
    # Skin Status or Cost
    if game.skin_unlocked:
        screen.draw.text("Owned", center=(WIDTH // 2 + 70, HEIGHT // 2 + 50), 
                         fontsize=25, color="green")
        screen.draw.text("(Active)", center=(WIDTH // 2 + 70, HEIGHT // 2 + 70), 
                         fontsize=18, color="white")
    else:
        color_s = "green" if game.money >= SKIN_COST else "red"
        screen.draw.text("+" + str(SKIN_COST), center=(WIDTH // 2 + 70, HEIGHT // 2 + 50), 
                         fontsize=25, color=color_s)
        screen.draw.text("(Click to buy)", center=(WIDTH // 2 + 70, HEIGHT // 2 + 70), 
                         fontsize=18, color="white")
                         
   

    screen.draw.text("Coins: " + str(game.money), center=(WIDTH // 2, HEIGHT // 2 - 80),
                        fontsize=30, color="yellow", shadow=(1,1))
    # 5. Exit Instructions
    screen.draw.text("Press X to Continue", center=(WIDTH // 2, HEIGHT // 2 + 110), 
                     fontsize=22, color="white", ocolor="black")


def draw_menu():
    screen.fill((10, 10, 10))
    screen.draw.text("SCP CONTAINMENT BREACH", center=(WIDTH//2, HEIGHT//4),
                     fontsize=36, color="red", shadow=(2,2))
    screen.draw.text("Select Difficulty:", center=(WIDTH//2, HEIGHT//2 - 60),
                     fontsize=28, color="white")
    screen.draw.text("[E] EASY   - Slower enemies, half coins",
                     center=(WIDTH//2, HEIGHT//2), fontsize=22, color="cyan")
    screen.draw.text("[N] NORMAL - Standard values",
                     center=(WIDTH//2, HEIGHT//2 + 35), fontsize=22, color="green")
    screen.draw.text("[H] HARD   - Faster enemies, double coins",
                     center=(WIDTH//2, HEIGHT//2 + 70), fontsize=22, color="red")


def draw():
    if game.state == "menu":
        draw_menu()
        return
    
    screen.clear()
    screen.fill((30,30,30))
    draw_map()
    draw_scaled(door)
    draw_scaled(doctor)
    draw_scaled(classd)
    
    

    for k in key_items: k.draw()
    for z in zombies: z.draw()
    for p in projectiles: p.draw()
    
    
    # --- New: Draw Shop Overlay ---
    if game.shop_open:
        draw_shop()
        # Ensure Pause text isn't drawn over the shop if game.paused is True
        return # Don't draw regular pause overlay if shop is open

    # Draw Pause Overlay3
    if game.paused:
        screen.draw.text("PAUSE", center=(WIDTH // 2, HEIGHT // 2), 
                         fontsize=100, color="blue", shadow=(2,2))

    # Draw Game Over Overlay
    if game.state == "game_over":
        screen.draw.filled_rect(Rect(0, 0, WIDTH, HEIGHT), (0, 0, 0, 180))
        screen.draw.text("YOU DIED", center=(WIDTH // 2, HEIGHT // 2 - 20), 
                         fontsize=80, color="red")
        screen.draw.text("Press R to Restart", center=(WIDTH // 2, HEIGHT // 2 + 40), 
                         fontsize=30, color="white")

    draw_ui()
# ---------------------------------
# UI
# ---------------------------------

def draw_ui():
    screen.draw.text("Level: " + str(game.score + 1), topleft=(10, 10), fontsize=30, color=COLOR_TEXT)
    screen.draw.text("Lives: " + str(game.lives), topleft=(10, 40), fontsize=30, color=COLOR_TEXT)
    screen.draw.text("Money: " + str(game.money), topleft=(10, 70), fontsize=30, color="yellow")

    # Regular shot cooldown
    if game.regular_ready:
        reg_text = "Shot [SPACE]: READY"
        reg_color = "green"
    else:
        reg_remaining = max(0.0, game.REGULAR_COOLDOWN - (time.time() - game.last_regular))
        reg_text = "Shot [SPACE]: {:.1f}s".format(reg_remaining)
        reg_color = "red"

    # Super shot cooldown
    if game.super_ready:
        sup_text = "Super [N]: READY"
        sup_color = "cyan"
    else:
        sup_remaining = max(0.0, game.SUPER_COOLDOWN - (time.time() - game.last_super))
        sup_text = "Super [N]: {:.1f}s".format(sup_remaining)
        sup_color = "orange"

    screen.draw.text(reg_text, topleft=(10, 100), fontsize=24, color=reg_color)
    screen.draw.text(sup_text, topleft=(10, 125), fontsize=24, color=sup_color)

# ---------------------------------
# Spawning zombies
# ---------------------------------

def spawn_zombies(count):
    for _ in range(count):
        while True:
            x = random.randint(1, MAP_W - 2)
            y = random.randint(1, MAP_H - 4)
            if game_map[y][x] == 1:
                zx = x * TILE_W
                zy = y * TILE_H
                zombies.append(Zombie(zx, zy, game.zombie_speed))
                break

# ---------------------------------
# Level progression
# ---------------------------------

def next_level():
    # increase level, reward, spawn zombies and keys, increase speed
    game.score += 1
    game.money += int(LEVEL_REWARD * game.coin_multiplier)

    # Check for Shop Level (every 5 levels)
    if game.score % LEVELS_FOR_SHOP == 0:
        game.shop_open = True
        game.paused = True # Pause everything during the shop
        return # STOP here; don't spawn new level yet. Wait for shop closure.

 
   
    actual_level_progression()
    
    

def actual_level_progression():
    # increase min_zombies but cap to ZOMBIE_MAX
    game.min_zombies = min(game.min_zombies + 1, ZOMBIE_MAX)

    # increase zombie speed a bit, cap
    game.zombie_speed = min(game.zombie_speed + 0.3 * SCALE, ZOMBIE_SPEED_LIMIT * SCALE)

    # clear current zombies and spawn new wave
    zombies[:] = []
    spawn_zombies(game.min_zombies)

    # give an extra life each level (same as your old logic)
    game.lives += 1

    # spawn keys for the next level (score+1 keys)
    key_items[:] = [spawn_key() for _ in range(game.score + 1)]

# ---------------------------------
# Update (main loop)
# ---------------------------------

def update(dt):
    # If the game is over OR if we are paused, stop all logic
    if game.state != "playing" or game.paused:
        return

    now = time.time()
    # Fixed Cooldown Logic
    if not game.super_ready and now - game.last_super >= game.SUPER_COOLDOWN:
        game.super_ready = True
    if not game.regular_ready and now - game.last_regular >= game.REGULAR_COOLDOWN:
        game.regular_ready = True

    # Movement and Collision (Run these only ONCE)
    move_doctor()
    update_zombies()
    update_projectiles()
    check_collisions()

    # Item pickup
    for key in key_items[:]:
        if classd.colliderect(key):
            key_items.remove(key)

    # door logic: only go to next level when no keys remain
    if len(key_items) == 0 and classd.colliderect(door):
        next_level()
  

 

# ---------------------------------
# Movement helpers
# ---------------------------------

def move_doctor():
    # Horizontal Movement & Flipping
    if doctor.x < classd.x:
        doctor.x += DOCTOR_SPEED
        doctor.image = "plague_doctor" 
    elif doctor.x > classd.x:
        doctor.x -= DOCTOR_SPEED
        doctor.image = "plague_doctor_flipped" 

    # Vertical Movement
    if doctor.y < classd.y:
        doctor.y += DOCTOR_SPEED
    elif doctor.y > classd.y:
        doctor.y -= DOCTOR_SPEED

def update_zombies():
    for z in zombies:
        z.move(classd)

# ---------------------------------
# Collisions
# ---------------------------------

def check_collisions():
    # 1. Plague Doctor Collision (Insta-kill)
    if classd.colliderect(doctor):
        game.state = "game_over"
        return # Stop checking other things

    # 2. Zombie Collisions
    for z in zombies[:]:
        if classd.colliderect(z.actor):
            game.lives -= 1
            if game.lives <= 0:
                game.state = "game_over"
            else:
                # Reset player position on hit
                classd.topleft = (TILE_W, TILE_H * (MAP_H - 3))
                # Optional: remove the zombie that hit you so you don't die again instantly
                zombies.remove(z) 
            break

# ---------------------------------
# Projectiles and shooting
# ---------------------------------

def update_projectiles():
    for p in projectiles[:]:
        p.move()
        if p.actor.colliderect(doctor) or p.is_offscreen():
            projectiles.remove(p)
            continue
        for z in zombies[:]:
            if p.actor.colliderect(z.actor):
                z.health -= p.damage
                if z.health <= 0:
                    zombies.remove(z)
                    game.money += int(10 * game.coin_multiplier)
                if not p.piercing and p in projectiles:
                    projectiles.remove(p)
                break

def shoot(super_shot):
    x = classd.right + 10 if facing == "right" else classd.left - 10
    y = classd.y
    projectiles.append(Projectile(x, y, facing, super_shot))

# ---------------------------------
# Input
# ---------------------------------

def on_key_down(key):
    global facing
    
    
    

    
    if game.state == "menu":
        chosen = None
        if key == keys.E:
            chosen = "easy"
        elif key == keys.N:
            chosen = "normal"
        elif key == keys.H:
            chosen = "hard"
        if chosen:
            settings = DIFFICULTY_SETTINGS[chosen]
            game.difficulty = chosen
            game.coin_multiplier = settings["coin_mult"]
            game.zombie_speed = 0.3 * settings["speed_mult"]
            game.state = "playing"
            spawn_zombies(1)
        return 

    ## Restart logic
    if game.state == "game_over" and key == keys.R:
        game.__init__()          # resets everything including money
        zombies[:] = []
        projectiles[:] = []
        key_items[:] = [spawn_key()]
        classd.topleft = (TILE_W, TILE_H * (MAP_H - 3))
    # state is already "menu" because __init__ sets it — nothing else needed
        return
    
    
    # Leaving the Shop (Exit with X)
    if game.shop_open and key == keys.X:
        game.shop_open = False
        game.paused = False
        # NOW, proceed with spawning the level we delayed.
        actual_level_progression()
        return

    # Toggle Pause
    if key == keys.P and game.state == "playing":
        game.paused = not game.paused
        return 
    
    # Block movement if dead or paused
    if game.state != "playing" or game.paused:
        return
    
    
    if key == keys.LEFT:
        classd.x -= TILE_W
        facing = "left"
        update_player_sprite()
    elif key == keys.RIGHT:
        classd.x += TILE_W
        facing = "right"
        update_player_sprite()
    elif key == keys.UP:
        classd.y -= TILE_H
    elif key == keys.DOWN:
        classd.y += TILE_H

    # clamp inside map
    if classd.left < TILE_W:
        classd.left = TILE_W
    if classd.right > WIDTH - TILE_W:
        classd.right = WIDTH - TILE_W
    if classd.top < TILE_H:
        classd.top = TILE_H
    if classd.bottom > HEIGHT - TILE_H:
        classd.bottom = HEIGHT - TILE_H
        
    if key == keys.SPACE and game.regular_ready:
        shoot(False)
        game.regular_ready = False
        game.last_regular = time.time()
    elif key == keys.N and game.super_ready:
        shoot(True)
        game.super_ready = False
        game.last_super = time.time()
        
        
# ---------------------------------
# Mouse and Shop Input
# ---------------------------------

def on_mouse_down(pos, button=None):
    """Robust mouse handler: normalizes pos to an (x,y) tuple before using collidepoint."""
    global using_skin

    if not game.shop_open:
        return
   
    update_shop_icon_positions()

    # Normalize pos into a 2-tuple (x, y).
    # Some environments call on_mouse_down(pos) where pos is already a tuple,
    # others may call on_mouse_down(x, y) or pass ints unexpectedly.
    if isinstance(pos, (int, float)) and isinstance(button, (int, float)):
        p = (pos, button)
    else:
        try:
            p = tuple(pos)
        except Exception:
            # If we can't make a tuple, bail out safely.
            return

    if len(p) != 2:
        return

    # Now use the normalized position to test collisions
    if life_heart_icon.collidepoint(*p):
        if game.money >= LIFE_COST and game.lives < game.lives_max:
            game.money -= LIFE_COST
            game.lives += 1
            print("Item secured. Current lives: " + str(game.lives))
        elif game.money < LIFE_COST:
            print("Insufficient Dinero for life support.")
        elif game.lives >= game.lives_max:
            print("Maximum life capacity reached.")

    if zombie_skin_icon.collidepoint(*p):
        if game.money >= SKIN_COST and not game.skin_unlocked:
            game.money -= SKIN_COST
            game.skin_unlocked = True
            using_skin = True
            update_player_sprite()
            print("Protocol unlocked: Class-D Reanimation.")
        elif game.skin_unlocked:
            using_skin = not using_skin
            update_player_sprite()
            state = "Active" if using_skin else "Inactive"
            print("Skin Protocol: {}.".format(state))
        else:
            print("Insufficient Dinero for cosmetic upgrade.")