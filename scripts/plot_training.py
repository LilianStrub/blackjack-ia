#!/usr/bin/env python3
"""
Trace la courbe d'apprentissage de l'agent Q-learning (récompense moyenne
par fenêtre d'épisodes) à partir d'une Q-table sauvegardée, et l'enregistre
en PNG dans ``docs/`` pour la documentation.

Dépendance optionnelle (non requise pour le reste du projet) :
    pip install matplotlib   # ou : pip install -e ".[viz]"

Usage :
    python scripts/plot_training.py [--in data/q_table.json] [--out docs/courbe_apprentissage.png]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--in", dest="in_path", type=Path, default=ROOT / "data" / "q_table.json")
    parser.add_argument("--out", dest="out_path", type=Path, default=ROOT / "docs" / "courbe_apprentissage.png")
    args = parser.parse_args()

    if not args.in_path.exists():
        print(f"Aucune Q-table trouvée à {args.in_path} -- entraînez d'abord l'agent "
              f"(python scripts/train_rl.py ou menu 3 de la CLI).")
        sys.exit(1)

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib n'est pas installé -- `pip install matplotlib` (ou `pip install -e \".[viz]\"`).")
        sys.exit(1)

    payload = json.loads(args.in_path.read_text(encoding="utf-8"))
    curve = payload.get("training_curve", {})
    episodes = curve.get("episodes", [])
    rewards = curve.get("average_reward", [])
    if not episodes:
        print("La Q-table ne contient pas de courbe d'apprentissage (fichier trop ancien ?).")
        sys.exit(1)

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(episodes, rewards, linewidth=1.5, color="#1f77b4")
    ax.axhline(0.0, color="gray", linewidth=0.8, linestyle="--")
    ax.set_xlabel("Épisodes d'entraînement")
    ax.set_ylabel("Récompense moyenne (fenêtre)")
    ax.set_title("Courbe d'apprentissage de l'agent Q-learning")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    args.out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.out_path, dpi=150)
    print(f"Graphique enregistré dans {args.out_path}")


if __name__ == "__main__":
    main()
