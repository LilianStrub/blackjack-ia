"""Tests de la distribution exacte du total final du croupier."""

import random
import unittest

from blackjack_ia.ai.dealer_probs import dealer_distribution_from_upcard
from blackjack_ia.ai.mdp import CARD_PROBS, add_card_value


def _sample_card(rng: random.Random) -> int:
    r = rng.random()
    cumulative = 0.0
    for value, p in CARD_PROBS:
        cumulative += p
        if r <= cumulative:
            return value
    return CARD_PROBS[-1][0]


class TestDealerDistribution(unittest.TestCase):
    def test_somme_a_un_pour_toutes_les_cartes_visibles(self):
        for up in range(2, 12):
            for hit_soft_17 in (True, False):
                dist = dealer_distribution_from_upcard(up, hit_soft_17)
                self.assertAlmostEqual(sum(dist.values()), 1.0, places=9,
                                        msg=f"up={up} hit_soft_17={hit_soft_17}")

    def test_valeurs_atteignables_seulement(self):
        dist = dealer_distribution_from_upcard(10, False)
        for outcome in dist:
            self.assertIn(outcome, (17, 18, 19, 20, 21, "bust"))

    def test_18_montre_est_terminal(self):
        # Un croupier qui montre déjà 18+ (impossible en vrai avec 1 carte,
        # mais teste la fonction interne) s'arrête sans tirer.
        from blackjack_ia.ai.dealer_probs import dealer_final_distribution
        dist = dealer_final_distribution(18, False, hit_soft_17=False)
        self.assertEqual(dist, {18: 1.0})

    def test_17_dur_est_terminal_meme_en_h17(self):
        from blackjack_ia.ai.dealer_probs import dealer_final_distribution
        dist = dealer_final_distribution(17, False, hit_soft_17=True)
        self.assertEqual(dist, {17: 1.0})

    def test_17_soft_tire_en_h17_mais_pas_en_s17(self):
        from blackjack_ia.ai.dealer_probs import dealer_final_distribution
        dist_s17 = dealer_final_distribution(17, True, hit_soft_17=False)
        self.assertEqual(dist_s17, {17: 1.0})
        dist_h17 = dealer_final_distribution(17, True, hit_soft_17=True)
        self.assertNotEqual(dist_h17, {17: 1.0})
        self.assertAlmostEqual(sum(dist_h17.values()), 1.0, places=9)

    def test_croupier_montre_petite_carte_buste_plus_souvent(self):
        # Fait bien connu du Blackjack : plus la carte visible est petite,
        # plus le croupier a de chances de brûler (il doit tirer plus loin).
        bust_5 = dealer_distribution_from_upcard(5, False)["bust"]
        bust_10 = dealer_distribution_from_upcard(10, False)["bust"]
        self.assertGreater(bust_5, bust_10)

    def test_concorde_avec_une_simulation_independante(self):
        """Recoupement Monte Carlo (tolérance large, seedé pour la
        reproductibilité) : la programmation dynamique doit prédire la même
        probabilité de buste qu'un tirage aléatoire indépendant.

        Pour les cartes visibles 2..9, aucune conditionnalité particulière
        ne s'applique : une simulation « brute » suffit. Pour 10 et As, en
        revanche, ``dealer_distribution_from_upcard`` exclut la carte
        cachée qui compléterait un Blackjack (voir sa docstring) -- la
        simulation doit donc faire de même sur son tout premier tirage
        pour rester une comparaison valide."""
        rng = random.Random(2026)
        n = 60_000
        for up in (4, 7, 10, 11):
            excluded = (10 if up == 11 else 11) if up in (10, 11) else None
            busts = 0
            for _ in range(n):
                total, soft = up, up == 11
                first = True
                while total < 17:
                    card = _sample_card(rng)
                    if first and excluded is not None:
                        while card == excluded:
                            card = _sample_card(rng)
                    first = False
                    total, soft, bust = add_card_value(total, soft, card)
                    if bust:
                        busts += 1
                        break
            mc_bust = busts / n
            dp_bust = dealer_distribution_from_upcard(up, False)["bust"]
            self.assertAlmostEqual(mc_bust, dp_bust, delta=0.01,
                                    msg=f"up={up}: MC={mc_bust:.4f} DP={dp_bust:.4f}")

    def test_conditionnalite_pas_de_blackjack_croupier(self):
        """``dealer_distribution_from_upcard`` (utilisée à un point de
        décision réel du joueur) doit différer de
        ``dealer_final_distribution`` brute (qui, elle, ne suppose rien)
        exactement quand la carte visible est un As ou une carte à 10 --
        et coïncider partout ailleurs, où aucun Blackjack n'est possible."""
        from blackjack_ia.ai.dealer_probs import dealer_final_distribution

        for up in (11, 10):
            conditioned = dealer_distribution_from_upcard(up, False)
            unconditioned = dealer_final_distribution(up, up == 11, False)
            self.assertNotEqual(conditioned, unconditioned, msg=f"up={up}")
            # Le Blackjack croupier (21 sur 2 cartes) est exclu : la
            # probabilité conditionnée de finir à 21 doit être plus faible.
            self.assertLess(conditioned.get(21, 0.0), unconditioned.get(21, 0.0))

        for up in range(2, 10):
            conditioned = dealer_distribution_from_upcard(up, False)
            unconditioned = dealer_final_distribution(up, False, False)
            self.assertEqual(conditioned, unconditioned, msg=f"up={up}")


if __name__ == "__main__":
    unittest.main()
