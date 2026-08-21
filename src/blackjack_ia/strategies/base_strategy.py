"""
Module ``base_strategy`` — interface commune à tous les agents de décision.

``Strategy`` est le point de branchement entre le moteur de jeu générique
(``game/``, qui ne sait rien de la manière dont une décision est prise) et
les différents agents (``ai/`` pour les deux agents IA, ce module pour deux
références de comparaison). C'est l'illustration directe du **polymorphisme**
enseigné en cours : ``Round`` manipule des ``Strategy`` sans jamais savoir
si, derrière, une décision vient d'une table codée en dur, d'une recherche
arborescente ou d'une politique apprise.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from ..core import Action, Card, Hand


class Strategy(ABC):
    """Classe mère abstraite pour tout agent de décision."""

    #: Nom court (affichage menu / rapports).
    name: str = "Stratégie"
    #: Description longue (affichage détaillé).
    description: str = ""
    #: True pour les deux agents IA du projet (solveur, agent par
    #: renforcement) ; False pour les références de comparaison
    #: (``BasicStrategy``, ``RandomStrategy``) — sert uniquement à
    #: l'affichage (badge « IA » dans la CLI et les rapports), aucune
    #: incidence sur le comportement.
    is_ai: bool = False

    @abstractmethod
    def recommend(self, hand: Hand, dealer_up: Card) -> Action:
        """Recommande l'action à jouer.

        :param hand:       Main du joueur à faire évoluer.
        :param dealer_up:  Carte visible du croupier.
        :return:            L'action choisie par cet agent.
        """

    def __str__(self) -> str:
        return self.name

    def __repr__(self) -> str:
        return f"<{type(self).__name__}>"
