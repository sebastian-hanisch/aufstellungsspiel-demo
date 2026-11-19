"""Eigenschaftstests: Aussagen, die für jede Eingabe der geprüften Familien gelten müssen.

Jede Aussage nennt ihre Bedingung und die Zahl der geprüften Fälle; „für alle“ gilt nur über diese Fälle."""

import itertools

import numpy as np
import pytest

import afs_algorithm as A
import afs_constants as C
from afs_rng import SplitMix64
from conftest import random_teams


def _instances(seed, n, count):
    rng = SplitMix64(seed)
    return [random_teams(rng, n) for _ in range(count)]


def test_adding_a_constant_to_every_elo_changes_nothing():
    """Die Erwartung hängt nur von Elo-Unterschieden ab: +137 und −400 auf alle 8 Zahlen beider Mannschaften (12 Instanzen, n = 3 und 4)."""
    for n in (3, 4):
        for a, b in _instances(5000 + n, n, 6):
            base = A.solve_game(A.outcome_table(a, b, 0.2), C.RULE_NEAR, C.RULE_FREE)
            for shift in (137.0, -400.0):
                g = A.solve_game(A.outcome_table([x + shift for x in a], [y + shift for y in b], 0.2), C.RULE_NEAR, C.RULE_FREE)
                assert g.value == pytest.approx(base.value, abs=1e-12)
                assert g.a_first.value == pytest.approx(base.a_first.value, abs=1e-12) and g.b_first.value == pytest.approx(base.b_first.value, abs=1e-12)


def test_swapping_the_teams_mirrors_the_payoff():
    """Vertauscht man die Mannschaften, ist die Auszahlung an A der alten Auszahlung an B: 1 − x, für jede Paarung (30 Instanzen) und für Spielwert und beide Wissensstufen."""
    for a, b in _instances(5100, 4, 15) + _instances(5101, 3, 15):
        n = len(a)
        f = A.pairing_values(A.outcome_table(a, b, 0.4))
        f_swapped = A.pairing_values(A.outcome_table(b, a, 0.4))
        perms = A.all_permutations(n)
        inverse_rank = A.perm_rank(np.argsort(perms, axis=1))
        # Paarung σ (A_i gegen B_σ(i)) heißt aus Sicht der getauschten Mannschaften σ⁻¹
        assert np.allclose(f_swapped[inverse_rank], 1.0 - f, atol=1e-12)
        g, gs = A.solve_game(A.outcome_table(a, b, 0.4)), A.solve_game(A.outcome_table(b, a, 0.4))
        assert gs.value == pytest.approx(1.0 - g.value, abs=1e-12)
        assert gs.a_first.value == pytest.approx(1.0 - g.b_first.value, abs=1e-12)
        assert gs.b_first.value == pytest.approx(1.0 - g.a_first.value, abs=1e-12)


def test_swapping_the_teams_with_restricted_rules_swaps_the_rules():
    for a, b in _instances(5110, 4, 4):
        g = A.solve_game(A.outcome_table(a, b, 0.2), C.RULE_FREE, C.RULE_NEAR)
        gs = A.solve_game(A.outcome_table(b, a, 0.2), C.RULE_NEAR, C.RULE_FREE)
        assert gs.value == pytest.approx(1.0 - g.value, abs=1e-7)


def test_equal_teams_have_value_one_half():
    for n in (2, 3, 4, 5):
        team = [2750.0 - 40.0 * i for i in range(n)]
        for delta in (0.0, 0.2, 0.6, 1.0):
            g = A.solve_game(A.outcome_table(team, team, delta))
            assert g.value == pytest.approx(0.5, abs=1e-12)
            assert g.a_first.value <= 0.5 + 1e-12 <= g.b_first.value + 2e-12


def test_board_numbers_do_not_matter():
    """Beide Seiten ordnen dieselbe Brettumstellung τ an: M[π_A∘τ, π_B∘τ] = M[π_A, π_B] (n = 4 und 5, je 30 Zufallspaare und 3 Umstellungen)."""
    rng = SplitMix64(5200)
    for n in (4, 5):
        a, b = random_teams(rng, n)
        table = A.outcome_table(a, b, 0.2)
        perms = A.all_permutations(n)
        for _ in range(30):
            la, lb = perms[rng.below(len(perms))], perms[rng.below(len(perms))]
            ref = A.single_payoff(table, la, lb)
            for _ in range(3):
                tau = perms[rng.below(len(perms))]
                assert A.single_payoff(table, la[tau], lb[tau]) == pytest.approx(ref, abs=1e-13)


def test_every_row_and_column_of_the_full_matrix_holds_the_same_values():
    """Die Matrix über alle Aufstellungen ist über der Permutationsgruppe zirkulant: jede Zeile und jede Spalte ist eine Umordnung der n! Paarungswerte (n = 3 und 4, 10 Instanzen)."""
    for n in (3, 4):
        for a, b in _instances(5300 + n, n, 5):
            table = A.outcome_table(a, b, 0.3)
            perms = A.all_permutations(n)
            M = A.payoff_matrix(table, perms, perms)
            f = np.sort(A.pairing_values(table))
            assert np.allclose(np.sort(M, axis=1), f, atol=1e-13)
            assert np.allclose(np.sort(M, axis=0), f[:, None], atol=1e-13)


def test_uniform_mixing_secures_the_mean_for_both_sides():
    for n in (3, 4, 5):
        for a, b in _instances(5400 + n, n, 3):
            table = A.outcome_table(a, b, 0.2)
            perms = A.all_permutations(n)
            M = A.payoff_matrix(table, perms, perms)
            u = np.full(len(perms), 1.0 / len(perms))
            mean = A.pairing_values(table).mean()
            assert (u @ M).min() == pytest.approx(mean, abs=1e-12) and (M @ u).max() == pytest.approx(mean, abs=1e-12)


def test_value_lies_between_the_two_pure_stages_for_every_rule_pair():
    """A zuerst ≤ Spielwert ≤ B zuerst (Maximin ≤ Wert ≤ Minimax), 9 Regelpaare, 4 Instanzen mit n = 4."""
    for a, b in _instances(5500, 4, 4):
        table = A.outcome_table(a, b, 0.2)
        for ra, rb in itertools.product(C.RULES, C.RULES):
            g = A.solve_game(table, ra, rb)
            assert g.a_first.value <= g.value + 1e-7 and g.value <= g.b_first.value + 1e-7, (ra, rb)


def test_more_freedom_never_hurts_the_player_who_has_it():
    """Mehr erlaubte Aufstellungen für A erhöhen A's Spielwert nicht nach unten (fest ≤ höchstens 1 Brett ≤ frei), für jede Regel von B; für B umgekehrt (4 Instanzen, n = 4)."""
    order = (C.RULE_FIXED, C.RULE_NEAR, C.RULE_FREE)
    for a, b in _instances(5600, 4, 4):
        table = A.outcome_table(a, b, 0.2)
        for other in C.RULES:
            va = [A.solve_game(table, r, other).value for r in order]
            assert va[0] <= va[1] + 1e-7 <= va[2] + 2e-7, ("A", other, va)
            vb = [A.solve_game(table, other, r).value for r in order]
            assert vb[0] + 1e-7 >= vb[1] >= vb[2] - 1e-7, ("B", other, vb)


def test_a_fixed_order_against_a_free_opponent_is_the_value_of_moving_first():
    for a, b in _instances(5700, 4, 6):
        table = A.outcome_table(a, b, 0.2)
        free = A.solve_game(table)
        assert A.solve_game(table, C.RULE_FIXED, C.RULE_FREE).value == pytest.approx(free.a_first.value, abs=1e-12)
        assert A.solve_game(table, C.RULE_FREE, C.RULE_FIXED).value == pytest.approx(free.b_first.value, abs=1e-12)


def test_remisanteil_raises_the_payoff_of_a_clearly_favoured_pairing():
    """δ-Monotonie mit benannter Ausnahme: bei Paarungen, in denen A mehr als 0,2 Brettpunkte über der Hälfte erwartet, steigt die Auszahlung an A mit δ (bei klarem Nachteil fällt sie), in dieser Stichprobe; keine Regel: eine andere Stichprobe fand seltene Gegenbeispiele (siehe README, Befunde).
    Zwischen −0,2 und +0,2 Erwartung über der Hälfte ist das nicht immer so: dort hängt es von der Paarung ab (siehe README, Befunde)."""
    deltas = [i / 10 for i in range(11)]
    checked = 0
    for a, b in _instances(5800, 4, 40):
        values = np.array([A.pairing_values(A.outcome_table(a, b, d)) for d in deltas])          # Form (11, 24)
        perms = A.all_permutations(4)
        for r in range(len(perms)):
            margin = float(A.elo_expectation(np.array(a), np.array(b)[perms[r]]).sum() - 2.0)
            if abs(margin) < 0.2:
                continue
            checked += 1
            d = np.diff(values[:, r])
            assert (d >= -1e-12).all() if margin > 0 else (d <= 1e-12).all(), (a, b, perms[r], margin)
    assert checked > 200


def test_a_stronger_team_never_has_a_lower_value_in_the_same_family():
    """Erhöht man alle Elo-Zahlen von A um 25, steigt der Spielwert und jede Wissensstufe von A (7 Abstände 0, 25, …, 150; n = 4)."""
    values = []
    for gap in range(0, 175, 25):
        a = [2700.0 + gap, 2650.0 + gap, 2600.0 + gap, 2550.0 + gap]
        g = A.solve_game(A.outcome_table(a, [2700.0, 2650.0, 2600.0, 2550.0], 0.2))
        values.append((g.a_first.value, g.value, g.b_first.value))
    for lo, hi in zip(values, values[1:]):
        assert all(h > l for l, h in zip(lo, hi))


def test_with_free_lineups_every_lineup_of_the_first_mover_is_equally_good():
    """Beide frei: gegen die beste Antwort liefert jede Aufstellung von A dasselbe (das Minimum über alle Paarungen), und gegen jede Aufstellung von B erreicht A bestenfalls das Maximum (8 Instanzen, n = 4)."""
    for a, b in _instances(5900, 4, 8):
        table = A.outcome_table(a, b, 0.2)
        perms = A.all_permutations(4)
        M = A.payoff_matrix(table, perms, perms)
        f = A.pairing_values(table)
        assert np.allclose(M.min(axis=1), f.min(), atol=1e-13) and np.allclose(M.max(axis=0), f.max(), atol=1e-13)
