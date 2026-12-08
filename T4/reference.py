"""Le bot de référence : le corrigé du T3, étape 7 (vers le fruit, en supposant le pire).

C'est lui qu'il faut battre au tournoi : uv run arena.py bot reference
"""

from collections import deque

from game import DIRECTIONS, Direction, State, Tile, in_scope, is_reverse, step


def safe_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, si l'autre va tout droit.

    Jamais de demi-tour dans la liste.
    """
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


def neighbours(state: State, tile: Tile) -> list[tuple[Direction, Tile]]:
    """Les cases libres voisines de `tile`, avec la direction pour y aller."""
    obstacles = {t for snake in state.snakes for t in snake.body}
    result = []
    for d in DIRECTIONS:
        nxt = (tile[0] + d[0], tile[1] + d[1])
        if in_scope(nxt) and nxt not in obstacles:
            result.append((d, nxt))
    return result


def distances(state: State, start: Tile) -> dict[Tile, int]:
    """La distance de `start` à chaque case libre atteignable (parcours en largeur)."""
    dist = {start: 0}
    queue = deque([start])
    while queue:
        tile = queue.popleft()
        for _, nxt in neighbours(state, tile):
            if nxt not in dist:
                dist[nxt] = dist[tile] + 1
                queue.append(nxt)
    return dist


def first_step(state: State, start: Tile, goal: Tile) -> Direction | None:
    """La première direction d'un plus court chemin de `start` à `goal`, ou None."""
    first = {start: None}
    queue = deque([start])
    while queue:
        tile = queue.popleft()
        if tile == goal:
            return first[tile]
        for d, nxt in neighbours(state, tile):
            if nxt not in first:
                first[nxt] = d if tile == start else first[tile]
                queue.append(nxt)
    return None


def move(state: State, me: int) -> Direction:
    snake = state.snakes[me]
    safe = sure_moves(state, me)
    if not safe:
        safe = safe_moves(state, me)  # rien de sûr : on parie que l'autre va tout droit
    d = first_step(state, snake.head(), state.fruit)
    if d in safe:
        return d
    if safe:
        return safe[0]
    return snake.direction  # perdu d'avance
