import neat
import os
import pickle
import pygame

from flappy_bird import (
    BIRD_IMG, PIPE_IMG, BASE_IMG, BG_IMG, CLOUD_IMG,
    Bird, Pipe, Base, Cloud
)

# Costanti per il gioco
SCREEN_WIDTH = 500
SCREEN_HEIGHT = 700
BASE_HEIGHT = 100
WHITE = (255, 255, 255)

pygame.font.init()
STAT_FONT = pygame.font.SysFont("comicsans", 28)
END_FONT = pygame.font.SysFont("comicsans", 60)

GEN = 0
BEST_SCORE = 0


class TrainingStopped(Exception):
    """Sollevata quando l'utente chiude la finestra durante l'allenamento,
    cosi' possiamo interrompere in modo pulito e salvare il progresso."""
    pass


def draw_window(win, birds, pipes, base, clouds, score, gen, alive, best_score):
    win.blit(BG_IMG, (0, 0))

    for cloud in clouds:
        cloud.draw(win)

    for pipe in pipes:
        pipe.draw(win)

    base.draw(win)

    for bird in birds:
        bird.draw(win)

    score_label = STAT_FONT.render(f"Punteggio: {score}", True, WHITE)
    win.blit(score_label, (10, 10))

    gen_label = STAT_FONT.render(f"Generazione: {gen}", True, WHITE)
    win.blit(gen_label, (10, 40))

    alive_label = STAT_FONT.render(f"Vivi: {alive}", True, WHITE)
    win.blit(alive_label, (10, 70))

    best_label = STAT_FONT.render(f"Record: {best_score}", True, WHITE)
    win.blit(best_label, (10, 100))

    pygame.display.update()


def eval_genomes(genomes, config):
    """
    Valuta TUTTI i genomi di una generazione contemporaneamente:
    ogni genoma controlla il proprio uccello, ma tutti condividono
    gli stessi tubi. Questo è molto più veloce e realistico rispetto
    a valutare un genoma alla volta.
    """
    global GEN, BEST_SCORE
    GEN += 1

    win = pygame.display.get_surface()
    clock = pygame.time.Clock()

    nets = []
    ge = []
    birds = []

    for _, genome in genomes:
        genome.fitness = 0
        net = neat.nn.FeedForwardNetwork.create(genome, config)
        nets.append(net)
        birds.append(Bird(230, 350))
        ge.append(genome)

    base = Base(SCREEN_HEIGHT - BASE_HEIGHT)
    pipes = [Pipe(600)]
    clouds = [Cloud() for _ in range(3)]
    score = 0

    run = True
    while run and len(birds) > 0:
        clock.tick(30)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                # Non chiudiamo pygame/l'interprete qui: solleviamo
                # un'eccezione che run_neat() intercetta per fermare
                # l'allenamento e salvare comunque il miglior genoma.
                raise TrainingStopped()

        # Individua il tubo più vicino da usare come riferimento per la rete
        pipe_ind = 0
        if len(pipes) > 1 and birds[0].x > pipes[0].x + pipes[0].PIPE_TOP.get_width():
            pipe_ind = 1

        for x, bird in enumerate(birds):
            ge[x].fitness += 0.1
            bird.move()

            # Input alla rete neurale:
            # 1) altezza dell'uccello
            # 2) velocità verticale dell'uccello (aiuta a "prevedere" il movimento)
            # 3) distanza dal bordo superiore del gap
            # 4) distanza dal bordo inferiore del gap
            output = nets[x].activate((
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
        # Indici degli uccelli da eliminare in questo frame (uso un set per
        # evitare duplicati se un uccello viene "colpito" da più controlli)
        to_remove = set()

        for pipe in pipes:
            for x, bird in enumerate(birds):
                if pipe.collide(bird):
                    to_remove.add(x)

            if pipe.x + pipe.PIPE_TOP.get_width() < 0:
                rem.append(pipe)

            if not pipe.passed and birds and pipe.x < birds[0].x:
                pipe.passed = True
                add_pipe = True

            pipe.move()

        if add_pipe:
            score += 1
            BEST_SCORE = max(BEST_SCORE, score)
            for genome in ge:
                genome.fitness += 5
            pipes.append(Pipe(SCREEN_WIDTH))

        for r in rem:
            pipes.remove(r)

        # Segna anche gli uccelli che toccano terra o escono dallo schermo in alto
        for x, bird in enumerate(birds):
            if bird.y + BIRD_IMG.get_height() >= SCREEN_HEIGHT - BASE_HEIGHT or bird.y < 0:
                to_remove.add(x)

        # Rimuove tutti gli uccelli "morti" in questo frame in un colpo solo,
        # partendo dagli indici più alti così non si sfasano durante la rimozione
        for x in sorted(to_remove, reverse=True):
            ge[x].fitness -= 1
            nets.pop(x)
            ge.pop(x)
            birds.pop(x)

        draw_window(win, birds, pipes, base, clouds, score, GEN, len(birds), BEST_SCORE)


def run_neat(config_file):
    config = neat.config.Config(
        neat.DefaultGenome, neat.DefaultReproduction,
        neat.DefaultSpeciesSet, neat.DefaultStagnation,
        config_file
    )

    pygame.init()
    pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Flappy Bird - NEAT")

    population = neat.Population(config)
    population.add_reporter(neat.StdOutReporter(True))
    stats = neat.StatisticsReporter()
    population.add_reporter(stats)

    # Salva un checkpoint ogni 5 generazioni, cosi' si puo' riprendere
    # il training in caso di interruzione (vedi neat.Checkpointer.restore_checkpoint)
    population.add_reporter(neat.Checkpointer(5, filename_prefix="neat-checkpoint-"))

    winner = None
    try:
        winner = population.run(eval_genomes, 50)
        print('\nMiglior genoma:\n{!s}'.format(winner))
    except TrainingStopped:
        print('\nAllenamento interrotto manualmente (finestra chiusa).')
    except KeyboardInterrupt:
        print('\nAllenamento interrotto manualmente (Ctrl+C).')
    finally:
        # Se l'allenamento e' stato interrotto, population.run non ha
        # restituito nulla: recuperiamo il miglior genoma visto finora
        # dal reporter delle statistiche, cosi' non perdiamo il lavoro fatto.
        if winner is None:
            winner = stats.best_genome()

        if winner is not None:
            local_dir = os.path.dirname(__file__)
            winner_path = os.path.join(local_dir, "winner.pkl")
            with open(winner_path, "wb") as f:
                pickle.dump(winner, f)
            print(f"Genoma vincitore salvato in: {winner_path}")
        else:
            print("Nessun genoma da salvare (nessuna generazione completata).")

        pygame.quit()


if __name__ == "__main__":
    local_dir = os.path.dirname(__file__)
    config_path = os.path.join(local_dir, "config-feedforward.txt")
    run_neat(config_path)