"""Configuration centralisée de la journalisation (``logging`` standard)."""

from __future__ import annotations

import logging
from pathlib import Path


def setup_logging(log_dir: Path = Path("logs"), level: int = logging.INFO) -> None:
    """Configure un handler fichier (``logs/blackjack_ia.log``) et console."""
    log_dir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(log_dir / "blackjack_ia.log", encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )
