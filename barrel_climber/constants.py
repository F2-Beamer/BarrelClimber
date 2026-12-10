"""All tunable numbers of the game in one place."""

# Display
SCREEN_W = 224
SCREEN_H = 256
SCALE = 3
FPS = 60
TITLE = "Barrel Climber"

# Grid and sprite sizes (pixels)
TILE = 8
PLAYER_W = 8
PLAYER_H = 16
BARREL_SIZE = 8

# Rules
START_LIVES = 3
EXTRA_LIFE_SCORE = 7000

# Bonus timer
BONUS_START = 5000
BONUS_STEP = 100
BONUS_INTERVAL = 60  # frames

# Points
POINTS_BARREL_JUMP = 100
POINTS_BARREL_SMASH = 300
POINTS_RIVET = 100

# Physics (pixels per frame)
JUMP_VY = -3.0
GRAVITY = 0.25
WALK_SPEED = 1.0
CLIMB_SPEED = 1.0
BARREL_SPEED = 1.0
LOOP_SPEEDUP = 1.1  # barrel speed multiplier per completed loop

# Hammer
HAMMER_DURATION_FRAMES = 600
HAMMER_REACH = 10  # pixels in front of the player
