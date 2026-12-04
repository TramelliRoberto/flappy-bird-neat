import pygame
import random
import os

# Inizializzazione di pygame
pygame.init()

# Costanti per il gioco
SCREEN_WIDTH = 500
SCREEN_HEIGHT = 700
BASE_HEIGHT = 100
BIRD_WIDTH = 40
BIRD_HEIGHT = 40
PIPE_WIDTH = 70
PIPE_HEIGHT = 500
GAP_SIZE = 200

# Colori
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Ottiene il percorso corrente del file Python
current_path = os.path.dirname(__file__)
image_path = os.path.join(current_path, "imgs")
RECORD_FILE = os.path.join(current_path, "record.txt")

# Carica e ridimensiona le immagini
BIRD_IMG = pygame.transform.scale(pygame.image.load(os.path.join(image_path, "bird.png")), (BIRD_WIDTH, BIRD_HEIGHT))
PIPE_IMG = pygame.transform.scale(pygame.image.load(os.path.join(image_path, "pipe.png")), (PIPE_WIDTH, PIPE_HEIGHT))
BASE_IMG = pygame.transform.scale(pygame.image.load(os.path.join(image_path, "base.png")), (SCREEN_WIDTH, BASE_HEIGHT))
BG_IMG = pygame.transform.scale(pygame.image.load(os.path.join(image_path, "bg.png")), (SCREEN_WIDTH, SCREEN_HEIGHT))
CLOUD_IMG = pygame.transform.scale(pygame.image.load(os.path.join(image_path, "cloud.png")), (100, 50))

SCORE_FONT = pygame.font.SysFont("comicsans", 50)
GAME_OVER_FONT = pygame.font.SysFont("comicsans", 70)
RESTART_FONT = pygame.font.SysFont("comicsans", 30)

def carica_record():
    try:
        with open(RECORD_FILE) as f:
            return int(f.read().strip() or 0)
    except (FileNotFoundError, ValueError):
        return 0


def salva_record(record):
    with open(RECORD_FILE, "w") as f:
        f.write(str(record))


# Classi per il gioco
class Bird:
    IMGS = BIRD_IMG
    MAX_ROTATION = 25
    ROT_VEL = 20
    ANIMATION_TIME = 5

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.tilt = 0
        self.tick_count = 0
        self.vel = 0
        self.height = self.y
        self.img = self.IMGS

    def jump(self):
        self.vel = -10.5
        self.tick_count = 0
        self.height = self.y

    def move(self):
        self.tick_count += 1
        d = self.vel * self.tick_count + 1.5 * self.tick_count**2

        if d >= 16:
            d = 16
        if d < 0:
            d -= 2

        self.y = self.y + d

        if d < 0 or self.y < self.height + 50:
            if self.tilt < self.MAX_ROTATION:
                self.tilt = self.MAX_ROTATION
        else:
            if self.tilt > -90:
                self.tilt -= self.ROT_VEL

    def draw(self, win):
        rotated_image = pygame.transform.rotate(self.img, self.tilt)
        new_rect = rotated_image.get_rect(center=self.img.get_rect(topleft=(self.x, self.y)).center)
        win.blit(rotated_image, new_rect.topleft)

    def get_mask(self):
        return pygame.mask.from_surface(self.img)

class Pipe:
    def __init__(self, x):
        self.x = x
        self.height = 0
        self.gap = GAP_SIZE
        self.top = 0
        self.bottom = 0
        self.PIPE_TOP = pygame.transform.flip(PIPE_IMG, False, True)
        self.PIPE_BOTTOM = PIPE_IMG
        self.passed = False
        self.set_height()

    def set_height(self):
        self.height = random.randrange(50, 450)
        self.top = self.height - self.PIPE_TOP.get_height()
        self.bottom = self.height + self.gap

    def move(self):
        self.x -= 5

    def draw(self, win):
        win.blit(self.PIPE_TOP, (self.x, self.top))
        win.blit(self.PIPE_BOTTOM, (self.x, self.bottom))

    def collide(self, bird):
        bird_mask = bird.get_mask()
        top_mask = pygame.mask.from_surface(self.PIPE_TOP)
        bottom_mask = pygame.mask.from_surface(self.PIPE_BOTTOM)

        top_offset = (self.x - bird.x, self.top - round(bird.y))
        bottom_offset = (self.x - bird.x, self.bottom - round(bird.y))

        b_point = bird_mask.overlap(bottom_mask, bottom_offset)
        t_point = bird_mask.overlap(top_mask, top_offset)

        if t_point or b_point:
            return True

        return False

class Base:
    def __init__(self, y):
        self.y = y
        self.x1 = 0
        self.x2 = SCREEN_WIDTH
        self.VELOCITY = 5

    def move(self):
        self.x1 -= self.VELOCITY
        self.x2 -= self.VELOCITY

        if self.x1 + SCREEN_WIDTH < 0:
            self.x1 = self.x2 + SCREEN_WIDTH

        if self.x2 + SCREEN_WIDTH < 0:
            self.x2 = self.x1 + SCREEN_WIDTH

    def draw(self, win):
        win.blit(BASE_IMG, (self.x1, self.y))
        win.blit(BASE_IMG, (self.x2, self.y))

class Cloud:
    def __init__(self):
        self.x = SCREEN_WIDTH
        self.y = random.randint(50, 300)
        self.speed = random.uniform(0.5, 1.5)

    def move(self):
        self.x -= self.speed
        if self.x < -100:
            self.x = SCREEN_WIDTH
            self.y = random.randint(50, 300)

    def draw(self, win):
        win.blit(CLOUD_IMG, (self.x, self.y))

def draw_window(win, bird, pipes, base, clouds, score, game_over=False, record=0):
    win.blit(BG_IMG, (0, 0))

    for cloud in clouds:
        cloud.draw(win)

    for pipe in pipes:
        pipe.draw(win)

    base.draw(win)
    bird.draw(win)

    text = SCORE_FONT.render(str(score), 1, WHITE)
    win.blit(text, (SCREEN_WIDTH / 2 - text.get_width() / 2, 50))

    record_text = RESTART_FONT.render(f"Record: {record}", 1, WHITE)
    win.blit(record_text, (10, 10))

    if game_over:
        game_over_text = GAME_OVER_FONT.render("Game Over", 1, WHITE)
        win.blit(game_over_text, (SCREEN_WIDTH / 2 - game_over_text.get_width() / 2, SCREEN_HEIGHT / 2 - game_over_text.get_height() / 2))

        restart_text = RESTART_FONT.render("Premi R per rigiocare", 1, WHITE)
        win.blit(restart_text, (SCREEN_WIDTH / 2 - restart_text.get_width() / 2, SCREEN_HEIGHT / 2 + game_over_text.get_height() / 2 + 10))

    pygame.display.update()

def main():
    bird = Bird(230, 350)
    base = Base(SCREEN_HEIGHT - BASE_HEIGHT)
    pipes = [Pipe(600)]
    clouds = [Cloud() for _ in range(3)]
    score = 0
    clock = pygame.time.Clock()

    win = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Flappy Bird")

    run = True
    game_over = False
    record = carica_record()
    while run:
        clock.tick(30)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and not game_over:
                    bird.jump()
                if event.key == pygame.K_r and game_over:
                    bird = Bird(230, 350)
                    pipes = [Pipe(600)]
                    clouds = [Cloud() for _ in range(3)]
                    score = 0
                    game_over = False

        if not game_over:
            bird.move()
            base.move()

            for cloud in clouds:
                cloud.move()

            rem = []
            add_pipe = False
            for pipe in pipes:
                if pipe.collide(bird):
                    game_over = True

                if pipe.x + pipe.PIPE_TOP.get_width() < 0:
                    rem.append(pipe)

                if not pipe.passed and pipe.x < bird.x:
                    pipe.passed = True
                    add_pipe = True

                pipe.move()

            if add_pipe:
                score += 1
                pipes.append(Pipe(SCREEN_WIDTH))

            for r in rem:
                pipes.remove(r)

            if bird.y + bird.img.get_height() >= SCREEN_HEIGHT - BASE_HEIGHT or bird.y < 0:
                game_over = True

            if game_over and score > record:
                record = score
                salva_record(record)

        draw_window(win, bird, pipes, base, clouds, score, game_over, record)

    pygame.quit()

if __name__ == "__main__":
    main()