"""
Module ``dealer_probs`` — distribution exacte du total final du croupier.

Le croupier ne « décide » jamais rien (règle fixe : tirer sous 17, s'arrêter
à 17+, éventuellement tirer sur 17 « soft » selon la variante H17). Calculer
la probabilité de chacun de ses totaux finaux (17, 18, 19, 20, 21 ou buste)
est donc un pur calcul combinatoire — mais il se prête exactement au même
schéma récursif que les recherches vues en cours (TD01/TD02) : on explore un
arbre de tirages possibles, sans le reconstruire deux fois grâce à la
mémoïsation (``functools.lru_cache``), exactement comme un DFS/UCS mémoïsé
évite de ré-explorer un nœud déjà visité.

C'est le premier étage de l'**expectiminimax** utilisé par le solveur
(``solver.py``) : un arbre de décision où le croupier ne joue pas contre le
joueur (ce n'est pas un adversaire qui minimise, comme dans TP02 / le jeu de
Hex) mais où chaque tirage de carte est un nœud de hasard pondéré par sa
probabilité — d'où « expecti- » (espérance) plutôt que « mini- » (minimum).
"""

from __future__ import annotations

from functools import lru_cache
from typing import Dict, Union

from .mdp import CARD_PROBS, add_card_value

#: Clé d'issue pour un croupier brûlé (dépassement de 21).
BUST = "bust"

DealerOutcome = Dict[Union[int, str], float]


@lru_cache(maxsize=None)
def dealer_final_distribution(total: int, soft: bool, hit_soft_17: bool) -> DealerOutcome:
    """Distribution de probabilité du total final du croupier, en partant
    d'un état ``(total, soft)`` donné et en appliquant sa règle de jeu fixe.

    :param total:         Total courant du croupier.
    :param soft:          Main actuelle « soft » (As compté 11) ou non.
    :param hit_soft_17:   True si le croupier tire sur 17 « soft » (règle H17).
    :return: dict associant chaque issue (17, 18, 19, 20, 21 ou ``BUST``) à
             sa probabilité ; les probabilités somment à 1.0.
    """
    if total > 21:
        return {BUST: 1.0}

    must_stand = total >= 18 or (total == 17 and not (soft and hit_soft_17))
    if must_stand:
        return {total: 1.0}

    distribution: DealerOutcome = {}
    for card_value, p in CARD_PROBS:
        new_total, new_soft, bust = add_card_value(total, soft, card_value)
        if bust:
            distribution[BUST] = distribution.get(BUST, 0.0) + p
            continue
        sub = dealer_final_distribution(new_total, new_soft, hit_soft_17)
        for outcome, sub_p in sub.items():
            distribution[outcome] = distribution.get(outcome, 0.0) + p * sub_p
    return distribution


def dealer_distribution_from_upcard(up_value: int, hit_soft_17: bool) -> DealerOutcome:
    """Distribution du total final du croupier connaissant seulement sa
    carte visible (avant qu'il ne tire ses cartes suivantes)."""
    soft = up_value == 11
    return dealer_final_distribution(up_value, soft, hit_soft_17)
