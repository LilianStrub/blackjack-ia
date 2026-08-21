"""
Tests de l'agent par renforcement (``ai.rl_agent.QLearningAgent``).

Un entraînement complet (des millions d'épisodes) serait trop lent pour une
suite de tests exécutée à chaque commit : ces tests utilisent quelques
milliers d'épisodes, suffisant pour vérifier le *comportement* de
l'algorithme (reproductibilité, progression de l'apprentissage,
persistance) sans viser la convergence complète (voir
``scripts/train_rl.py`` et ``data/q_table.json`` pour un entraînement
représentatif, et README « Métriques » pour les résultats à convergence).
"""

import json
import tempfile
import unittest
from pathlib import Path

from blackjack_ia.ai.rl_agent import QLearningAgent
from blackjack_ia.core import Action, Card, Hand, Rank, Rules, Suit


def _hand(*ranks) -> Hand:
    h = Hand()
    for r in ranks:
        h.add_card(Card(r, Suit.SPADES))
    return h


class TestTrainingBehaviour(unittest.TestCase):
    def test_reproductible_avec_la_meme_graine(self):
        rules = Rules()
        a1 = QLearningAgent(rules, seed=7)
        a1.train(4000, checkpoint_every=1000)
        a2 = QLearningAgent(rules, seed=7)
        a2.train(4000, checkpoint_every=1000)
        self.assertEqual(a1.curve.average_reward, a2.curve.average_reward)

    def test_apprentissage_ameliore_la_recompense_moyenne(self):
        """La récompense moyenne de la dernière fenêtre d'entraînement doit
        être meilleure (moins négative) que celle de la première --
        signature d'un agent qui apprend réellement, pas d'une politique
        figée."""
        agent = QLearningAgent(Rules(), seed=1)
        agent.train(60_000, epsilon_start=1.0, epsilon_end=0.05,
                    epsilon_decay_episodes=50_000, checkpoint_every=5000)
        first_window = agent.curve.average_reward[0]
        last_window = agent.curve.average_reward[-1]
        self.assertGreater(last_window, first_window)

    def test_couvre_un_espace_detats_raisonnable(self):
        agent = QLearningAgent(Rules(), seed=3)
        agent.train(20_000, checkpoint_every=5000)
        # Totaux 4..21 x soft (2) x carte croupier (2..11, 10 valeurs) :
        # quelques centaines d'états au maximum, jamais des dizaines de
        # milliers (sinon l'espace d'états n'est pas celui documenté).
        self.assertGreater(agent.known_states, 20)
        self.assertLess(agent.known_states, 500)


class TestRecommendation(unittest.TestCase):
    def test_delegue_le_split_au_solveur(self):
        agent = QLearningAgent(Rules(surrender_allowed=True), seed=1)
        agent.train(3000, checkpoint_every=1000)  # Q-table quasi vide, sans importance ici.
        # 8,8 contre un 6 : le solveur recommande toujours SPLIT.
        action = agent.recommend(_hand(Rank.EIGHT, Rank.EIGHT), Card(Rank.SIX, Suit.HEARTS))
        self.assertEqual(action, Action.SPLIT)

    def test_etat_jamais_rencontre_retombe_sur_le_solveur(self):
        agent = QLearningAgent(Rules(), seed=1)  # non entraîné : Q-table vide.
        action = agent.recommend(_hand(Rank.TEN, Rank.SEVEN), Card(Rank.TEN, Suit.HEARTS))
        self.assertEqual(action, Action.STAND)  # hard 17 : sans appel, seul le repli solveur répond juste.

    def test_action_toujours_valide(self):
        agent = QLearningAgent(Rules(), seed=1)
        agent.train(20_000, checkpoint_every=5000)
        for _ in range(50):
            hand = _hand(Rank.NINE, Rank.SEVEN)
            action = agent.recommend(hand, Card(Rank.SIX, Suit.HEARTS))
            self.assertIn(action, (Action.HIT, Action.STAND, Action.DOUBLE))


class TestPersistence(unittest.TestCase):
    def test_sauvegarde_et_rechargement(self):
        rules = Rules()
        agent = QLearningAgent(rules, seed=5)
        agent.train(10_000, checkpoint_every=2000)

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "q_table.json"
            agent.save(path)
            self.assertTrue(path.exists())

            payload = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(payload["trained_episodes"], 10_000)
            self.assertIn("q_table", payload)

            reloaded = QLearningAgent.load(path, rules, seed=999)
            self.assertEqual(reloaded.trained_episodes, agent.trained_episodes)
            self.assertEqual(reloaded.known_states, agent.known_states)

            # Même Q-table -> mêmes recommandations sur un échantillon d'états.
            sample_hands = [
                (_hand(Rank.TEN, Rank.FIVE), Card(Rank.TEN, Suit.CLUBS)),
                (_hand(Rank.NINE, Rank.NINE), Card(Rank.SIX, Suit.CLUBS)),
                (_hand(Rank.TEN, Rank.TWO), Card(Rank.TWO, Suit.CLUBS)),
                (_hand(Rank.ACE, Rank.NINE), Card(Rank.NINE, Suit.CLUBS)),
            ]
            for h, up in sample_hands:
                self.assertEqual(
                    agent.recommend(h, up), reloaded.recommend(h, up),
                    msg=f"désaccord après rechargement pour total={h.total}",
                )


if __name__ == "__main__":
    unittest.main()
