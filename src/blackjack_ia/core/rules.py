"""
Module ``rules`` — règles paramétrables de la table.

Placé dans ``core`` (et non ``game``) à dessein : c'est une simple structure
de configuration sans comportement, dont dépendent aussi bien le moteur de
jeu (``game/``) que les agents IA (``ai/``, qui doivent connaître par
exemple si le croupier tire sur 17 « soft » pour calculer une espérance
correcte). La faire dépendre de ``game`` aurait créé un import circulaire
(``game`` dépend des stratégies, qui dépendent des agents IA, qui auraient
dépendu de ``game``) ; la placer dans ``core``, qui ne dépend de rien
d'autre dans le projet, coupe le cycle à la racine.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Rules:
    """Configuration d'une table de Blackjack."""

    num_decks: int = 6
    penetration: float = 0.75
    blackjack_payout: float = 1.5
    dealer_hits_soft_17: bool = False
    """True si le croupier tire sur 17 « soft » (« H17 »), False = S17."""

    double_after_split: bool = True
    surrender_allowed: bool = True
    resplit_aces: bool = False
    max_splits: int = 3
    min_bet: float = 1.0
    max_bet: float = 500.0
    starting_bankroll: float = 1000.0

    def __post_init__(self) -> None:
        if self.num_decks < 1:
            raise ValueError("num_decks doit être >= 1")
        if not 0.1 <= self.penetration <= 1.0:
            raise ValueError("penetration doit être dans ]0.1 ; 1.0]")
        if self.blackjack_payout <= 0:
            raise ValueError("blackjack_payout doit être > 0")
        if self.min_bet <= 0 or self.max_bet < self.min_bet:
            raise ValueError("min_bet et max_bet incohérents")
