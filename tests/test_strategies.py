"""Tests des adaptateurs ``strategies/`` : BasicStrategy (référence reprise
du projet NFP01), RandomStrategy, et le branchement des deux agents IA."""

import unittest

from blackjack_ia.core import Action, Card, Hand, Rank, Rules, Suit
from blackjack_ia.strategies import (
    BasicStrategy,
    RandomStrategy,
    ReinforcementStrategy,
    SolverStrategy,
)
from blackjack_ia.ai.rl_agent import QLearningAgent


def _hand(*ranks) -> Hand:
    h = Hand()
    for r in ranks:
        h.add_card(Card(r, Suit.SPADES))
    return h


class TestBasicStrategy(unittest.TestCase):
    def setUp(self):
        self.s = BasicStrategy()

    def test_paire_as_toujours_split(self):
        h = _hand(Rank.ACE, Rank.ACE)
        for up in (Rank.TWO, Rank.SIX, Rank.TEN, Rank.ACE):
            self.assertEqual(self.s.recommend(h, Card(up, Suit.SPADES)), Action.SPLIT)

    def test_hard_16_contre_10_abandon(self):
        h = _hand(Rank.TEN, Rank.SIX)
        self.assertEqual(self.s.recommend(h, Card(Rank.TEN, Suit.SPADES)), Action.SURRENDER)

    def test_soft_18_contre_6_double(self):
        h = _hand(Rank.ACE, Rank.SEVEN)
        self.assertEqual(self.s.recommend(h, Card(Rank.SIX, Suit.SPADES)), Action.DOUBLE)

    def test_hard_17_stand(self):
        h = _hand(Rank.TEN, Rank.SEVEN)
        self.assertEqual(self.s.recommend(h, Card(Rank.ACE, Suit.SPADES)), Action.STAND)

    def test_is_ai_false(self):
        self.assertFalse(self.s.is_ai)


class TestRandomStrategy(unittest.TestCase):
    def test_ne_recommande_que_des_actions_valides(self):
        s = RandomStrategy(seed=1)
        h = _hand(Rank.EIGHT, Rank.EIGHT)  # paire : double, split, surrender tous valides.
        up = Card(Rank.SIX, Suit.SPADES)
        seen = set()
        for _ in range(200):
            action = s.recommend(h, up)
            self.assertIn(action, (Action.HIT, Action.STAND, Action.DOUBLE, Action.SPLIT, Action.SURRENDER))
            seen.add(action)
        self.assertGreater(len(seen), 1, "200 tirages devraient varier")

    def test_pas_de_split_hors_paire(self):
        s = RandomStrategy(seed=2)
        h = _hand(Rank.NINE, Rank.SEVEN)
        up = Card(Rank.SIX, Suit.SPADES)
        for _ in range(100):
            self.assertNotEqual(s.recommend(h, up), Action.SPLIT)


class TestAIStrategyAdapters(unittest.TestCase):
    def test_solver_strategy_is_ai_et_recommande(self):
        rules = Rules()
        s = SolverStrategy(rules)
        self.assertTrue(s.is_ai)
        h = _hand(Rank.TEN, Rank.SEVEN)
        self.assertEqual(s.recommend(h, Card(Rank.TEN, Suit.SPADES)), Action.STAND)

    def test_solver_strategy_explain_expose_les_ev(self):
        rules = Rules()
        s = SolverStrategy(rules)
        h = _hand(Rank.TEN, Rank.SIX)
        decision = s.explain(h, Card(Rank.TEN, Suit.SPADES))
        self.assertIn(Action.STAND, decision.expected_values)
        self.assertIn(Action.HIT, decision.expected_values)

    def test_reinforcement_strategy_is_ai_et_delegue(self):
        rules = Rules()
        agent = QLearningAgent(rules, seed=1)
        agent.train(5000, checkpoint_every=1000)
        s = ReinforcementStrategy(agent)
        self.assertTrue(s.is_ai)
        self.assertEqual(s.trained_episodes, 5000)
        action = s.recommend(_hand(Rank.EIGHT, Rank.EIGHT), Card(Rank.SIX, Suit.SPADES))
        self.assertEqual(action, Action.SPLIT)  # délégué au solveur.


if __name__ == "__main__":
    unittest.main()
