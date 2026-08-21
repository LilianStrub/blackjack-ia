"""Tests du modèle de transition (``ai.mdp``) : l'astuce (total, soft) doit
rester correcte quel que soit le nombre d'As déjà présents dans la main —
c'est la fondation de tout le reste (solveur ET agent par renforcement)."""

import unittest

from blackjack_ia.ai.mdp import add_card_value


class TestAddCardValue(unittest.TestCase):
    def test_carte_normale_sans_depassement(self):
        total, soft, bust = add_card_value(10, False, 7)
        self.assertEqual((total, soft, bust), (17, False, False))

    def test_carte_normale_avec_depassement_sans_as(self):
        total, soft, bust = add_card_value(15, False, 10)
        self.assertEqual((total, soft, bust), (25, False, True))

    def test_as_devient_flexible(self):
        total, soft, bust = add_card_value(6, False, 11)
        self.assertEqual((total, soft, bust), (17, True, False))

    def test_main_soft_qui_depasse_devient_dure(self):
        # A,6 (soft 17) + 10 -> l'As déjà présent est rabattu -> 17 dur.
        total, soft, bust = add_card_value(17, True, 10)
        self.assertEqual((total, soft, bust), (17, False, False))

    def test_nouvel_as_qui_ferait_depasser_se_rabat_lui_meme(self):
        # Main dure 15 (ex: 9+6) + As -> l'As qui vient d'arriver vaut 1.
        total, soft, bust = add_card_value(15, False, 11)
        self.assertEqual((total, soft, bust), (16, False, False))

    def test_deux_as_puis_un_dix(self):
        # A,A (soft 12) + 10 -> plus aucun As flexible disponible -> 12 dur.
        total, soft, bust = add_card_value(12, True, 10)
        self.assertEqual((total, soft, bust), (12, False, False))

    def test_deux_as_puis_un_neuf_reste_soft(self):
        # A,A (soft 12) + 9 -> 21, toujours soft (l'autre As compte encore 11).
        total, soft, bust = add_card_value(12, True, 9)
        self.assertEqual((total, soft, bust), (21, True, False))

    def test_ajout_dun_troisieme_as_a_une_main_deja_soft(self):
        # A,9 (soft 20) + As -> l'As qui vient d'arriver se rabat, la
        # softness de la main d'origine (l'As de A,9) est inchangée.
        total, soft, bust = add_card_value(20, True, 11)
        self.assertEqual((total, soft, bust), (21, True, False))

    def test_buste_reel_sans_as_a_rabattre(self):
        total, soft, bust = add_card_value(20, False, 10)
        self.assertEqual((total, soft, bust), (30, False, True))


if __name__ == "__main__":
    unittest.main()
