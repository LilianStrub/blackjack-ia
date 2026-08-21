"""Adapte :class:`~blackjack_ia.ai.solver.ExpectiminimaxSolver` à l'interface
:class:`~.base_strategy.Strategy` attendue par le moteur de jeu (``game/``).
"""

from __future__ import annotations

from ..ai.solver import Decision, ExpectiminimaxSolver
from ..core import Action, Card, Hand, Rules
from .base_strategy import Strategy


class SolverStrategy(Strategy):
    """Agent IA n°1 : recherche exacte (voir ``ai/solver.py``)."""

    name = "Solveur (recherche exacte)"
    description = ExpectiminimaxSolver.description
    is_ai = True

    def __init__(self, rules: Rules) -> None:
        self._solver = ExpectiminimaxSolver(rules)

    def recommend(self, hand: Hand, dealer_up: Card) -> Action:
        return self._solver.recommend(hand, dealer_up)

    def explain(self, hand: Hand, dealer_up: Card) -> Decision:
        """Renvoie le détail des EV par action — utilisé par le mode
        d'interrogation interactive de la CLI pour expliquer la décision."""
        return self._solver.evaluate(hand, dealer_up)
