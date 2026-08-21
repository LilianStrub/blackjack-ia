"""
Paquet ``strategies`` — adapte les agents (IA ou non) à l'interface attendue
par le moteur de jeu. ``STRATEGIES`` est le registre central : ajouter une
entrée ici suffit à exposer un nouvel agent dans la CLI et l'évaluation,
sans toucher au moteur de jeu (``game/``) ni aux agents eux-mêmes (``ai/``).
"""

from ..core import Rules
from .base_strategy import Strategy
from .basic_strategy import BasicStrategy
from .random_strategy import RandomStrategy
from .reinforcement_strategy import ReinforcementStrategy
from .solver_strategy import SolverStrategy

__all__ = [
    "Strategy",
    "BasicStrategy",
    "RandomStrategy",
    "SolverStrategy",
    "ReinforcementStrategy",
    "STRATEGIES",
    "reference_strategies",
]


def reference_strategies(rules: Rules) -> dict:
    """Les agents utilisables immédiatement (sans entraînement préalable) :
    solveur + deux références de comparaison. L'agent par renforcement est
    volontairement absent de ce registre — il ne peut être instancié
    qu'après (ou en rechargeant) un entraînement, voir
    ``ReinforcementStrategy.from_file`` et ``scripts/train_rl.py``."""
    return {
        "solveur": SolverStrategy(rules),
        "base": BasicStrategy(),
        "aleatoire": RandomStrategy(seed=None),
    }
