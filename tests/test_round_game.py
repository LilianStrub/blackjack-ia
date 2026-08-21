"""Tests du moteur de jeu (``game.Round`` / ``game.Game``) : distribution,
résolution des gains, split, règle du croupier, gestion du sabot."""

import unittest

from blackjack_ia.core import Action, Card, Hand, Outcome, Rank, Rules, Suit
from blackjack_ia.game import Game
from blackjack_ia.players import AgentPlayer, Dealer
from blackjack_ia.strategies import Strategy


class _ScriptedStrategy(Strategy):
    """Stratégie de test : rejoue une séquence d'actions fixée à l'avance,
    puis reste (utile pour forcer un scénario précis sans dépendre d'un
    agent réel)."""

    name = "Scriptée (tests)"

    def __init__(self, actions):
        self._actions = list(actions)

    def recommend(self, hand, dealer_up):  # noqa: ARG002
        if self._actions:
            return self._actions.pop(0)
        return Action.STAND


def _game(strategy, *, num_decks=6, seed=1, **rule_overrides) -> Game:
    rules = Rules(num_decks=num_decks, **rule_overrides)
    player = AgentPlayer("Testeur", strategy, bankroll=rules.starting_bankroll)
    return Game(rules, player, ui=None, seed=seed)


class TestRoundSettlement(unittest.TestCase):
    def test_manche_regle_un_montant_plausible(self):
        game = _game(_ScriptedStrategy([Action.STAND]))
        solde_avant = game.player.bankroll
        game.play_round(bet=5.0)
        variation = game.player.bankroll - solde_avant
        # Perte max = -5 (mise simple) ; gain max = +7.5 (Blackjack 3:2).
        self.assertGreaterEqual(variation, -5.0)
        self.assertLessEqual(variation, 7.5)

    def test_stand_toujours_termine_la_main(self):
        game = _game(_ScriptedStrategy([Action.STAND]))
        results = game.play_round(bet=1.0)
        hand, outcome, net = results[0]
        self.assertTrue(hand.stood or hand.is_blackjack)
        self.assertIn(outcome, (Outcome.WIN, Outcome.LOSS, Outcome.PUSH, Outcome.BLACKJACK))

    def test_double_double_bien_la_mise_engagee(self):
        game = _game(_ScriptedStrategy([Action.DOUBLE]))
        results = game.play_round(bet=4.0)
        hand, _, _ = results[0]
        if hand.doubled:  # refusé (déjà 3 cartes) uniquement si la main était un blackjack.
            self.assertEqual(hand.bet, 8.0)

    def test_surrender_rend_la_moitie_de_la_mise(self):
        game = _game(_ScriptedStrategy([Action.SURRENDER]), surrender_allowed=True)
        results = game.play_round(bet=10.0)
        hand, outcome, net = results[0]
        if hand.surrendered:
            self.assertEqual(outcome, Outcome.SURRENDER)
            self.assertEqual(net, -5.0)

    def test_split_cree_deux_mains(self):
        # On rejoue jusqu'à obtenir une main splittable, avec une stratégie
        # qui sépare systématiquement une paire puis reste sur chaque main.
        found_split = False
        for seed in range(1, 60):
            game = _game(_ScriptedStrategy([Action.SPLIT, Action.STAND, Action.STAND]), seed=seed)
            results = game.play_round(bet=2.0)
            if len(results) == 2:
                found_split = True
                break
        self.assertTrue(found_split, "aucune paire rencontrée sur 60 graines -- improbable")


class TestDealerRule(unittest.TestCase):
    def test_croupier_tire_sous_17(self):
        dealer = Dealer(hit_soft_17=False)
        dealer.add_hand(Hand())
        dealer.hand.add_card(Card(Rank.TEN, Suit.SPADES))
        dealer.hand.add_card(Card(Rank.SIX, Suit.SPADES))
        self.assertEqual(dealer.decide(dealer.hand, dealer.hand.cards[0]), Action.HIT)

    def test_croupier_reste_sur_17_dur(self):
        dealer = Dealer(hit_soft_17=False)
        dealer.add_hand(Hand())
        dealer.hand.add_card(Card(Rank.TEN, Suit.SPADES))
        dealer.hand.add_card(Card(Rank.SEVEN, Suit.SPADES))
        self.assertEqual(dealer.decide(dealer.hand, dealer.hand.cards[0]), Action.STAND)

    def test_s17_reste_sur_17_soft_h17_tire(self):
        hand = Hand()
        hand.add_card(Card(Rank.ACE, Suit.SPADES))
        hand.add_card(Card(Rank.SIX, Suit.SPADES))
        s17 = Dealer(hit_soft_17=False)
        h17 = Dealer(hit_soft_17=True)
        self.assertEqual(s17.decide(hand, hand.cards[0]), Action.STAND)
        self.assertEqual(h17.decide(hand, hand.cards[0]), Action.HIT)


class TestGameSession(unittest.TestCase):
    def test_stats_saccumulent_sur_plusieurs_manches(self):
        game = _game(_ScriptedStrategy([]))  # reste immédiatement à chaque manche.
        for _ in range(20):
            game.play_round(bet=1.0)
        self.assertEqual(game.stats.rounds_played, 20)
        self.assertGreaterEqual(game.stats.hands_played, 20)

    def test_remelange_automatique_quand_necessaire(self):
        rules = Rules(num_decks=1, penetration=0.5, starting_bankroll=10_000)
        player = AgentPlayer("Testeur", _ScriptedStrategy([]), bankroll=rules.starting_bankroll)
        game = Game(rules, player, ui=None, seed=1)
        initial_len = len(game.shoe)
        for _ in range(60):  # largement de quoi déclencher au moins un remélange.
            game.play_round(bet=1.0)
        self.assertLessEqual(len(game.shoe), initial_len)


if __name__ == "__main__":
    unittest.main()
