"""T3 – votre bot : il reçoit l'état de la partie, et répond une direction.

Binôme : Maude LAUBY ; Charlotte ROUPPERT

L'arène appelle move(state, me) à chaque tour ; `me` est l'indice de votre
serpent dans state.snakes. Pas de pygame ici : l'arène joue sans fenêtre.
"""

from collections import deque  # noqa: F401  (pour l'étape 5)

from game import DIRECTIONS, Direction, State, Tile, in_scope, is_reverse, step  # noqa: F401


def safe_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, si l'autre va tout droit.

    Jamais de demi-tour dans la liste.
    """
    safe_moves = []

    for move in DIRECTIONS:
        if len(state.snakes)==2:
            not_me = (me+1)%2
            moves = (move,state.snakes[not_me].direction)
        else:
            moves = (move,)
        next_step = step(state,moves)
        alive = next_step.snakes[me].alive
        if alive and not is_reverse(move,state.snakes[me].direction):
            safe_moves.append(move) 

    return safe_moves


def sure_moves(state: State, me: int) -> list[Direction]:
    """Les directions où mon serpent survit au prochain tour, quoi que fasse l'autre.

    En solo, ce sont les mêmes que safe_moves.
    """
    raise NotImplementedError("étape 7")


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
    file = deque([start])
    while len(file)!=0:
        tile = file.popleft()
        for neighbour in neighbours(state,tile):
            if neighbour[1] not in dist:
                dist[neighbour[1]] = dist[tile] + 1
                file.append(neighbour[1])
    return dist



def first_step(state: State, start: Tile, goal: Tile) -> Direction | None:
    """La première direction d'un plus court chemin de `start` à `goal`, ou None."""
    dir = {}
    file = deque([])
    for neighbour in neighbours(state,start):
        file.append(neighbour[1])
        dir[neighbour[1]]=neighbour[0] 

    while len(file)!=0:
        tile = file.popleft()
        for neighbour in neighbours(state,tile):
            if neighbour[1] not in dir:
                dir[neighbour[1]]=dir[tile]


def move(state: State, me: int) -> Direction:
    # Pour l'instant : tout droit. Étape 4 : une direction de safe_moves.
    # Étape 6 : vers le fruit, par le plus court chemin.
    # Étape 7 : les directions de sure_moves d'abord, celles de safe_moves à défaut.
    if len(safe_moves(state,me))==0:
        return state.snakes[me].direction
    return safe_moves(state,me)[0]
