"""Tests du harnais d'évaluation (``evaluation.py``)."""

import unittest

from blackjack_ia.core import Rules
from blackjack_ia.evaluation import compare_agents, run_simulation
from blackjack_ia.strategies import BasicStrategy, RandomStrategy, SolverStrategy


class TestRunSimulation(unittest.TestCase):
    def test_metriques_dans_des_bornes_plausibles(self):
        rules = Rules()
        metrics = run_simulation(BasicStrategy(), rules, hands=1000, seed=1)
        self.assertGreater(metrics.hands_played, 0)
        self.assertTrue(0.0 <= metrics.win_rate <= 1.0)
        self.assertTrue(0.0 <= metrics.push_rate <= 1.0)
        self.assertTrue(0.0 <= metrics.loss_rate <= 1.0)
        self.assertTrue(0.0 <= metrics.bust_rate <= 1.0)
        self.assertIsNone(metrics.agreement_with_solver)

    def test_agreement_calcule_quand_compare_to_fourni(self):
        rules = Rules()
        solver = SolverStrategy(rules)
        metrics = run_simulation(BasicStrategy(), rules, hands=500, seed=2, compare_to=solver)
        self.assertIsNotNone(metrics.agreement_with_solver)
        self.assertTrue(0.0 <= metrics.agreement_with_solver <= 1.0)
        # La stratégie de base publiée doit fortement concorder avec le
        # solveur exact -- sinon quelque chose ne va pas dans l'un des deux.
        self.assertGreater(metrics.agreement_with_solver, 0.85)

    def test_agent_aleatoire_concorde_peu_avec_le_solveur(self):
        rules = Rules()
        solver = SolverStrategy(rules)
        metrics = run_simulation(RandomStrategy(seed=1), rules, hands=500, seed=3, compare_to=solver)
        self.assertLess(metrics.agreement_with_solver, 0.6)

    def test_reproductible_avec_la_meme_graine(self):
        rules = Rules()
        m1 = run_simulation(BasicStrategy(), rules, hands=300, seed=42)
        m2 = run_simulation(BasicStrategy(), rules, hands=300, seed=42)
        self.assertEqual(m1.expected_value, m2.expected_value)
        self.assertEqual(m1.hands_played, m2.hands_played)


class TestCompareAgents(unittest.TestCase):
    def test_renvoie_une_metrique_par_agent(self):
        rules = Rules()
        solver = SolverStrategy(rules)
        strategies = [solver, BasicStrategy(), RandomStrategy(seed=1)]
        results = compare_agents(strategies, rules, hands=300, seed=10, solver=solver)
        self.assertEqual(len(results), 3)

    def test_le_solveur_ne_se_compare_jamais_a_lui_meme(self):
        rules = Rules()
        solver = SolverStrategy(rules)
        results = compare_agents([solver, BasicStrategy()], rules, hands=300, seed=10, solver=solver)
        solver_metrics = results[0]
        self.assertIsNone(solver_metrics.agreement_with_solver)

    def test_le_solveur_gagne_mieux_que_laleatoire(self):
        rules = Rules()
        solver = SolverStrategy(rules)
        results = compare_agents([solver, RandomStrategy(seed=1)], rules, hands=4000, seed=11, solver=solver)
        solver_ev, random_ev = results[0].expected_value, results[1].expected_value
        self.assertGreater(solver_ev, random_ev)


if __name__ == "__main__":
    unittest.main()
