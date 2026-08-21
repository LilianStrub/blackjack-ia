"""Tests des primitives du jeu : Card, Hand, Shoe."""

import unittest

from blackjack_ia.core import Card, Hand, Rank, Shoe, Suit


def _hand(*ranks, from_split: bool = False) -> Hand:
    h = Hand()
    h.from_split = from_split
    for r in ranks:
        h.add_card(Card(r, Suit.SPADES))
    return h


class TestCard(unittest.TestCase):
    def test_immuable_et_egalite(self):
        c1 = Card(Rank.KING, Suit.HEARTS)
        c2 = Card(Rank.KING, Suit.HEARTS)
        c3 = Card(Rank.KING, Suit.SPADES)
        self.assertEqual(c1, c2)
        self.assertNotEqual(c1, c3)
        self.assertEqual(hash(c1), hash(c2))

    def test_valeurs(self):
        self.assertEqual(Card(Rank.ACE, Suit.SPADES).value, 11)
        self.assertEqual(Card(Rank.KING, Suit.SPADES).value, 10)
        self.assertEqual(Card(Rank.SEVEN, Suit.SPADES).value, 7)

    def test_type_errors(self):
        with self.assertRaises(TypeError):
            Card("As", Suit.SPADES)
        with self.assertRaises(TypeError):
            Card(Rank.ACE, "Pique")


class TestHandTotals(unittest.TestCase):
    def test_hard_total(self):
        self.assertEqual(_hand(Rank.TEN, Rank.SIX).total, 16)
        self.assertFalse(_hand(Rank.TEN, Rank.SIX).is_soft)

    def test_soft_total(self):
        h = _hand(Rank.ACE, Rank.SEVEN)
        self.assertEqual(h.total, 18)
        self.assertTrue(h.is_soft)

    def test_as_redevient_dur_si_necessaire(self):
        h = _hand(Rank.ACE, Rank.SIX, Rank.NINE)  # A+6+9 = 11+6+9=26 -> 16
        self.assertEqual(h.total, 16)
        self.assertFalse(h.is_soft)

    def test_deux_as(self):
        h = _hand(Rank.ACE, Rank.ACE)
        self.assertEqual(h.total, 12)
        self.assertTrue(h.is_soft)

    def test_bust(self):
        h = _hand(Rank.TEN, Rank.NINE, Rank.FIVE)
        self.assertTrue(h.is_bust)
        self.assertEqual(h.total, 24)


class TestHandFlags(unittest.TestCase):
    def test_blackjack_naturel(self):
        self.assertTrue(_hand(Rank.ACE, Rank.KING).is_blackjack)

    def test_pas_blackjack_apres_split(self):
        h = _hand(Rank.ACE, Rank.KING, from_split=True)
        self.assertFalse(h.is_blackjack)

    def test_21_en_trois_cartes_pas_blackjack(self):
        h = _hand(Rank.SEVEN, Rank.SEVEN, Rank.SEVEN)
        self.assertEqual(h.total, 21)
        self.assertFalse(h.is_blackjack)

    def test_paire_meme_rang(self):
        self.assertTrue(_hand(Rank.EIGHT, Rank.EIGHT).is_pair)

    def test_paire_dix_valeur_rangs_differents(self):
        self.assertTrue(_hand(Rank.KING, Rank.QUEEN).is_pair)

    def test_pas_paire_si_rangs_differents_non_dix(self):
        self.assertFalse(_hand(Rank.SEVEN, Rank.EIGHT).is_pair)

    def test_can_double_seulement_a_deux_cartes(self):
        h = _hand(Rank.FIVE, Rank.SIX)
        self.assertTrue(h.can_double)
        h.add_card(Card(Rank.TWO, Suit.HEARTS))
        self.assertFalse(h.can_double)

    def test_is_done(self):
        h = _hand(Rank.TEN, Rank.SEVEN)
        self.assertFalse(h.is_done)
        h.stand()
        self.assertTrue(h.is_done)


class TestHandActions(unittest.TestCase):
    def test_double_double_la_mise_et_arrete(self):
        h = Hand(bet=10.0)
        h.add_card(Card(Rank.SIX, Suit.SPADES))
        h.add_card(Card(Rank.FIVE, Suit.HEARTS))
        h.double()
        self.assertEqual(h.bet, 20.0)
        self.assertTrue(h.doubled)
        self.assertTrue(h.stood)

    def test_surrender(self):
        h = Hand(bet=10.0)
        h.surrender()
        self.assertTrue(h.surrendered)
        self.assertTrue(h.is_done)

    def test_remove_last_card_pour_split(self):
        h = _hand(Rank.EIGHT, Rank.EIGHT)
        removed = h.remove_last_card()
        self.assertEqual(removed.rank, Rank.EIGHT)
        self.assertEqual(len(h), 1)


class TestShoe(unittest.TestCase):
    def test_nombre_de_cartes(self):
        shoe = Shoe(num_decks=2, seed=1)
        shoe.shuffle()
        self.assertEqual(len(shoe), 104)

    def test_draw_reduit_le_sabot(self):
        shoe = Shoe(num_decks=1, seed=1)
        shoe.shuffle()
        shoe.draw()
        self.assertEqual(len(shoe), 51)

    def test_reproductible_avec_graine(self):
        s1 = Shoe(num_decks=1, seed=42)
        s1.shuffle()
        s2 = Shoe(num_decks=1, seed=42)
        s2.shuffle()
        drawn1 = [s1.draw() for _ in range(10)]
        drawn2 = [s2.draw() for _ in range(10)]
        self.assertEqual(drawn1, drawn2)

    def test_penetration_declenche_besoin_de_melange(self):
        shoe = Shoe(num_decks=1, penetration=0.5, seed=1)
        shoe.shuffle()
        self.assertFalse(shoe.needs_shuffle)
        for _ in range(26):
            shoe.draw()
        self.assertTrue(shoe.needs_shuffle)

    def test_erreurs_de_construction(self):
        with self.assertRaises(ValueError):
            Shoe(num_decks=0)
        with self.assertRaises(ValueError):
            Shoe(num_decks=1, penetration=1.5)


if __name__ == "__main__":
    unittest.main()
