"""
Module ``dealer`` — le croupier (la banque).

Le croupier suit une règle fixe (pas de choix stratégique) : il tire tant
que son total est sous 17, et s'arrête à 17+ (sauf variante « H17 », où il
tire encore sur un 17 « soft »). C'est exactement la règle formalisée dans
``ai/dealer_probs.py`` pour calculer sa distribution de probabilité — cette
classe l'*exécute* pendant une partie réelle, ``dealer_probs`` la *prédit*
à l'avance pour les besoins du solveur.
"""

from __future__ import annotations

from ..core import Action, Card, Hand
from .base_player import BasePlayer


class Dealer(BasePlayer):
    """Le croupier, joueur automatique."""

    def __init__(self, name: str = "Croupier", hit_soft_17: bool = False) -> None:
        super().__init__(name, bankroll=0.0)
        self.hit_soft_17 = hit_soft_17

    @property
    def hand(self) -> Hand:
        """Le croupier n'a toujours qu'une seule main."""
        if not self._hands:
            self._hands.append(Hand())
        return self._hands[0]

    @property
    def up_card(self) -> Card:
        """Carte visible du croupier (la 2e carte ; la 1re est cachée)."""
        cards = self.hand.cards
        if len(cards) < 2:
            raise RuntimeError("Le croupier n'a pas encore sa carte visible")
        return cards[1]

    @property
    def hole_card(self) -> Card:
        """Carte cachée (la première distribuée)."""
        cards = self.hand.cards
        if not cards:
            raise RuntimeError("Le croupier n'a pas encore de carte cachée")
        return cards[0]

    def decide(self, hand: Hand, dealer_up: Card) -> Action:  # noqa: ARG002
        total = hand.total
        if total < 17:
            return Action.HIT
        if total == 17 and hand.is_soft and self.hit_soft_17:
            return Action.HIT
        return Action.STAND
