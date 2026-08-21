"""Adapte :class:`~blackjack_ia.ai.rl_agent.QLearningAgent` à l'interface
:class:`~.base_strategy.Strategy` attendue par le moteur de jeu (``game/``).
"""

from __future__ import annotations

from pathlib import Path

from ..ai.rl_agent import QLearningAgent
from ..core import Action, Card, Hand, Rules
from .base_strategy import Strategy


class ReinforcementStrategy(Strategy):
    """Agent IA n°2 : apprentissage par renforcement (voir ``ai/rl_agent.py``).

    Peut être construit à partir d'un agent déjà entraîné en mémoire, ou en
    rechargeant une Q-table sauvegardée sur disque par
    ``scripts/train_rl.py`` (voir :meth:`from_file`).
    """

    name = "Agent par renforcement (Q-learning)"
    description = QLearningAgent.description
    is_ai = True

    def __init__(self, agent: QLearningAgent) -> None:
        self._agent = agent

    @classmethod
    def from_file(cls, path: Path, rules: Rules, seed: int = 42) -> "ReinforcementStrategy":
        return cls(QLearningAgent.load(path, rules, seed=seed))

    @property
    def trained_episodes(self) -> int:
        return self._agent.trained_episodes

    def recommend(self, hand: Hand, dealer_up: Card) -> Action:
        return self._agent.recommend(hand, dealer_up)
