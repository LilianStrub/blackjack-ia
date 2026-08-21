"""
Module ``game`` — boucle de session et statistiques.

``Game`` enchaîne les manches, surveille le sabot (remélange à la carte de
coupe) et tient les statistiques cumulées. C'est la même classe, quel que
soit l'agent qui pilote le joueur — encore une fois le polymorphisme de
``Strategy``/``BasePlayer`` en action.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import List, Optional

from ..core import Outcome, Rules, Shoe
from ..players import AgentPlayer, Dealer
from .round import Round

logger = logging.getLogger(__name__)


@dataclass
class Statistics:
    """Statistiques cumulées d'une session — ce sont ces chiffres que
    ``ai/evaluation.py`` agrège pour comparer les agents entre eux."""

    rounds_played: int = 0
    hands_played: int = 0
    wins: int = 0
    losses: int = 0
    pushes: int = 0
    blackjacks: int = 0
    surrenders: int = 0
    busts: int = 0
    total_bet: float = 0.0
    total_won: float = 0.0  # net, positif ou négatif

    def record(self, outcome: Outcome, net: float, bet: float) -> None:
        self.hands_played += 1
        self.total_bet += bet
        self.total_won += net
        if outcome is Outcome.BLACKJACK:
            self.blackjacks += 1
            self.wins += 1
        elif outcome is Outcome.WIN:
            self.wins += 1
        elif outcome is Outcome.PUSH:
            self.pushes += 1
        elif outcome is Outcome.SURRENDER:
            self.surrenders += 1
            self.losses += 1
        elif outcome is Outcome.BUST:
            self.busts += 1
            self.losses += 1
        elif outcome is Outcome.LOSS:
            self.losses += 1

    @property
    def win_rate(self) -> float:
        return self.wins / self.hands_played if self.hands_played else 0.0

    @property
    def expected_value(self) -> float:
        """Espérance par unité misée — c'est l'estimateur empirique de l'EV
        que le solveur, lui, calcule exactement (voir ``ai/solver.py``)."""
        return self.total_won / self.total_bet if self.total_bet else 0.0


class Game:
    """Contrôleur d'une session de Blackjack pour un joueur piloté par IA."""

    def __init__(self, rules: Rules, player: AgentPlayer, ui=None,  # noqa: ANN001
                 seed: Optional[int] = None) -> None:
        self.rules = rules
        self.player = player
        self.ui = ui
        self.shoe = Shoe(num_decks=rules.num_decks, penetration=rules.penetration, seed=seed)
        self.shoe.shuffle()
        self.shoe.burn()
        self.dealer = Dealer(hit_soft_17=rules.dealer_hits_soft_17)
        self.stats = Statistics()

    def play_round(self, bet: Optional[float] = None) -> List:
        bet = self.rules.min_bet if bet is None else bet
        if self.shoe.needs_shuffle:
            if self.ui is not None:
                self.ui.on_shuffle()
            self.shoe.shuffle()
            self.shoe.burn()

        rnd = Round(self.rules, self.shoe, self.dealer, self.player, ui=self.ui)
        results = rnd.play(bet)
        self.stats.rounds_played += 1
        for hand, outcome, net in results:
            self.stats.record(outcome, net, hand.bet)
            logger.debug("Manche %d : %s — main %s, net=%.2f",
                         self.stats.rounds_played, outcome.value, hand, net)
        return results
