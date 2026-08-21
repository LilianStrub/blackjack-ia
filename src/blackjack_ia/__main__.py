"""
Point d'entrée CLI du projet.

Usage :
    python -m blackjack_ia
    blackjack-ia                 # après ``pip install -e .``

Quatre modes, correspondant chacun à une facette de la démonstration :
regarder un agent jouer (entrées/sorties = terminal), comparer les agents
sur une simulation en masse (métriques), entraîner l'agent par renforcement
depuis zéro (fichier de sortie : ``data/q_table.json``), et interroger le
solveur sur une main saisie au clavier (entrée = saisie utilisateur).
"""

from __future__ import annotations

from pathlib import Path

import pyfiglet
from rich.console import Console
from rich.prompt import IntPrompt, Prompt

from .ai.rl_agent import QLearningAgent
from .core import Card, Hand, Rank, Suit
from .evaluation import compare_agents
from .game import Game
from .players import AgentPlayer
from .strategies import BasicStrategy, RandomStrategy, ReinforcementStrategy, SolverStrategy
from .ui import TableUI, decision_panel, metrics_table
from .utils import load_config, setup_logging

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
Q_TABLE_PATH = DATA_DIR / "q_table.json"

console = Console()

_RANK_ALIASES = {r.label: r for r in Rank}
_RANK_ALIASES.update({"J": Rank.JACK, "Q": Rank.QUEEN, "K": Rank.KING})


def _print_banner() -> None:
    console.print(pyfiglet.figlet_format("Blackjack IA", font="standard"), style="bold cyan")
    console.print("Projet NFP106 -- Intelligence Artificielle Libre (CNAM)\n", style="dim")


def _prompt_rank(prompt_text: str) -> Rank:
    while True:
        raw = Prompt.ask(prompt_text).strip().upper()
        if raw in _RANK_ALIASES:
            return _RANK_ALIASES[raw]
        console.print("[red]Valeur non reconnue -- exemples : 2..9, 10, V, D, R, A.[/red]")


# ---------------------------------------------------------------------- #
# Mode 1 : regarder un agent jouer
# ---------------------------------------------------------------------- #
def watch_agent_play(config, strategy) -> None:
    rules = config.rules
    player = AgentPlayer(strategy.name, strategy, bankroll=rules.starting_bankroll)
    game = Game(rules, player, ui=TableUI(console), seed=None)
    n = IntPrompt.ask("Combien de manches ?", default=5)
    for _ in range(n):
        if player.bankroll < rules.min_bet:
            console.print("[red]Solde épuisé.[/red]")
            break
        game.play_round(bet=rules.min_bet)


def watch_menu(config) -> None:
    rules = config.rules
    options = {
        "1": ("Solveur (recherche exacte)", lambda: SolverStrategy(rules)),
        "2": ("Stratégie de base (référence)", lambda: BasicStrategy()),
        "3": ("Aléatoire (référence)", lambda: RandomStrategy()),
    }
    if Q_TABLE_PATH.exists():
        options["4"] = ("Agent par renforcement (Q-learning)",
                         lambda: ReinforcementStrategy.from_file(Q_TABLE_PATH, rules))
    for key, (label, _) in options.items():
        console.print(f"  {key}. {label}")
    sub = Prompt.ask("Quel agent ?", choices=list(options), default="1")
    _, factory = options[sub]
    watch_agent_play(config, factory())


# ---------------------------------------------------------------------- #
# Mode 2 : comparer les agents
# ---------------------------------------------------------------------- #
def compare_menu(config) -> None:
    rules = config.rules
    solver = SolverStrategy(rules)
    strategies = [solver, BasicStrategy(), RandomStrategy(seed=1)]
    if Q_TABLE_PATH.exists():
        strategies.append(ReinforcementStrategy.from_file(Q_TABLE_PATH, rules))
    else:
        console.print(
            "[dim](Agent par renforcement non entraîné -- voir menu 3. "
            "Absent de la comparaison.)[/dim]"
        )
    hands = IntPrompt.ask("Nombre de mains simulées par agent", default=config.evaluation.default_hands)
    console.print("Simulation en cours...")
    metrics = compare_agents(strategies, rules, hands, config.evaluation.seed, solver=solver)
    console.print(metrics_table(metrics))


# ---------------------------------------------------------------------- #
# Mode 3 : entraîner l'agent par renforcement
# ---------------------------------------------------------------------- #
def train_menu(config) -> None:
    rules = config.rules
    cfg = config.rl_training
    episodes = IntPrompt.ask("Nombre d'épisodes d'entraînement", default=cfg.episodes)
    agent = QLearningAgent(rules, seed=cfg.seed, gamma=cfg.gamma)

    def on_checkpoint(ep: int, avg: float) -> None:
        console.print(f"  épisode {ep:>8} -- récompense moyenne (fenêtre) = {avg:+.4f}")

    agent.train(
        episodes,
        epsilon_start=cfg.epsilon_start, epsilon_end=cfg.epsilon_end,
        epsilon_decay_episodes=cfg.epsilon_decay_episodes,
        alpha_start=cfg.alpha_start, alpha_end=cfg.alpha_end,
        checkpoint_every=max(1, episodes // 20),
        on_checkpoint=on_checkpoint,
    )
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    agent.save(Q_TABLE_PATH)
    console.print(
        f"[green]Entraînement terminé ({agent.trained_episodes} épisodes) -- "
        f"sauvegardé dans {Q_TABLE_PATH}[/green]"
    )


# ---------------------------------------------------------------------- #
# Mode 4 : interroger le solveur
# ---------------------------------------------------------------------- #
def query_solver_menu(config) -> None:
    rules = config.rules
    solver = SolverStrategy(rules)
    console.print("Entrez les deux cartes du joueur puis la carte visible du croupier.")
    r1 = _prompt_rank("1re carte du joueur (2-9, 10/V/D/R, A)")
    r2 = _prompt_rank("2e carte du joueur")
    ru = _prompt_rank("Carte visible du croupier")
    hand = Hand()
    hand.add_card(Card(r1, Suit.SPADES))
    hand.add_card(Card(r2, Suit.HEARTS))
    up = Card(ru, Suit.CLUBS)
    decision = solver.explain(hand, up)
    console.print(decision_panel(decision, hand.describe(), str(up)))


# ---------------------------------------------------------------------- #
def main() -> None:
    setup_logging()
    config = load_config()
    _print_banner()
    while True:
        console.print(
            "\n[bold]1[/bold]. Regarder un agent jouer\n"
            "[bold]2[/bold]. Comparer les agents (simulation)\n"
            "[bold]3[/bold]. Entraîner l'agent par renforcement (Q-learning)\n"
            "[bold]4[/bold]. Interroger le solveur (EV d'une main)\n"
            "[bold]5[/bold]. Quitter"
        )
        choice = Prompt.ask("Choix", choices=["1", "2", "3", "4", "5"], default="2")
        if choice == "1":
            watch_menu(config)
        elif choice == "2":
            compare_menu(config)
        elif choice == "3":
            train_menu(config)
        elif choice == "4":
            query_solver_menu(config)
        elif choice == "5":
            console.print("A bientot.")
            break


if __name__ == "__main__":
    main()
