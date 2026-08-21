"""
Référence n°1 : « Basic Strategy » — table de décision publiée, codée en dur.

Provenance : cette table est reprise telle quelle du projet NFP01 « Blackjack »
du même auteur (voir README § Provenance), où elle avait été établie à partir
de sources publiées (*Beat the Dealer* — E. Thorp ; *Professional Blackjack*
— S. Wong). Elle sert ici de **référence de comparaison**, pas de
contribution IA de ce projet : c'est justement ce qui la rend utile — elle
donne un étalon connu et publié auquel comparer les décisions du solveur
(``ai/solver.py``), qui lui *recalcule* la même chose par recherche plutôt
que de la lire dans une table. Un fort taux d'accord entre les deux (voir
``tests/test_solver.py`` et ``docs/documentation.md`` § Métriques) valide
que le solveur redécouvre par le calcul une stratégie humaine publiée,
sans jamais l'avoir reçue en entrée.
"""

from __future__ import annotations

from typing import Dict

from ..core import Action, Card, Hand, Rank
from .base_strategy import Strategy

# Codes : H=HIT, S=STAND, D=DOUBLE si possible sinon HIT, Ds=DOUBLE si
# possible sinon STAND, P=SPLIT, Ph=SPLIT si DAS sinon HIT,
# R=SURRENDER si possible sinon HIT.
_HARD_TABLE: Dict[int, Dict[int, str]] = {
    5:  {2: "H", 3: "H", 4: "H", 5: "H", 6: "H", 7: "H", 8: "H", 9: "H", 10: "H", 11: "H"},
    6:  {2: "H", 3: "H", 4: "H", 5: "H", 6: "H", 7: "H", 8: "H", 9: "H", 10: "H", 11: "H"},
    7:  {2: "H", 3: "H", 4: "H", 5: "H", 6: "H", 7: "H", 8: "H", 9: "H", 10: "H", 11: "H"},
    8:  {2: "H", 3: "H", 4: "H", 5: "H", 6: "H", 7: "H", 8: "H", 9: "H", 10: "H", 11: "H"},
    9:  {2: "H", 3: "D", 4: "D", 5: "D", 6: "D", 7: "H", 8: "H", 9: "H", 10: "H", 11: "H"},
    10: {2: "D", 3: "D", 4: "D", 5: "D", 6: "D", 7: "D", 8: "D", 9: "D", 10: "H", 11: "H"},
    11: {2: "D", 3: "D", 4: "D", 5: "D", 6: "D", 7: "D", 8: "D", 9: "D", 10: "D", 11: "H"},
    12: {2: "H", 3: "H", 4: "S", 5: "S", 6: "S", 7: "H", 8: "H", 9: "H", 10: "H", 11: "H"},
    13: {2: "S", 3: "S", 4: "S", 5: "S", 6: "S", 7: "H", 8: "H", 9: "H", 10: "H", 11: "H"},
    14: {2: "S", 3: "S", 4: "S", 5: "S", 6: "S", 7: "H", 8: "H", 9: "H", 10: "H", 11: "H"},
    15: {2: "S", 3: "S", 4: "S", 5: "S", 6: "S", 7: "H", 8: "H", 9: "H", 10: "R", 11: "H"},
    16: {2: "S", 3: "S", 4: "S", 5: "S", 6: "S", 7: "H", 8: "H", 9: "R", 10: "R", 11: "R"},
    17: {2: "S", 3: "S", 4: "S", 5: "S", 6: "S", 7: "S", 8: "S", 9: "S", 10: "S", 11: "S"},
    18: {2: "S", 3: "S", 4: "S", 5: "S", 6: "S", 7: "S", 8: "S", 9: "S", 10: "S", 11: "S"},
    19: {2: "S", 3: "S", 4: "S", 5: "S", 6: "S", 7: "S", 8: "S", 9: "S", 10: "S", 11: "S"},
    20: {2: "S", 3: "S", 4: "S", 5: "S", 6: "S", 7: "S", 8: "S", 9: "S", 10: "S", 11: "S"},
    21: {2: "S", 3: "S", 4: "S", 5: "S", 6: "S", 7: "S", 8: "S", 9: "S", 10: "S", 11: "S"},
}

_SOFT_TABLE: Dict[int, Dict[int, str]] = {
    13: {2: "H", 3: "H", 4: "H", 5: "D", 6: "D", 7: "H", 8: "H", 9: "H", 10: "H", 11: "H"},
    14: {2: "H", 3: "H", 4: "H", 5: "D", 6: "D", 7: "H", 8: "H", 9: "H", 10: "H", 11: "H"},
    15: {2: "H", 3: "H", 4: "D", 5: "D", 6: "D", 7: "H", 8: "H", 9: "H", 10: "H", 11: "H"},
    16: {2: "H", 3: "H", 4: "D", 5: "D", 6: "D", 7: "H", 8: "H", 9: "H", 10: "H", 11: "H"},
    17: {2: "H", 3: "D", 4: "D", 5: "D", 6: "D", 7: "H", 8: "H", 9: "H", 10: "H", 11: "H"},
    18: {2: "S", 3: "Ds", 4: "Ds", 5: "Ds", 6: "Ds", 7: "S", 8: "S", 9: "H", 10: "H", 11: "H"},
    19: {2: "S", 3: "S", 4: "S", 5: "S", 6: "S", 7: "S", 8: "S", 9: "S", 10: "S", 11: "S"},
    20: {2: "S", 3: "S", 4: "S", 5: "S", 6: "S", 7: "S", 8: "S", 9: "S", 10: "S", 11: "S"},
    21: {2: "S", 3: "S", 4: "S", 5: "S", 6: "S", 7: "S", 8: "S", 9: "S", 10: "S", 11: "S"},
}

# Clé : valeur d'une des deux cartes de la paire (11 = As, 10 = dix-valeur).
_PAIR_TABLE: Dict[int, Dict[int, str]] = {
    2:  {2: "Ph", 3: "Ph", 4: "P", 5: "P", 6: "P", 7: "P", 8: "H", 9: "H", 10: "H", 11: "H"},
    3:  {2: "Ph", 3: "Ph", 4: "P", 5: "P", 6: "P", 7: "P", 8: "H", 9: "H", 10: "H", 11: "H"},
    4:  {2: "H",  3: "H",  4: "H", 5: "Ph", 6: "Ph", 7: "H", 8: "H", 9: "H", 10: "H", 11: "H"},
    5:  {2: "D",  3: "D",  4: "D", 5: "D", 6: "D", 7: "D", 8: "D", 9: "D", 10: "H", 11: "H"},
    6:  {2: "Ph", 3: "P",  4: "P", 5: "P", 6: "P", 7: "H", 8: "H", 9: "H", 10: "H", 11: "H"},
    7:  {2: "P",  3: "P",  4: "P", 5: "P", 6: "P", 7: "P", 8: "H", 9: "H", 10: "H", 11: "H"},
    8:  {2: "P",  3: "P",  4: "P", 5: "P", 6: "P", 7: "P", 8: "P", 9: "P", 10: "P", 11: "P"},
    9:  {2: "P",  3: "P",  4: "P", 5: "P", 6: "P", 7: "S", 8: "P", 9: "P", 10: "S", 11: "S"},
    10: {2: "S",  3: "S",  4: "S", 5: "S", 6: "S", 7: "S", 8: "S", 9: "S", 10: "S", 11: "S"},
    11: {2: "P",  3: "P",  4: "P", 5: "P", 6: "P", 7: "P", 8: "P", 9: "P", 10: "P", 11: "P"},
}


def _resolve_code(code: str, hand: Hand, das_allowed: bool) -> Action:
    if code == "H":
        return Action.HIT
    if code == "S":
        return Action.STAND
    if code == "P":
        return Action.SPLIT if hand.can_split else Action.HIT
    if code == "Ph":
        return Action.SPLIT if (hand.can_split and das_allowed) else Action.HIT
    if code == "D":
        return Action.DOUBLE if hand.can_double else Action.HIT
    if code == "Ds":
        return Action.DOUBLE if hand.can_double else Action.STAND
    if code == "R":
        return Action.SURRENDER if hand.can_surrender else Action.HIT
    return Action.STAND  # filet défensif, ne devrait jamais être atteint.


class BasicStrategy(Strategy):
    """Stratégie de base publiée — décision optimale sans comptage, pour
    4-8 jeux / S17 / DAS / surrender tardif autorisé."""

    name = "Stratégie de base (référence livre)"
    description = (
        "Table de décision publiée (Thorp, Wong), codée en dur — sert de "
        "référence de comparaison, pas de contribution IA de ce projet."
    )
    is_ai = False

    def __init__(self, das_allowed: bool = True) -> None:
        self.das_allowed = das_allowed

    def recommend(self, hand: Hand, dealer_up: Card) -> Action:
        dealer_val = dealer_up.value  # 11 pour l'As, 10 pour V/D/R, sinon 2..9.

        if hand.can_split:
            pair_rank: Rank = hand.cards[0].rank
            key = 11 if pair_rank.is_ace else (10 if pair_rank.is_ten_value else pair_rank.points)
            return _resolve_code(_PAIR_TABLE[key][dealer_val], hand, self.das_allowed)

        if hand.is_soft and hand.total in _SOFT_TABLE:
            return _resolve_code(_SOFT_TABLE[hand.total][dealer_val], hand, self.das_allowed)

        total = hand.total
        if total <= 4:
            return Action.HIT
        if total >= 21:
            return Action.STAND
        return _resolve_code(_HARD_TABLE[total][dealer_val], hand, self.das_allowed)
