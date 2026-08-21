"""
Module ``round`` — orchestration d'une manche complète.

Sépare la *logique d'une donne* (distribution, tour du joueur, tour du
croupier, paiement) du *contrôleur de session* (``game.py``, qui enchaîne
les manches et gère le sabot). Le moteur ne sait jamais si le joueur est
piloté par le solveur, l'agent par renforcement ou une référence de
comparaison : il ne connaît que l'interface ``BasePlayer.decide()``
(polymorphisme — voir ``players/``).

Portée volontairement réduite par rapport au projet NFP01 dont ce moteur est
adapté (voir README § Provenance) : un seul modèle de carte cachée (« peek »
à l'américaine, le plus répandu), pas d'assurance, pas de comptage de
cartes. Ces règles ne sont pas au cœur de ce projet — sa contribution porte
sur la *prise de décision* (solveur + agent par renforcement), pas sur les
variantes de règles de table. Voir README « Limites et pistes d'amélioration ».
"""

from __future__ import annotations

import logging
from typing import List, Optional, Tuple

from ..core import Action, Card, Hand, Outcome, Rules, Shoe
from ..players import Dealer

logger = logging.getLogger(__name__)


class Round:
    """Une manche : de la donne au paiement."""

    def __init__(self, rules: Rules, shoe: Shoe, dealer: Dealer,
                 player, ui: "Optional[object]" = None) -> None:  # noqa: ANN001
        self.rules = rules
        self.shoe = shoe
        self.dealer = dealer
        self.player = player
        self.ui = ui  # peut être None (mode silencieux — évaluation en masse).

    # ------------------------------------------------------------------ #
    def _deal_card(self, hand: Hand) -> Card:
        card = self.shoe.draw()
        hand.add_card(card)
        return card

    # ------------------------------------------------------------------ #
    def play(self, bet: float) -> List[Tuple[Hand, Outcome, float]]:
        """Joue une manche complète et renvoie la liste (main, issue, gain net)."""
        bet = max(self.rules.min_bet, min(bet, self.rules.max_bet))
        if bet > self.player.bankroll:
            raise ValueError("Mise supérieure au solde du joueur")
        self.player.debit(bet)

        self.player.reset_hands()
        self.dealer.reset_hands()
        initial_hand = Hand(bet=bet)
        self.player.add_hand(initial_hand)
        self.dealer.add_hand(Hand())

        # Distribution : trou (caché), joueur, visible croupier, joueur.
        self._deal_card(self.dealer.hand)
        self._deal_card(initial_hand)
        self._deal_card(self.dealer.hand)
        self._deal_card(initial_hand)
        if self.ui is not None:
            self.ui.on_deal(self.player, self.dealer)

        player_bj = initial_hand.is_blackjack
        dealer_bj = self.dealer.hand.is_blackjack

        if dealer_bj:
            if self.ui is not None:
                self.ui.on_dealer_blackjack(self.dealer)
            return self._settle(player_blackjack=player_bj, dealer_blackjack=True)

        if not player_bj:
            self._play_player_hands()
        elif self.ui is not None:
            self.ui.on_player_blackjack(self.player, initial_hand)

        if not player_bj:
            self._play_dealer()
        return self._settle(player_blackjack=player_bj, dealer_blackjack=False)

    # ------------------------------------------------------------------ #
    def _can_double(self, hand: Hand) -> bool:
        return hand.can_double

    def _play_player_hands(self) -> None:
        """Joue toutes les mains du joueur (gère les splits dynamiquement :
        ``add_hand`` peut allonger la liste pendant l'itération, d'où
        l'itération par index plutôt que par ``for hand in hands``)."""
        i = 0
        while i < len(self.player.hands):
            self._play_one_hand(self.player.hands[i], hand_index=i)
            i += 1

    def _play_one_hand(self, hand: Hand, hand_index: int = 0) -> None:
        while not hand.is_done:
            action = self.player.decide(hand, self.dealer.up_card)
            self._apply_action(hand, action)
            if self.ui is not None:
                self.ui.on_action(self.player, hand, action, hand_index)

    def _apply_action(self, hand: Hand, action: Action) -> None:
        if action is Action.HIT:
            self._deal_card(hand)
            return
        if action is Action.STAND:
            hand.stand()
            return
        if action is Action.DOUBLE:
            if not self._can_double(hand):
                self._deal_card(hand)  # sécurité : évite tout blocage.
                hand.stand()
                return
            self.player.debit(hand.bet)
            hand.double()
            self._deal_card(hand)
            return
        if action is Action.SURRENDER:
            if not hand.can_surrender or not self.rules.surrender_allowed:
                self._deal_card(hand)
                return
            hand.surrender()
            return
        if action is Action.SPLIT:
            if not self._split(hand):
                self._deal_card(hand)  # split refusé : on tire pour ne pas boucler.
            return

    def _split(self, hand: Hand) -> bool:
        if not hand.can_split:
            return False
        if len(self.player.hands) > self.rules.max_splits:
            return False
        if hand.cards[0].is_ace and not self.rules.resplit_aces and any(
            (h is not hand) and h.cards and h.cards[0].is_ace
            for h in self.player.hands
        ):
            return False

        second_card = hand.remove_last_card()
        new_hand = Hand(bet=hand.bet)
        new_hand.from_split = True
        hand.from_split = True
        new_hand.add_card(second_card)
        self.player.debit(hand.bet)
        self.player.add_hand(new_hand)

        self._deal_card(hand)
        self._deal_card(new_hand)

        # Règle classique : une seule carte par As splitté.
        if hand.cards[0].is_ace:
            hand.stand()
            new_hand.stand()
        return True

    def _play_dealer(self) -> None:
        live_hands = [h for h in self.player.hands if not h.is_bust and not h.surrendered]
        if not live_hands:
            return
        if self.ui is not None:
            self.ui.on_dealer_turn(self.dealer)
        while True:
            action = self.dealer.decide(self.dealer.hand, self.dealer.up_card)
            if action is Action.STAND:
                break
            self._deal_card(self.dealer.hand)
            if self.ui is not None:
                self.ui.on_dealer_draw(self.dealer)
            if self.dealer.hand.is_bust:
                break

    # ------------------------------------------------------------------ #
    def _settle(self, player_blackjack: bool = False,
                dealer_blackjack: bool = False) -> List[Tuple[Hand, Outcome, float]]:
        results: List[Tuple[Hand, Outcome, float]] = []
        dealer_total = self.dealer.hand.total
        dealer_bust = self.dealer.hand.is_bust

        for hand in self.player.hands:
            outcome, payout = self._resolve_hand(
                hand, dealer_total, dealer_bust,
                player_blackjack=player_blackjack, dealer_blackjack=dealer_blackjack,
            )
            if payout > 0:
                self.player.credit(payout)
            results.append((hand, outcome, payout - hand.bet))
        if self.ui is not None:
            self.ui.on_result(self.player, self.dealer, results)
        return results

    def _resolve_hand(self, hand: Hand, dealer_total: int, dealer_bust: bool,
                       *, player_blackjack: bool, dealer_blackjack: bool
                       ) -> Tuple[Outcome, float]:
        bet = hand.bet  # déjà doublée si double.

        if player_blackjack and dealer_blackjack:
            return Outcome.PUSH, bet
        if player_blackjack:
            return Outcome.BLACKJACK, bet + bet * self.rules.blackjack_payout
        if dealer_blackjack:
            return Outcome.LOSS, 0.0
        if hand.surrendered:
            return Outcome.SURRENDER, bet / 2
        if hand.is_bust:
            return Outcome.BUST, 0.0
        if dealer_bust:
            return Outcome.WIN, bet * 2

        total = hand.total
        if total > dealer_total:
            return Outcome.WIN, bet * 2
        if total == dealer_total:
            return Outcome.PUSH, bet
        return Outcome.LOSS, 0.0
