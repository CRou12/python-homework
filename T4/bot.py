"""T4 – vos bots : des bots fabriqués par une fonction, et leurs réglages.

Nom : (votre nom ici)

Réglages essayés (étape 6) : pour chacun, ce que donnent
uv run arena.py <bot> reference   et   uv run arena.py <bot> hasard

| bot | contre reference | contre hasard |
|-----|------------------|---------------|
|     |                  |               |

Celui qui entre au tournoi, et pourquoi :
"""

from collections import deque
from functools import cache  # noqa: F401  (pour l'étape 5)

from game import DIRECTIONS, Direction, State, Tile, X, Y, in_scope, is_reverse, step

# --- le T3, corrigé (déjà écrit) -------------------------------------------------


def safe_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, si l'autre va tout droit."""
    snake = state.snakes[me]
    safe = []
    for d in DIRECTIONS:
        if is_reverse(d, snake.direction):
            continue
        moves = [s.direction for s in state.snakes]
        moves[me] = d
        if step(state, tuple(moves)).snakes[me].alive:
            safe.append(d)
    return safe


def sure_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, quoi que fasse l'autre."""
    if len(state.snakes) == 1:
        return safe_moves(state, me)
    other = 1 - me
    sure = []
    for d in safe_moves(state, me):
        survives = True
        for e in DIRECTIONS:
            moves = [d, d]
            moves[other] = e
            if not step(state, tuple(moves)).snakes[me].alive:
                survives = False
        if survives:
            sure.append(d)
    return sure


def distances(state: State, start: Tile) -> dict[Tile, int]:
    """La distance de `start` à chaque case libre atteignable (parcours en largeur).

    Le parcours du T3, en plus rapide : les obstacles sont calculés une fois par appel,
    et non plus pour chaque case visitée (c'était l'indice du bonus 5).
    """
    obstacles = {t for snake in state.snakes for t in snake.body}
    dist = {start: 0}
    queue = deque([start])
    while queue:
        x, y = tile = queue.popleft()
        for nxt in ((x, y - 1), (x, y + 1), (x - 1, y), (x + 1, y)):
            if in_scope(nxt) and nxt not in obstacles and nxt not in dist:
                dist[nxt] = dist[tile] + 1
                queue.append(nxt)
    return dist


def after(state: State, me: int, d: Direction) -> State:
    """L'état après mon coup `d`, si l'autre va tout droit."""
    moves = [s.direction for s in state.snakes]
    moves[me] = d
    return step(state, tuple(moves))


def territory(state: State, me: int, d: Direction) -> int:
    """Après le coup `d`, le nombre de cases où ma tête arrive strictement avant l'autre."""
    nxt = after(state, me, d)
    mine = distances(nxt, nxt.snakes[me].head())
    if len(nxt.snakes) == 1:
        return len(mine)
    theirs = distances(nxt, nxt.snakes[1 - me].head())
    return sum(1 for tile, n in mine.items() if n < theirs.get(tile, X * Y))


# --- étape 1 : trier les coups ------------------------------------------------------


def ranked(state: State, me: int, moves: list[Direction], score) -> list[Direction]:
    """Les coups, du meilleur au moins bon selon `score(state, me, d)` (plus grand = mieux)."""
    return sorted(moves, key=lambda x: score(state,me,x), reverse=True)


# --- étape 2 : deux scores ----------------------------------------------------------


def greedy(state: State, me: int, d: Direction) -> int:
    """Moins la distance au fruit après le coup `d` : plus on est près, plus c'est grand."""
    raise NotImplementedError("étape 2")


def roomy(state: State, me: int, d: Direction) -> int:
    """Le nombre de cases que ma tête peut encore atteindre après le coup `d`."""
    raise NotImplementedError("étape 2")


# --- étape 3 : la fabrique ----------------------------------------------------------


def make_bot(score):
    """Un bot qui joue, parmi les coups sûrs, celui que `score` préfère."""
    raise NotImplementedError("étape 3")


# --- étape 4 : mélanger deux scores ----------------------------------------------------


def mix(a, b, w: float):
    """Le score a + w × b."""
    raise NotImplementedError("étape 4")


# --- les bots -------------------------------------------------------------------------
# Étape 3 : fabriquez vos bots ici, un par ligne (gourmand = make_bot(greedy)…).


def move(state: State, me: int) -> Direction:
    """En attendant vos bots : tout droit. À l'étape 6, remplacez-la par `move = …`."""
    return state.snakes[me].direction
