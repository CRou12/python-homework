# T4 – Des bots en série : fonctions comme valeurs, et réglages

En T3, votre bot était *une* fonction `move`, écrite à la main. Or un bot, c'est surtout une façon de juger les coups : aller vers le fruit, garder de la place, prendre du terrain à l'autre… Nous allons donc écrire ces façons de juger comme des fonctions de *score*, puis une fonction qui **fabrique** un bot à partir d'un score. Fabriquer un bot de plus ne coûtera alors qu'une ligne, et l'arène dira lequel est le meilleur.

C'est la mise en pratique de la séance 4 : `sorted(key=…)`, `lambda`, une fonction qui renvoie une fonction (une *closure*), et `@cache`.

## Rendu

Ce TP est **individuel** et volontairement court (comptez 2 à 3 h) : la séance 5 a lieu dès le mardi 15 décembre. Poussez le dossier `T4/` dans votre dépôt `python-homework` avant le **lundi 14 décembre 2026, 23 h 59** (cf. <https://python.mines.prasquier.dev/rendre/>). Écrivez votre nom en tête de `bot.py`.

Ce qui est attendu : les étapes 0 à 6, les tests au vert (`uv run pytest`), aucune remarque de `uv run ruff check .`, et le tableau de vos réglages en tête de `bot.py`. Votre `move` entre à la manche 2 du tournoi, cette fois en individuel.

## Et l'IA ?

Même règle que d'habitude : l'IA peut vous expliquer une erreur ou une notion (une closure, par ex.), mais **on ne copie jamais son code**. On comprend sa réponse assez bien pour réécrire le code soi-même, fenêtre de l'IA fermée. Complétion automatique coupée. Aux checkoffs, vous devez pouvoir expliquer chaque ligne.

## Mode d'emploi

Le projet reprend celui du T3, avec le corrigé :

| Fichier | Son rôle |
|---|---|
| `game.py` | les règles : le corrigé du T3, `step` compris |
| `bot.py` | **vos bots** : le corrigé du T3 en haut, puis ce que vous allez écrire |
| `reference.py` | le bot de l'étape 7 du T3 corrigé : la référence à battre |
| `hasard.py`, `tout_droit.py` | les deux adversaires du T3 |
| `arena.py` | l'arène, qui sait maintenant jouer plusieurs bots rangés dans le même fichier |
| `render.py` | pour regarder une partie (le seul fichier qui importe pygame) |
| `tests/` | les tests : ceux de `game.py` passent déjà, ceux de `bot.py` attendent vos étapes |

Vous n'écrivez que dans `bot.py`. Gardez les noms et les paramètres des fonctions : les tests s'en servent. Un commit à chaque étape qui marche.

## Étape 0 – On s'installe

Dézippez `T4-reglages.zip` à la racine de votre dépôt : vous obtenez un dossier `T4/`. Ouvrez-le dans VS Code, puis :

```bash
uv run pytest
uv run arena.py reference hasard
```

Les tests de `game.py` passent, ceux de `bot.py` tombent sur des `NotImplementedError("étape …")`. Lisez le haut de `bot.py` : `safe_moves`, `sure_moves` et `distances` viennent du corrigé du T3 (`distances` en plus rapide, cf. sa docstring), et deux fonctions sont nouvelles :

- `after(state, me, d)` : l'état après votre coup `d`, si l'autre va tout droit ;
- `territory(state, me, d)` : après le coup `d`, le nombre de cases où votre tête arrive avant celle de l'autre (c'était le bonus 4 du T3).

`territory` est une fonction de *score* : elle reçoit l'état, l'indice de votre serpent et un coup, et renvoie un nombre ; plus il est grand, meilleur est le coup. Toutes les fonctions de score de ce TP ont cette forme : `score(state, me, d)`.

## Étape 1 – Trier les coups

Écrivez `ranked(state, me, moves, score)`, qui renvoie la liste `moves` triée du meilleur coup au moins bon, selon `score`. Une ligne suffit, avec `sorted` et son paramètre `key`, comme en séance :

```python
sorted(["aaa", "b", "cc"], key=len)        # ['b', 'cc', 'aaa']
```

On donne `len` à `sorted` **sans l'appeler** : c'est `sorted` qui l'appelle, sur chaque élément. Seulement, ici, `score` attend trois arguments et `sorted` n'en donne qu'un, le coup : il faut donc lui passer une petite fonction d'un seul argument, qui appelle `score`. Une `lambda` fait l'affaire. Pensez enfin que `sorted` met les petits en premier, et que le paramètre `reverse=True` existe.

## Étape 2 – Deux scores

Écrivez deux fonctions de score, chacune en deux lignes, avec `after` et `distances` :

- `greedy(state, me, d)` : moins la distance de votre tête au fruit (`state.fruit`, pas celui de `after(...)` qui a déjà changé si vous venez de le manger !) après le coup `d` (plus on est près, plus le score est grand). Si le fruit est inatteignable, comptez une distance de `X * Y` ; `dict.get` prend une valeur par défaut ;
- `roomy(state, me, d)` : le nombre de cases que votre tête peut encore atteindre après le coup `d`.

💡 Après le coup, la tête est `after(...).snakes[me].head()`, et `distances` part de là.

## Étape 3 – La fabrique de bots

Écrivez `make_bot(score)`, qui **renvoie une fonction** `move(state, me)` : un bot. Ce bot cherche ses coups dans `sure_moves`, et sinon dans `safe_moves` (comme en T3, étape 7) ; s'il n'en trouve aucun, il va tout droit ; sinon, il joue le premier coup de `ranked`. La fonction `move` se définit à l'intérieur de `make_bot`, avec un `def`, et `make_bot` la renvoie sans l'appeler.

Puis, en bas de `bot.py`, fabriquez trois bots, une ligne chacun :

```python
gourmand = make_bot(greedy)
spacieux = make_bot(roomy)
territorial = make_bot(territory)
```

et faites-les jouer (le nom après le point est celui du bot dans `bot.py`) :

```bash
uv run arena.py bot.gourmand reference
uv run arena.py bot.spacieux reference
uv run arena.py bot.territorial reference
uv run arena.py bot.gourmand bot.territorial
```

Chaque partie de l'arène prend quelques dixièmes de seconde : comptez une vingtaine de secondes par commande. Regardez aussi `uv run arena.py bot.territorial` (seul sur le plateau) et `uv run render.py bot.territorial reference`. Comment expliquez-vous ce que vous voyez ?

Les trois bots sont faits par la même fonction `move`, et pourtant ils ne jouent pas pareil : chacun se souvient du `score` reçu par `make_bot` quand il a été fabriqué. C'est ce qu'on appelle une *closure*.

## Étape 4 – Mélanger deux scores

Aucun des trois n'est parfait. Écrivez `mix(a, b, w)`, qui renvoie **le score** `a + w × b`, c-à-d. une fonction `(state, me, d)` qui calcule `a(state, me, d) + w * b(state, me, d)`. Puis fabriquez un bot mélangé, et essayez-le :

```python
melange = make_bot(mix(greedy, territory, 0.1))
```

⚠️ Avant d'écrire `mix`, un élève a voulu fabriquer trois réglages d'un coup :

```python
bots = []
for w in (0.01, 0.1, 1):
    bots.append(make_bot(lambda state, me, d: greedy(state, me, d) + w * territory(state, me, d)))
```

Ses trois bots jouent exactement pareil. Pourquoi ? Et pourquoi `[make_bot(mix(greedy, territory, w)) for w in (0.01, 0.1, 1)]` n'a-t-il pas ce souci ? Répondez en deux phrases, en commentaire sous `mix`.

## Étape 5 – Ne pas calculer deux fois

Avec `melange`, chaque coup essayé lance trois parcours en largeur : un pour `greedy`, deux pour `territory`. Or celui de `greedy` et le premier de `territory` sont les mêmes : même état, même départ. Notez la durée qu'affiche `uv run arena.py bot.melange reference`, puis ajoutez `@cache` (de `functools`) juste au-dessus de `def distances`, et relancez.

`@cache` range chaque résultat dans un dictionnaire, dont la clé est faite des arguments : un second appel avec les mêmes arguments rend le résultat rangé, sans rien recalculer. Répondez en commentaire, au-dessus de `@cache` : pourquoi un `State` peut-il servir de clé ? Que se passerait-il si `Snake.body` était une liste, et à quel moment ?

Enfin, un cache n'oublie rien : au fil d'une partie, il garderait les distances de tous les états passés, qui ne reviendront jamais. Au début du `move` fabriqué par `make_bot`, videz-le avec `distances.cache_clear()`. Le test `le_cache_ne_grossit_pas_sans_fin` le vérifie.

## Étape 6 – Vos réglages, et le bot du tournoi

Essayez au moins trois réglages (des scores ou des poids différents, à vous de chercher), contre `reference` et contre `hasard`, et notez les résultats dans le tableau en tête de `bot.py`. Puis choisissez celui qui entre au tournoi, en remplaçant la fonction `move` du bas de `bot.py` par une ligne :

```python
move = territorial  # par ex.
```

et dites pourquoi, en une phrase, sous le tableau. `uv run arena.py bot reference` joue maintenant votre `move`.

## Le tournoi, manche 2

Votre `move` affronte ceux de toute la classe, en individuel, avec les règles de la manche 1 : 0,1 s par coup (au-delà, tout droit), une exception et le match est perdu, rien d'autre que la bibliothèque standard. Le classement est sur <https://python.mines.prasquier.dev/tournoi/>. Rien ne vous empêche d'inventer d'autres scores : chasser la tête de l'autre, rester loin des murs, viser les fruits de votre côté…

## Coups de pouce

À ne lire qu'après plusieurs minutes bloqués.

- **`TypeError: greedy() missing 2 required positional arguments: 'me' and 'd'`** : vous avez passé `score` directement à `key=` ; `sorted` ne donne qu'un argument, le coup. Enveloppez-le dans une `lambda d: …`.
- **`TypeError: 'NoneType' object is not callable`** : `make_bot` ne renvoie rien ; il manque `return move` (sans parenthèses : on renvoie la fonction, on ne l'appelle pas).
- **`NameError: name 'state' is not defined`, dans `make_bot`** : vous avez écrit `return move(state, me)`, qui appelle le bot au lieu de le renvoyer.
- **Le gourmand tourne en rond loin du fruit** : vérifiez le signe de `greedy` : plus près doit donner un score plus grand.
- **Le gourmand évite le fruit juste devant sa tête** : vous avez cherché `nxt.fruit` au lieu de `state.fruit` ; quand le coup mange le fruit, `step` en replace un autre ailleurs, donc `nxt.fruit` s'éloigne.
- **`TypeError: unhashable type`** après `@cache` : un argument de `distances` n'est pas hashable ; vérifiez que vous lui passez bien un `State` et une case (un tuple), pas une liste.

Pour toute question, posez-la depuis votre lien personnel (« Poser une question »), ou en début de séance.
