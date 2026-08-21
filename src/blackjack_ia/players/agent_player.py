"""
Module ``agent_player`` — un joueur dont chaque décision est déléguée à une
:class:`~blackjack_ia.strategies.Strategy` (agent IA ou référence de
comparaison).

Séparation des responsabilités : ``AgentPlayer`` ne sait rien de la manière
dont une décision est prise (recherche, apprentissage, table codée en dur,
hasard) — il ne fait qu'interroger sa ``Strategy`` et exécuter la réponse.
C'est ce qui permet de faire jouer indifféremment le solveur, l'agent par
renforcement ou une référence sur le même moteur de jeu, sans aucune
modification de ``game/``.
"""

from __future__ import annotations

from ..core import Action, Card, Hand
from ..strategies import Strategy
from .base_player import BasePlayer


class AgentPlayer(BasePlayer):
    """Joueur autonome piloté par une ``Strategy``."""

    def __init__(self, name: str, strategy: Strategy, bankroll: float = 1000.0) -> None:
        super().__init__(name, bankroll)
        self.strategy = strategy

    def decide(self, hand: Hand, dealer_up: Card) -> Action:
        return self.strategy.recommend(hand, dealer_up)
