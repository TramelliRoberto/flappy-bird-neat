import neat
import os
import pickle
import pygame

from flappy_bird import BIRD_IMG, PIPE_IMG, BASE_IMG, BG_IMG, CLOUD_IMG, Bird, Pipe, Base, Cloud
from flappy_bird_neat import draw_window, SCREEN_WIDTH, SCREEN_HEIGHT, BASE_HEIGHT


def play(config_file, winner_file="winner.pkl"):
    config = neat.config.Config(
        neat.DefaultGenome, neat.DefaultReproduction,
        neat.DefaultSpeciesSet, neat.DefaultStagnation,
        config_file
    )

    with open(winner_file, "rb") as f:
        genome = pickle.load(f)

    net = neat.nn.FeedForwardNetwork.create(genome, config)

    pygame.init()
    win = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Flappy Bird - Il campione gioca")
    clock = pygame.time.Clock()

    bird = Bird(230, 350)
    base = Base(SCREEN_HEIGHT - BASE_HEIGHT)
    pipes = [Pipe(600)]
    clouds = [Cloud() for _ in range(3)]
    score = 0

    run = True
    while run:
        clock.tick(30)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

        pipe_ind = 0
        if len(pipes) > 1 and bird.x > pipes[0].x + pipes[0].PIPE_TOP.get_width():
            pipe_ind = 1

        bird.move()
        output = net.activate((
            bird.y,
            bird.vel,
            abs(bird.y - pipes[pipe_ind].height),
            abs(bird.y - pipes[pipe_ind].bottom),
        ))
        if output[0] > 0.5:
            bird.jump()

        base.move()
        for cloud in clouds:
            cloud.move()

        rem = []
        add_pipe = False
        for pipe in pipes:
            if pipe.collide(bird):
                run = False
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

        if bird.y + BIRD_IMG.get_height() >= SCREEN_HEIGHT - BASE_HEIGHT or bird.y < 0:
            run = False

        draw_window(win, [bird], pipes, base, clouds, score, "-", 1, score)

    pygame.quit()
    print(f"Il campione ha totalizzato: {score} punti")


if __name__ == "__main__":
    local_dir = os.path.dirname(__file__)
    config_path = os.path.join(local_dir, "config-feedforward.txt")
    winner_path = os.path.join(local_dir, "winner.pkl")
    play(config_path, winner_path)