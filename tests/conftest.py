"""Gemeinsame Fixtures: Mini-Instanzen, an denen jede Einheit von Hand geprüft wird (DEMO-PLAYBOOK §1b)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import afs_algorithm as A  # noqa: E402
from afs_scenario import Teams  # noqa: E402


@pytest.fixture
def standard():
    """Standardfall der App: A um 50 Elo stärker, vier Bretter."""
    return Teams((2700.0, 2650.0, 2600.0, 2550.0), (2650.0, 2600.0, 2550.0, 2500.0))


@pytest.fixture
def stars():
    """Gleicher Schnitt (2600), A mit zwei Stars und zwei Schwachen, B vier mittlere Spieler."""
    return Teams((2800.0, 2700.0, 2500.0, 2400.0), (2650.0, 2650.0, 2550.0, 2550.0))


@pytest.fixture
def table_standard(standard):
    return A.outcome_table(standard.a, standard.b, 0.2)


def random_teams(rng, n, lo=2300, step=20, count=35):
    """Zwei absteigend sortierte Elo-Listen (2300 bis 2980 in Schritten von 20) aus dem Zufallsgenerator der Demo (fest gesetzter Zufalls-Seed, plattformfest)."""
    a = sorted((lo + step * rng.below(count) for _ in range(n)), reverse=True)
    b = sorted((lo + step * rng.below(count) for _ in range(n)), reverse=True)
    return [float(x) for x in a], [float(x) for x in b]
