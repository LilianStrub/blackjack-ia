#!/usr/bin/env python3
"""
Script d'entraînement autonome de l'agent par renforcement (Q-learning).

Fait la même chose que le menu 3 de la CLI (``python -m blackjack_ia``),
mais scriptable (arguments en ligne de commande, pas d'interaction) — utile
pour reproduire un entraînement, l'automatiser, ou l'intégrer à un script
de mesure de performance.

Exemples :
    python scripts/train_rl.py
    python scripts/train_rl.py --episodes 200000 --seed 7 --out data/q_table.json
"""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from blackjack_ia.ai.rl_agent import QLearningAgent  # noqa: E402
from blackjack_ia.utils import load_config  # noqa: E402

DEFAULT_OUT = Path(__file__).resolve().parents[1] / "data" / "q_table.json"


def main() -> None:
    config = load_config()
    cfg = config.rl_training

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episodes", type=int, default=cfg.episodes)
    parser.add_argument("--seed", type=int, default=cfg.seed)
    parser.add_argument("--epsilon-start", type=float, default=cfg.epsilon_start)
    parser.add_argument("--epsilon-end", type=float, default=cfg.epsilon_end)
    parser.add_argument("--epsilon-decay-episodes", type=int, default=cfg.epsilon_decay_episodes)
    parser.add_argument("--alpha-start", type=float, default=cfg.alpha_start)
    parser.add_argument("--alpha-end", type=float, default=cfg.alpha_end)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args()

    agent = QLearningAgent(config.rules, seed=args.seed, gamma=cfg.gamma)

    start = time.monotonic()

    def on_checkpoint(ep: int, avg: float) -> None:
        elapsed = time.monotonic() - start
        print(f"  épisode {ep:>9}/{args.episodes}  récompense moyenne={avg:+.4f}  "
              f"({elapsed:.1f}s écoulées)")

    print(f"Entraînement Q-learning : {args.episodes} épisodes (graine={args.seed})")
    agent.train(
        args.episodes,
        epsilon_start=args.epsilon_start, epsilon_end=args.epsilon_end,
        epsilon_decay_episodes=args.epsilon_decay_episodes,
        alpha_start=args.alpha_start, alpha_end=args.alpha_end,
        checkpoint_every=max(1, args.episodes // 20),
        on_checkpoint=on_checkpoint,
    )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    agent.save(args.out)
    elapsed = time.monotonic() - start
    print(f"Terminé en {elapsed:.1f}s -- Q-table sauvegardée dans {args.out} "
          f"({agent.known_states} états appris)")


if __name__ == "__main__":
    main()
