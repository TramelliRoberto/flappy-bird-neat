# Flappy Bird + NEAT

Clone di Flappy Bird in pygame e un'IA che impara a giocarci con l'algoritmo genetico NEAT.

- `flappy_bird.py` - il gioco normale (spazio per saltare, R per ricominciare), il record resta salvato in `record.txt`
- `flappy_bird_neat.py` - allena la popolazione, alla fine salva il migliore in `winner.pkl`
- `play_winner.py` - fa giocare l'uccello migliore salvato

La rete riceve altezza e velocità dell'uccello e la distanza dai due bordi del tubo.
Le impostazioni di NEAT sono in `config-feedforward.txt`.

Nella repo c'è già un `winner.pkl` allenato, quindi si può lanciare subito `play_winner.py`.

## Avvio

```
pip install -r requirements.txt
python flappy_bird_neat.py
python play_winner.py
```
