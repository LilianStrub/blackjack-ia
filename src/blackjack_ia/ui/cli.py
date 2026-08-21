"""
Module ``cli`` — affichage terminal (``rich``) d'une manche en cours.

``TableUI`` implémente les points d'accroche optionnels appelés par
``game.Round`` (``on_deal``, ``on_action``, ``on_result``, …) : le moteur de
jeu ne sait rien de *comment* une manche est affichée, il se contente
d'appeler ces méthodes si une UI est fournie (``ui=None`` en évaluation en
masse). C'est la même séparation moteur/affichage que le ``HumanPlayer``/
``UI`` du projet NFP01 dont ce moteur est adapté.
"""

from __future__ import annotations

from typing import List, Optional, Tuple

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from ..core import Action, Hand, Outcome
from ..players import AgentPlayer, Dealer


class TableUI:
    """Affiche une manche en cours dans le terminal."""

    def __init__(self, console: Optional[Console] = None) -> None:
        self.console = console or Console()

    # ------------------------------------------------------------------ #
    def on_shuffle(self) -> None:
        self.console.print("[dim]Le sabot atteint sa carte de coupe : remélange.[/dim]")

    def on_deal(self, player: AgentPlayer, dealer: Dealer) -> None:
        hand = player.hands[0]
        self.console.print(
            f"\n[bold]Donne[/bold] — {player.name} : {hand.describe()}   "
            f"Croupier : {dealer.hand.describe(hide_first=True)}"
        )

    def on_action(self, player: AgentPlayer, hand: Hand, action: Action, hand_index: int) -> None:
        suffix = f" (main {hand_index + 1})" if len(player.hands) > 1 else ""
        self.console.print(
            f"  {player.name}{suffix} -> [cyan]{action.label}[/cyan]   {hand.describe()}"
        )

    def on_player_blackjack(self, player: AgentPlayer, hand: Hand) -> None:  # noqa: ARG002
        self.console.print(f"  [bold green]Blackjack naturel ![/bold green] {hand.describe()}")

    def on_dealer_blackjack(self, dealer: Dealer) -> None:
        self.console.print(f"  [bold red]Le croupier a Blackjack[/bold red] : {dealer.hand.describe()}")

    def on_dealer_turn(self, dealer: Dealer) -> None:
        self.console.print(f"  Tour du croupier : {dealer.hand.describe()}")

    def on_dealer_draw(self, dealer: Dealer) -> None:
        self.console.print(f"    Croupier tire -> {dealer.hand.describe()}")

    def on_result(self, player: AgentPlayer, dealer: Dealer,
                  results: List[Tuple[Hand, Outcome, float]]) -> None:
        dealer_final = "Brûlé" if dealer.hand.is_bust else str(dealer.hand.total)
        for i, (hand, outcome, net) in enumerate(results):
            color = "green" if net > 0 else ("yellow" if net == 0 else "red")
            suffix = f" (main {i + 1})" if len(results) > 1 else ""
            self.console.print(
                f"  Résultat{suffix} : [{color}]{outcome.value}[/{color}] "
                f"(net {net:+.2f})   Croupier final : {dealer_final}"
            )
        self.console.print(f"  Solde de {player.name} : {player.bankroll:.2f}\n")


def metrics_table(metrics_list, title: str = "Comparaison des agents") -> Table:
    """Construit un tableau ``rich`` à partir d'une liste de
    ``ai.evaluation.Metrics`` — utilisé par le mode « comparer les agents »
    de la CLI et réutilisable tel quel dans un script/notebook séparé."""
    table = Table(title=title, show_lines=False)
    table.add_column("Agent")
    table.add_column("Mains", justify="right")
    table.add_column("% Victoires", justify="right")
    table.add_column("% Push", justify="right")
    table.add_column("% Blackjack", justify="right")
    table.add_column("% Buste", justify="right")
    table.add_column("EV / mise", justify="right")
    table.add_column("Accord vs solveur", justify="right")

    for m in metrics_list:
        agreement = f"{m.agreement_with_solver * 100:.1f} %" if m.agreement_with_solver is not None else "—"
        ev_color = "green" if m.expected_value >= 0 else "red"
        table.add_row(
            m.label,
            str(m.hands_played),
            f"{m.win_rate * 100:.1f} %",
            f"{m.push_rate * 100:.1f} %",
            f"{m.blackjack_rate * 100:.1f} %",
            f"{m.bust_rate * 100:.1f} %",
            f"[{ev_color}]{m.expected_value * 100:+.2f} %[/{ev_color}]",
            agreement,
        )
    return table


def decision_panel(decision, hand_description: str, dealer_up_description: str) -> Panel:
    """Panneau détaillant l'espérance de chaque action envisagée par le
    solveur (``ai.solver.Decision``) — le mode « interroger le solveur »."""
    lines = [f"Main : {hand_description}   Carte visible croupier : {dealer_up_description}", ""]
    for action, ev in sorted(decision.expected_values.items(), key=lambda kv: -kv[1]):
        marker = "->" if action is decision.action else "  "
        lines.append(f"{marker} {action.label:<12} EV = {ev:+.4f}")
    lines.append("")
    lines.append(f"[bold]Action recommandée : {decision.action.label}[/bold]")
    return Panel("\n".join(lines), title="Solveur — détail de la décision", expand=False)
