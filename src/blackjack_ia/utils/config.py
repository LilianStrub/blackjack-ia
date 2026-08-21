"""Chargement de la configuration JSON (``config/default.json``) vers des
structures typées (``Rules`` + hyperparamètres d'entraînement/évaluation)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from ..core import Rules

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parents[3] / "config" / "default.json"


@dataclass
class RLTrainingConfig:
    episodes: int = 500_000
    alpha_start: float = 0.10
    alpha_end: float = 0.01
    epsilon_start: float = 1.0
    epsilon_end: float = 0.05
    epsilon_decay_episodes: int = 400_000
    gamma: float = 1.0
    seed: int = 42


@dataclass
class EvaluationConfig:
    default_hands: int = 20_000
    seed: int = 123


@dataclass
class AppConfig:
    rules: Rules
    rl_training: RLTrainingConfig
    evaluation: EvaluationConfig


def load_config(path: Optional[Path] = None) -> AppConfig:
    """Charge ``config/default.json`` (ou le chemin fourni) en ``AppConfig``.

    Toute clé absente retombe sur la valeur par défaut de la dataclass
    correspondante — modifier les règles de la table ou les
    hyperparamètres d'entraînement se fait donc dans ce fichier JSON, jamais
    en dur dans le code (même principe que ``config/default.json`` du
    projet NFP01 dont ce projet s'inspire — voir README § Provenance)."""
    path = path or DEFAULT_CONFIG_PATH
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    rules = Rules(**data.get("rules", {}))
    rl_training = RLTrainingConfig(**data.get("rl_training", {}))
    evaluation = EvaluationConfig(**data.get("evaluation", {}))
    return AppConfig(rules=rules, rl_training=rl_training, evaluation=evaluation)
