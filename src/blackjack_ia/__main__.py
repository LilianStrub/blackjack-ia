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

import random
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


def _prompt_seed(default_seed: int) -> int:
    """Graine du sabot simulé : reproductible par défaut (même graine =
    mêmes mains, même résultat -- utile pour comparer deux runs ou retomber
    sur les chiffres cités dans le README), mais on peut taper 'r' pour un
    tirage réellement différent à chaque lancement (utile pour se convaincre
    qu'un bon résultat n'est pas un coup de chance isolé)."""
    raw = Prompt.ask(
        f"Graine du sabot (Entrée = {default_seed}, reproductible -- "
        "tapez 'r' pour un tirage aléatoire différent à chaque fois)",
        default=str(default_seed),
    ).strip().lower()
    if raw in ("r", "random", "aleatoire", "aléatoire"):
        seed = random.randint(0, 2**31 - 1)
        console.print(f"[dim](graine tirée : {seed} -- notez-la pour rejouer exactement cette simulation)[/dim]")
        return seed
    try:
        return int(raw)
    except ValueError:
        return default_seed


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
    console.print(
        f"\n[dim]Solde final : {player.bankroll:.2f} -- sur un petit nombre de "
        "manches, le résultat est surtout du hasard (variance). Pour juger "
        "vraiment la qualité d'un agent, utilisez le menu 2 (des dizaines de "
        "milliers de mains, pas quelques-unes).[/dim]"
    )


def watch_menu(config) -> None:
    rules = config.rules
    console.print(
        "Un agent joue seul, manche par manche : vous voyez chaque décision "
        "prise en temps réel (Tirer/Rester/Doubler...), sans y participer. "
        "C'est le mode le plus direct pour *observer* comment un agent joue, "
        "avant de le comparer chiffré (menu 2) ou d'interroger le solveur sur "
        "une main précise (menu 4)."
    )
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
    console.print(
        "Chaque agent joue le même nombre de mains sur le *vrai* moteur de jeu "
        "(sabot fini, remélanges compris), puis on compare des métriques "
        "objectives -- pas juste \"qui a gagné cette fois\".\n"
        "  • [bold]EV / mise[/bold] : gain net moyen par unité misée. Le "
        "casino a toujours un avantage structurel : une EV négative proche de "
        "0 (ex. -0.2 à -0.5 %) est un [bold]excellent[/bold] résultat -- c'est "
        "l'ordre de grandeur d'un joueur qui joue parfaitement, pas d'un "
        "joueur qui perd. Une EV très négative (proche de -10, -30 %) signale "
        "une politique nettement sous-optimale.\n"
        "  • [bold]Accord vs solveur[/bold] : sur toutes ses décisions, la "
        "part où l'agent choisit exactement l'action que calculerait le "
        "solveur exact. Proche de 100 % = l'agent a, en pratique, retrouvé "
        "l'optimum tout seul (pour l'agent par renforcement : sans jamais "
        "avoir vu la table de stratégie)."
    )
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
    seed = _prompt_seed(config.evaluation.seed)
    console.print("Simulation en cours...")
    metrics = compare_agents(strategies, rules, hands, seed, solver=solver)
    console.print(metrics_table(metrics))
    console.print(
        "[dim]À retenir : le solveur sert de référence \"vérité terrain\" "
        "(EV exacte, jamais mesurée -- calculée). Les autres agents sont "
        "évalués contre lui : plus leur EV et leur taux d'accord s'en "
        "rapprochent, plus leur politique est proche de l'optimum "
        "mathématique. Avec peu de mains, la variance domine -- augmentez le "
        "nombre de mains pour un classement fiable.[/dim]"
    )


# ---------------------------------------------------------------------- #
# Mode 3 : entraîner l'agent par renforcement
# ---------------------------------------------------------------------- #
def train_menu(config) -> None:
    rules = config.rules
    cfg = config.rl_training
    console.print(
        "L'agent ne connaît aucune règle de décision au départ : il joue des "
        "mains contre lui-même et ajuste sa Q-table à chaque coup (Q-learning). "
        "Au début il explore beaucoup (epsilon élevé -- choix en partie "
        "aléatoires), puis il exploite de plus en plus ce qu'il a appris "
        "(epsilon décroît). La [bold]récompense moyenne[/bold] affichée à "
        "chaque palier est le gain net moyen (en unités de mise) sur la "
        "fenêtre d'épisodes écoulée : elle doit progresser puis se stabiliser "
        "quelque part sous 0 (l'avantage du casino ne disparaît jamais) -- "
        "c'est le signe que l'agent a convergé plutôt que de continuer à "
        "changer d'avis à chaque partie."
    )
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
    console.print(
        "[dim]Et maintenant ? Menu 2 pour mesurer objectivement ce que cet "
        "entraînement a donné (EV, accord avec le solveur) ; menu 1 pour le "
        "regarder jouer manche par manche.[/dim]"
    )


# ---------------------------------------------------------------------- #
# Mode 4 : interroger le solveur
# ---------------------------------------------------------------------- #
def query_solver_menu(config) -> None:
    rules = config.rules
    solver = SolverStrategy(rules)
    console.print(
        "Utile en pratique : tapez n'importe quelle main réelle (la vôtre, à "
        "une vraie table) et la carte visible du croupier -- le solveur "
        "recalcule sur-le-champ l'espérance de gain (EV) de chaque action "
        "possible, et vous donne l'action correcte pour *cette* main précise, "
        "pas une moyenne générale."
    )
    r1 = _prompt_rank("1re carte du joueur (2-9, 10/V/D/R, A)")
    r2 = _prompt_rank("2e carte du joueur")
    ru = _prompt_rank("Carte visible du croupier")
    hand = Hand()
    hand.add_card(Card(r1, Suit.SPADES))
    hand.add_card(Card(r2, Suit.HEARTS))
    up = Card(ru, Suit.CLUBS)
    decision = solver.explain(hand, up)
    console.print(decision_panel(decision, hand.describe(), str(up)))
    console.print(
        "[dim]Comment lire le panneau : chaque ligne est l'EV de *cette* "
        "action si vous la jouiez sur cette main précise -- en unités de "
        "votre mise (EV = -0.50 -> vous perdriez en moyenne la moitié de "
        "votre mise en jouant cette action). La flèche pointe l'action la "
        "plus grande (la moins mauvaise, une EV positive étant rare hors "
        "comptage) : c'est celle à jouer, même si une autre action \"semble\" "
        "plus prudente à l'instinct.[/dim]"
    )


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
