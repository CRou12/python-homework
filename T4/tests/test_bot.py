"""Les tests de vos bots. Lancez-les avec : uv run pytest

Au début, ceux des étapes 1 à 5 sont rouges : chaque étape en fait passer quelques-uns.
"""

import arena
import bot
from game import DOWN, LEFT, RIGHT, UP, Snake, State, step, winner


def lone(body, direction, fruit):
    return State((Snake(body, direction),), fruit)


# Un serpent en (2, 5) → (3, 5), qui va à droite ; le fruit en (6, 5).
OPEN = lone(((2, 5), (3, 5)), RIGHT, (6, 5))

#   Un cul-de-sac en haut à gauche : la tête H en (1, 1) va à gauche ; X, le corps.
#   En haut, il ne reste que (1, 0) et (0, 0) : le fruit F est au fond. En bas, tout le plateau.
#   F . X
#   X H X
#   . . . (le reste du plateau)
POCKET = lone(((9, 9), (2, 0), (2, 1), (0, 1), (1, 1)), LEFT, (0, 0))


# --- étape 1 : trier les coups ----------------------------------------------------


def test_ranked_trie_du_meilleur_au_moins_bon():
    def to_the_right(state, me, d):
        return d[0]  # RIGHT : 1, UP et DOWN : 0, LEFT : -1

    assert bot.ranked(OPEN, 0, [LEFT, UP, RIGHT], to_the_right) == [RIGHT, UP, LEFT]


def test_ranked_ne_modifie_pas_la_liste():
    moves = [LEFT, UP, RIGHT]
    bot.ranked(OPEN, 0, moves, lambda state, me, d: d[0])
    assert moves == [LEFT, UP, RIGHT]


# --- étape 2 : deux scores ------------------------------------------------------


def test_greedy_prefere_le_coup_vers_le_fruit():
    assert bot.greedy(OPEN, 0, RIGHT) > bot.greedy(OPEN, 0, UP)
    assert bot.greedy(OPEN, 0, RIGHT) == -2  # la tête en (4, 5), le fruit en (6, 5)


def test_roomy_compte_les_cases_atteignables():
    assert bot.roomy(POCKET, 0, UP) == 2  # (1, 0) et (0, 0)
    assert bot.roomy(POCKET, 0, DOWN) > 300


# --- étape 3 : la fabrique ------------------------------------------------------


def test_make_bot_renvoie_une_fonction():
    gourmand = bot.make_bot(bot.greedy)
    assert callable(gourmand)
    assert gourmand(OPEN, 0) == RIGHT


def test_deux_bots_deux_scores():
    #   chaque bot se souvient de SON score : le gourmand entre dans le cul-de-sac, pas l'autre
    assert bot.make_bot(bot.greedy)(POCKET, 0) == UP
    assert bot.make_bot(bot.roomy)(POCKET, 0) == DOWN


def test_le_bot_fabrique_mange_en_solo():
    end = arena.play([bot.make_bot(bot.greedy)], seed=0)
    assert len(end.snakes[0].body) - 3 >= 10


# --- étape 4 : mélanger deux scores ----------------------------------------------


def test_mix_additionne_avec_un_poids():
    def one(state, me, d):
        return 1

    def two(state, me, d):
        return 2

    assert bot.mix(one, two, 10)(OPEN, 0, UP) == 21
    assert bot.mix(two, one, 0.5)(OPEN, 0, UP) == 2.5


def test_mix_dans_une_boucle():
    def zero(state, me, d):
        return 0

    def one(state, me, d):
        return 1

    scores = [bot.mix(zero, one, w) for w in (1, 10, 100)]
    assert [score(OPEN, 0, UP) for score in scores] == [1, 10, 100]


# --- étape 5 : @cache --------------------------------------------------------------


def test_distances_se_souvient():
    assert hasattr(bot.distances, "cache_info"), "distances n'est pas décorée par @cache"
    bot.distances.cache_clear()
    bot.distances(OPEN, (3, 5))
    bot.distances(OPEN, (3, 5))
    assert bot.distances.cache_info().hits == 1


def test_le_cache_ne_grossit_pas_sans_fin():
    #   après 100 tours, le cache ne garde que ce qui sert au tour en cours
    state = OPEN
    move = bot.make_bot(bot.greedy)
    for _ in range(100):
        state = step(state, (move(state, 0),))
    assert bot.distances.cache_info().currsize < 20


# --- étape 6 : le bot du tournoi ------------------------------------------------


def test_move_bat_tout_droit():
    end = arena.play([bot.move, arena.load("tout_droit")], seed=0)
    assert winner(end) == 0
