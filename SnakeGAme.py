import os
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"  # Suppress Pygame message
import pygame, random, sys, time, math

# Initialize Pygame
pygame.init()

# Screen
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snake Game")
clock = pygame.time.Clock()
FPS = 10

# Colors
BLACK = (0,0,0)
WHITE = (255,255,255)
DARK_GRAY = (40,40,40)
RED = (220,50,50)
GREEN = (50,220,50)
CYAN = (0,200,255)
YELLOW = (255,255,50)

# Fonts
FONT_TITLE = pygame.font.SysFont("comicsansms", 50, bold=True)
FONT_INSTR = pygame.font.SysFont("consolas", 25)

# Snake settings
SNAKE_SIZE = 20

# Food Types
NORMAL, SHRINK, DOUBLE = 0, 1, 2

# --- Utility Functions ---
def draw_centered_text(surface, text, font, color, y):
    surf = font.render(text, True, color)
    rect = surf.get_rect(center=(WIDTH//2, y))
    surface.blit(surf, rect)

def spawn_new_food():
    ftype = random.choices([NORMAL, SHRINK, DOUBLE],[0.6,0.2,0.2])[0]
    pos = (random.randrange(0, WIDTH//SNAKE_SIZE)*SNAKE_SIZE,
           random.randrange(0, HEIGHT//SNAKE_SIZE)*SNAKE_SIZE)
    return pos, ftype

def draw_glowing_food(pos, ftype):
    x,y = pos
    t = time.time()*5
    radius = SNAKE_SIZE//2 + int(4*math.sin(t))
    if ftype == NORMAL:
        color = YELLOW
    elif ftype == SHRINK:
        color = RED
    else:  # DOUBLE
        color = GREEN
    pygame.draw.circle(screen,color,(x+SNAKE_SIZE//2,y+SNAKE_SIZE//2),radius)
    pygame.draw.circle(screen,color,(x+SNAKE_SIZE//2,y+SNAKE_SIZE//2),SNAKE_SIZE//2,2)

def burst_food(pos,color):
    # Simple burst effect
    for r in range(5,25,5):
        pygame.draw.circle(screen,color,(pos[0]+SNAKE_SIZE//2,pos[1]+SNAKE_SIZE//2),r,2)

# --- Main Menu ---
def main_menu():
    while True:
        screen.fill(BLACK)
        draw_centered_text(screen,"SNAKE ADVENTURE",FONT_TITLE,CYAN,150)
        draw_centered_text(screen,"Press ENTER to Play",FONT_INSTR,WHITE,300)
        draw_centered_text(screen,"Press I for Instructions",FONT_INSTR,WHITE,350)
        draw_centered_text(screen,"Press ESC to Quit",FONT_INSTR,WHITE,400)
        pygame.display.flip()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_RETURN: return
                elif ev.key == pygame.K_ESCAPE: pygame.quit(); sys.exit()
                elif ev.key == pygame.K_i: instructions()

def instructions():
    while True:
        screen.fill(BLACK)
        draw_centered_text(screen,"Instructions",FONT_TITLE,YELLOW,100)
        instr_text = [
            "Arrow Keys: Move Snake",
            "P: Pause/Resume",
            "Eat Yellow: +10 or +20",
            "Eat Green: Double-length Snake",
            "Eat Red: Shrinks Snake & -10 or -20",
            "Food disappears after a few seconds",
            "Avoid colliding with yourself"
        ]
        for i,line in enumerate(instr_text):
            draw_centered_text(screen,line,FONT_INSTR,WHITE,180+i*40)
        draw_centered_text(screen,"Press ESC to return",FONT_INSTR,CYAN,500)
        pygame.display.flip()
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE: return

class Particle:
    def __init__(self, pos, color):
        self.x, self.y = pos
        self.color = color
        angle = random.uniform(0, 2*math.pi)
        speed = random.uniform(2,6)
        self.vx = math.cos(angle)*speed
        self.vy = math.sin(angle)*speed
        self.life = 20

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self, surface):
        if self.life > 0:
            alpha = max(0, int(255*(self.life/20)))
            surf = pygame.Surface((4,4), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*self.color, alpha), (2,2), 2)
            surface.blit(surf, (int(self.x), int(self.y)))

def game_scene():
    snake = [(100,100),(80,100),(60,100)]
    direction = "RIGHT"
    score = 0
    snake_speed = FPS
    food, food_type = spawn_new_food()
    food_spawn_time = time.time()
    food_eaten_count = 0
    paused = False
    wiggle = False
    wiggle_timer = 0
    grid_offset = 0
    particles = []

    while True:
        screen.fill(BLACK)

        # Animated grid
        grid_offset += 0.3
        if grid_offset >= SNAKE_SIZE: grid_offset = 0
        for x in range(-SNAKE_SIZE, WIDTH, SNAKE_SIZE):
            pygame.draw.line(screen,DARK_GRAY,(x+grid_offset,0),(x+grid_offset,HEIGHT))
        for y in range(-SNAKE_SIZE, HEIGHT, SNAKE_SIZE):
            pygame.draw.line(screen,DARK_GRAY,(0,y+grid_offset),(WIDTH,y+grid_offset))

        # Events
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_p: paused = not paused
                if not paused:
                    if ev.key == pygame.K_UP and direction!="DOWN": direction="UP"
                    elif ev.key == pygame.K_DOWN and direction!="UP": direction="DOWN"
                    elif ev.key == pygame.K_LEFT and direction!="RIGHT": direction="LEFT"
                    elif ev.key == pygame.K_RIGHT and direction!="LEFT": direction="RIGHT"
                    elif ev.key == pygame.K_ESCAPE: return score

        if paused:
            draw_centered_text(screen,"PAUSED",FONT_TITLE,WHITE,HEIGHT//2)
            pygame.display.flip()
            clock.tick(FPS)
            continue

        # Move snake
        head_x, head_y = snake[0]
        if direction=="UP": head_y -= SNAKE_SIZE
        elif direction=="DOWN": head_y += SNAKE_SIZE
        elif direction=="LEFT": head_x -= SNAKE_SIZE
        elif direction=="RIGHT": head_x += SNAKE_SIZE
        head_x %= WIDTH
        head_y %= HEIGHT
        new_head = (head_x,head_y)
        if new_head in snake: break
        snake.insert(0,new_head)

        # Food disappears after 7s
        if time.time()-food_spawn_time>7:
            food, food_type = spawn_new_food()
            food_spawn_time = time.time()

        # Eating logic
        if new_head == food:
            if food_type==NORMAL:
                pts = random.choice([10,20])
                score += pts
            elif food_type==SHRINK:
                pts = random.choice([10,20])
                score -= pts
                if len(snake)>1: snake.pop()
                # Trigger explosion particles
                for _ in range(25):
                    particles.append(Particle((food[0]+SNAKE_SIZE//2, food[1]+SNAKE_SIZE//2), RED))
            elif food_type==DOUBLE:
                score += random.choice([15,25])
                snake.append(snake[-1])
                snake.append(snake[-1])
                for _ in range(25):
                    particles.append(Particle((food[0]+SNAKE_SIZE//2, food[1]+SNAKE_SIZE//2), GREEN))

            food, food_type = spawn_new_food()
            food_spawn_time = time.time()
            wiggle = True
            wiggle_timer = time.time()
            food_eaten_count += 1

            # Increase speed every 5 foods
            if food_eaten_count % 5 == 0: snake_speed += 1

        else:
            snake.pop()

        # Draw snake gradient + eyes
        for i,(sx,sy) in enumerate(snake):
            shade = 255 - i*5
            color = (0,shade,255-shade//2)
            pygame.draw.rect(screen,color,(sx,sy,SNAKE_SIZE,SNAKE_SIZE),border_radius=6)
            if i==0:
                pygame.draw.circle(screen,WHITE,(sx+6,sy+6),4)
                pygame.draw.circle(screen,WHITE,(sx+SNAKE_SIZE-6,sy+6),4)

        # Draw glowing food
        draw_glowing_food(food,food_type)

        # Flash / wiggle screen
        if wiggle and time.time()-wiggle_timer<0.15:
            flash = pygame.Surface((WIDTH,HEIGHT))
            flash.set_alpha(60)
            flash.fill(WHITE)
            screen.blit(flash,(0,0))
        else: wiggle=False

        # Update particles
        for p in particles[:]:
            p.update()
            p.draw(screen)
            if p.life<=0: particles.remove(p)

        # Score display with color transition
        score_color = [255,255,255]
        if wiggle:
            score_color = [random.randint(200,255) for _ in range(3)]
        score_text = FONT_INSTR.render(f"Score: {score}",True,score_color)
        screen.blit(score_text,(10,10))

        # Instructions display
        instr_text = FONT_INSTR.render("Arrow keys: Move | P: Pause | ESC: Quit",True,WHITE)
        screen.blit(instr_text,(10,HEIGHT-30))

        pygame.display.flip()
        clock.tick(snake_speed)

    return score

# --- Main Loop ---
while True:
    main_menu()
    final_score = game_scene()
    # Game over screen
    screen.fill(BLACK)
    draw_centered_text(screen,"GAME OVER",FONT_TITLE,RED,HEIGHT//3)
    draw_centered_text(screen,f"Final Score: {final_score}",FONT_INSTR,WHITE,HEIGHT//2)
    draw_centered_text(screen,"Press ENTER to return to Menu",FONT_INSTR,WHITE,HEIGHT//2+50)
    pygame.display.flip()
    waiting=True
    while waiting:
        for ev in pygame.event.get():
            if ev.type==pygame.QUIT: pygame.quit(); sys.exit()
            if ev.type==pygame.KEYDOWN:
                if ev.key==pygame.K_RETURN: waiting=False
