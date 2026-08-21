"""
Paquet ``ai`` — le cœur du projet : deux agents IA jouant au Blackjack par
deux voies radicalement différentes. Ce paquet ne dépend que de ``core``
(cartes, main, règles) — ni du moteur de jeu (``game/``), ni des joueurs
(``players/``) : il reste ainsi autonome et testable isolément. L'outillage
de comparaison en jeu réel (qui, lui, a besoin du moteur complet) vit à la
racine du paquet, dans ``blackjack_ia.evaluation``.

- :mod:`.mdp`            — modèle de transition partagé (sabot infini).
- :mod:`.dealer_probs`   — distribution exacte du total final du croupier.
- :mod:`.solver`         — agent n°1 : recherche exacte (expectiminimax mémoïsé).
- :mod:`.rl_agent`       — agent n°2 : apprentissage par renforcement (Q-learning).
"""

from .dealer_probs import dealer_distribution_from_upcard
from .rl_agent import QLearningAgent
from .solver import Decision, ExpectiminimaxSolver

__all__ = [
    "ExpectiminimaxSolver",
    "Decision",
    "QLearningAgent",
    "dealer_distribution_from_upcard",
]
