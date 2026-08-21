"""
Référence n°2 : agent aléatoire — la ligne de base « pire cas ».

Choisit une action valide au hasard, sans aucune logique. Sert de repère bas
dans les comparaisons de ``ai/evaluation.py`` : si un agent IA ne fait pas
significativement mieux qu'un choix aléatoire, quelque chose ne va pas.
"""

from __future__ import annotations

import random

from ..core import Action, Card, Hand
from .base_strategy import Strategy


class RandomStrategy(Strategy):
    """Choisit une action valide uniformément au hasard."""

    name = "Aléatoire (ligne de base)"
    description = "Choisit une action valide au hasard — repère du pire cas."
    is_ai = False

    def __init__(self, seed: int = None) -> None:  # noqa: ANN001
        self._rng = random.Random(seed)

    def recommend(self, hand: Hand, dealer_up: Card) -> Action:  # noqa: ARG002
        options = [Action.HIT, Action.STAND]
        if hand.can_double:
            options.append(Action.DOUBLE)
        if hand.can_split:
            options.append(Action.SPLIT)
        if hand.can_surrender:
            options.append(Action.SURRENDER)
        return self._rng.choice(options)
