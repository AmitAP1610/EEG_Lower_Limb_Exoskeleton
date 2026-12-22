"""Main entry point for the EEG-Controlled Lower-Limb Exoskeleton software.

This module intentionally stays thin: it loads runtime configuration and
coordinates high-level modules in a safe default mode (simulation).
Real-time motor control and final safety stops reside solely on the STM32.
"""

from __future__ import annotations

import logging
import os

from dotenv import load_dotenv

logger = logging.getLogger(__name__)


def load_mode() -> str:
    """Load the operating mode from environment variables.

    Defaults to ``"simulation"`` so actuators are never enabled on startup.
    """
    load_dotenv()
    mode = os.getenv("EXO_MODE", "simulation").strip().lower()
    if mode not in {"simulation", "bench_test"}:
        logger.warning("Unknown EXO_MODE=%r; falling back to 'simulation'.", mode)
        return "simulation"
    return mode


def main() -> None:
    """Initialize logging and report scaffold status."""
    logging.basicConfig(
        level=os.getenv("LOG_LEVEL", "INFO").upper(),
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    mode = load_mode()
    logger.info("EEG-Controlled Lower-Limb Exoskeleton scaffold starting.")
    logger.info("Operating mode: %s (motors are NOT enabled automatically).", mode)
    # TODO: Wire up simulation source, EEG pipeline, gait analysis, and
    # shared-control loop after architecture review and hardware confirmation.


if __name__ == "__main__":
    main()
