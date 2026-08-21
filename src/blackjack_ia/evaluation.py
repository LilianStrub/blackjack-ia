"""
Module ``evaluation`` — simulation en masse et métriques comparatives.

C'est ici que se joue la partie « métriques » exigée par le sujet
(§2.4 : « réussite de l'IA par rapport à l'attendu ») : chaque agent
(solveur, agent par renforcement, référence de base, agent aléatoire) joue
des milliers de mains sur le *vrai* moteur de jeu (``game/``, sabot fini,
remélanges compris — contrairement à l'hypothèse de sabot infini utilisée en
interne par le solveur et l'entraînement du Q-learning, voir ``mdp.py``),
et on en tire des statistiques comparables : taux de victoire, espérance de
gain par unité misée, et — spécifique à ce projet — le taux d'accord avec
le solveur, qui mesure la qualité d'une politique *apprise* par rapport à la
politique *calculée exactement*.

Placé au niveau racine du paquet (et non dans ``ai/``) à dessein : ce module
dépend de la pile complète (``core``, ``ai``, ``strategies``, ``players``,
``game``), alors que ``ai/`` lui-même ne dépend que de ``core`` — il reste
ainsi autonome et testable isolément (voir ``tests/test_solver.py`` et
``tests/test_rl_agent.py``, qui n'importent jamais ``game`` ni ``players``).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from .core import Card, Hand, Rules
from .game import Game
from .players import AgentPlayer
from .strategies import Strategy


@dataclass
class Metrics:
    """Résumé statistique d'une simulation pour un agent donné."""

    label: str
    hands_played: int
    rounds_played: int
    win_rate: float
    push_rate: float
    loss_rate: float
    blackjack_rate: float
    bust_rate: float
    expected_value: float  # EV empirique, en unités de mise, mesurée en jeu réel.
    agreement_with_solver: Optional[float] = None


class _AgreementTracker(Strategy):
    """Stratégie « espionne » : délègue réellement les décisions à
    ``strategy`` mais compare chacune, au passage, à ce qu'aurait recommandé
    ``reference`` (typiquement le solveur). Motif Décorateur — même principe
    que le ``Traceur`` du TP02 (Hex), qui enveloppait l'IA Alpha-Beta pour
    enregistrer l'arbre de recherche sans modifier l'algorithme lui-même :
    ici on instrumente une stratégie sans la modifier ni modifier le moteur
    de jeu qui l'appelle."""

    name = "Espion (comparaison au solveur)"

    def __init__(self, strategy: Strategy, reference: Strategy) -> None:
        self._strategy = strategy
        self._reference = reference
        self.agreements = 0
        self.decisions = 0

    def recommend(self, hand: Hand, dealer_up: Card):
        mine = self._strategy.recommend(hand, dealer_up)
        theirs = self._reference.recommend(hand, dealer_up)
        self.decisions += 1
        if mine is theirs:
            self.agreements += 1
        return mine


def run_simulation(strategy: Strategy, rules: Rules, hands: int, seed: int,
                    *, compare_to: Optional[Strategy] = None) -> Metrics:
    """Fait jouer ``strategy`` sur ``hands`` mains simulées et calcule ses
    statistiques. Si ``compare_to`` est fourni (typiquement le solveur),
    calcule en plus le taux d'accord de ses décisions avec cette référence."""
    tracker = _AgreementTracker(strategy, compare_to) if compare_to is not None else None
    player = AgentPlayer("Agent évalué", tracker or strategy, bankroll=1_000_000.0)
    game = Game(rules, player, ui=None, seed=seed)

    for _ in range(hands):
        game.play_round(bet=rules.min_bet)

    stats = game.stats
    n = stats.hands_played or 1
    return Metrics(
        label=strategy.name,
        hands_played=stats.hands_played,
        rounds_played=stats.rounds_played,
        win_rate=stats.win_rate,
        push_rate=stats.pushes / n,
        loss_rate=stats.losses / n,
        blackjack_rate=stats.blackjacks / n,
        bust_rate=stats.busts / n,
        expected_value=stats.expected_value,
        agreement_with_solver=(tracker.agreements / tracker.decisions) if tracker and tracker.decisions else None,
    )


def compare_agents(strategies: List[Strategy], rules: Rules, hands: int, seed: int,
                    solver: Optional[Strategy] = None) -> List[Metrics]:
    """Évalue plusieurs agents dans des conditions comparables (mêmes
    règles, même nombre de mains) — chacun avec une graine dérivée de
    ``seed`` pour rester reproductible tout en ne rejouant pas un sabot
    identique. ``solver`` (typiquement une ``SolverStrategy``), s'il est
    fourni, sert de référence pour le taux d'accord de chaque *autre* agent
    (il n'est jamais comparé à lui-même)."""
    results = []
    for i, strategy in enumerate(strategies):
        compare_to = solver if (solver is not None and strategy is not solver) else None
        results.append(run_simulation(strategy, rules, hands, seed + i, compare_to=compare_to))
    return results
