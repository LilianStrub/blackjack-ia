"""
Tests du solveur (``ai.solver.ExpectiminimaxSolver``).

Le solveur ne lit aucune table : ces tests vérifient qu'il *retrouve*, par
recherche exacte, des décisions canoniques de la stratégie de base publiée
(même principe que ``tests/test_strategies.py`` du projet NFP01 dont
certains de ces cas sont repris — mais ici, on teste un algorithme de
recherche, pas une lecture de table).

Ces cas ont d'ailleurs servi à débusquer un vrai bug pendant le
développement : le solveur recommandait initialement d'ABANDONNER un 17 dur
contre un As (!), et de séparer une paire de 8 était moins bon qu'abandonner
contre un 10 — deux verdicts absurdes. La cause : le calcul de la
distribution du croupier ne conditionnait pas sur l'absence de Blackjack
croupier, alors qu'au moment où le joueur doit décider, on *sait déjà* que
le croupier n'a pas Blackjack (sinon la manche se serait arrêtée avant, voir
``game.Round``). Corrigé dans ``ai/dealer_probs.dealer_distribution_from_upcard``
(voir sa docstring et ``tests/test_dealer_probs.py::test_conditionnalite_pas_de_blackjack_croupier``).
Les cas ci-dessous, dont ``17 dur contre As`` et ``16 dur contre As``,
servent de non-régression contre ce bug précis.
"""

import unittest

from blackjack_ia.core import Action, Card, Hand, Rank, Rules, Suit
from blackjack_ia.ai.solver import ExpectiminimaxSolver


def _hand(*ranks) -> Hand:
    h = Hand()
    for r in ranks:
        h.add_card(Card(r, Suit.SPADES))
    return h


class TestSolverCanonicalSpots(unittest.TestCase):
    def setUp(self):
        self.solver = ExpectiminimaxSolver(
            Rules(dealer_hits_soft_17=False, double_after_split=True, surrender_allowed=True)
        )

    def test_hard_16_contre_10_abandon(self):
        decision = self.solver.evaluate(_hand(Rank.TEN, Rank.SIX), Card(Rank.TEN, Suit.HEARTS))
        self.assertEqual(decision.action, Action.SURRENDER)

    def test_hard_17_reste(self):
        decision = self.solver.evaluate(_hand(Rank.TEN, Rank.SEVEN), Card(Rank.TEN, Suit.HEARTS))
        self.assertEqual(decision.action, Action.STAND)

    def test_hard_17_reste_meme_contre_as(self):
        # Non-régression du bug de conditionnalité (voir docstring du module).
        decision = self.solver.evaluate(_hand(Rank.TEN, Rank.SEVEN), Card(Rank.ACE, Suit.HEARTS))
        self.assertEqual(decision.action, Action.STAND)

    def test_hard_16_contre_as_abandon(self):
        decision = self.solver.evaluate(_hand(Rank.TEN, Rank.SIX), Card(Rank.ACE, Suit.HEARTS))
        self.assertEqual(decision.action, Action.SURRENDER)

    def test_soft_18_contre_6_double(self):
        decision = self.solver.evaluate(_hand(Rank.ACE, Rank.SEVEN), Card(Rank.SIX, Suit.HEARTS))
        self.assertEqual(decision.action, Action.DOUBLE)

    def test_soft_18_contre_9_tire(self):
        decision = self.solver.evaluate(_hand(Rank.ACE, Rank.SEVEN), Card(Rank.NINE, Suit.HEARTS))
        self.assertEqual(decision.action, Action.HIT)

    def test_5_5_contre_6_double_jamais_split(self):
        decision = self.solver.evaluate(_hand(Rank.FIVE, Rank.FIVE), Card(Rank.SIX, Suit.HEARTS))
        self.assertEqual(decision.action, Action.DOUBLE)

    def test_paire_das_contre_petite_carte_split(self):
        decision = self.solver.evaluate(_hand(Rank.EIGHT, Rank.EIGHT), Card(Rank.SIX, Suit.HEARTS))
        self.assertEqual(decision.action, Action.SPLIT)

    def test_8_8_contre_10_split_quand_meme(self):
        # Non-régression : avant la correction de conditionnalité, le
        # solveur préférait (à tort) ABANDONNER une paire de 8 contre 10.
        decision = self.solver.evaluate(_hand(Rank.EIGHT, Rank.EIGHT), Card(Rank.TEN, Suit.HEARTS))
        self.assertEqual(decision.action, Action.SPLIT)

    def test_hard_11_contre_10_double(self):
        decision = self.solver.evaluate(_hand(Rank.SIX, Rank.FIVE), Card(Rank.TEN, Suit.HEARTS))
        self.assertEqual(decision.action, Action.DOUBLE)

    def test_hard_11_contre_as_ne_double_pas(self):
        decision = self.solver.evaluate(_hand(Rank.SIX, Rank.FIVE), Card(Rank.ACE, Suit.HEARTS))
        self.assertEqual(decision.action, Action.HIT)


class TestSolverInternalConsistency(unittest.TestCase):
    """Propriétés que toute décision du solveur doit vérifier, quelle que
    soit la main -- utile pour détecter une régression sans énumérer tous
    les cas possibles."""

    def setUp(self):
        self.solver = ExpectiminimaxSolver(Rules())

    def test_action_recommandee_est_bien_celle_de_ev_maximale(self):
        decision = self.solver.evaluate(_hand(Rank.NINE, Rank.SIX), Card(Rank.SEVEN, Suit.HEARTS))
        self.assertEqual(decision.action, max(decision.expected_values, key=decision.expected_values.get))

    def test_pas_doption_double_apres_trois_cartes(self):
        h = _hand(Rank.TWO, Rank.THREE, Rank.FOUR)  # 9, trois cartes.
        decision = self.solver.evaluate(h, Card(Rank.SIX, Suit.HEARTS))
        self.assertNotIn(Action.DOUBLE, decision.expected_values)

    def test_pas_doption_split_sans_paire(self):
        decision = self.solver.evaluate(_hand(Rank.NINE, Rank.SEVEN), Card(Rank.SIX, Suit.HEARTS))
        self.assertNotIn(Action.SPLIT, decision.expected_values)

    def test_deterministe(self):
        h1 = _hand(Rank.TEN, Rank.SIX)
        h2 = _hand(Rank.TEN, Rank.SIX)
        d1 = self.solver.evaluate(h1, Card(Rank.NINE, Suit.HEARTS))
        d2 = self.solver.evaluate(h2, Card(Rank.NINE, Suit.HEARTS))
        self.assertEqual(d1.expected_values, d2.expected_values)

    def test_recommend_delegue_a_evaluate(self):
        h = _hand(Rank.TEN, Rank.SIX)
        up = Card(Rank.NINE, Suit.HEARTS)
        self.assertEqual(self.solver.recommend(h, up), self.solver.evaluate(h, up).action)


if __name__ == "__main__":
    unittest.main()
