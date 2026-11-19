"""Orakel-Tests (ORACLE-PLAYBOOK §2 und §5): ein anderer Rechenweg als der der Demo.

(1) Die Auszahlung eines Aufstellungspaares durch Aufzählung ALLER 3^n Brettausgänge (reines Python, eigene Herleitung der Brettwahrscheinlichkeiten über min(δ/2, e, 1 − e))
    gegen die Faltung der Demo, für jedes Paar aus der vollen n! x n!-Matrix (n = 2, 3, 4) und für zufällige Paare (n = 5).
(2) Der Spielwert beider freier Seiten: `scipy.optimize.linprog` im eigenen Aufbau (Programm von B, nicht von A) auf der durch Aufzählung gebildeten Matrix gegen das Mittel über die
    Paarungen und gegen den Wert der Demo (n = 3, 4, 5).
(3) Die eingeschränkten Spiele (zwei Regeln, A frei gegen B eingeschränkt und umgekehrt): Wert und Strategien der Demo gegen eine Stützenaufzählung (Gleichungssysteme auf allen Stützen, ohne
    Löser), die an der Handmatrix aus test_algorithm.py (Wert 2,5) vorher geprüft wird.
(4) Wissensstufen gegen die Aufzählung aller Antworten.
(5) Das Nachspielen mit dem Zufallsgenerator der Demo gegen die exakte Auszahlung im Band von 4,5 Standardfehlern."""

import itertools
import math

import numpy as np
import pytest
from scipy.optimize import linprog

import afs_algorithm as A
import afs_constants as C
from afs_rng import SplitMix64
from conftest import random_teams


# --- Aufzählung (unabhängig vom Kern) ---------------------------------------------------------------------------------------------------

def _board(ra, rb, delta):
    """(P(0), P(½), P(1)) für A, anders hergeleitet als im Kern: das Remis-Maß r/2 ist die kleinste der Größen δ/2, e und 1 − e."""
    e = 1.0 / (1.0 + math.pow(10.0, (rb - ra) / 400.0))
    h = min(delta / 2.0, e, 1.0 - e)
    return (1.0 - e - h, 2.0 * h, e - h)


def enumerate_payoff(a, b, lineup_a, lineup_b, delta):
    """Auszahlung an A: Summe über alle 3^n Brettausgänge von (Wahrscheinlichkeit · Wertung des Matches)."""
    n = len(lineup_a)
    boards = [_board(a[i], b[k], delta) for i, k in zip(lineup_a, lineup_b)]
    total = 0.0
    for outcome in itertools.product((0, 1, 2), repeat=n):
        p = 1.0
        for j, h in enumerate(outcome):
            p *= boards[j][h]
        s = sum(outcome)
        total += p * (1.0 if s > n else (0.5 if s == n else 0.0))
    return total


def enumerate_matrix(a, b, lineups_a, lineups_b, delta):
    return np.array([[enumerate_payoff(a, b, la, lb, delta) for lb in lineups_b] for la in lineups_a])


def pairing_values_by_enumeration(a, b, delta):
    n = len(a)
    ident = tuple(range(n))
    return np.array([enumerate_payoff(a, b, ident, sigma, delta) for sigma in itertools.permutations(range(n))])


def linprog_value_b_side(M):
    """Spielwert über das Programm von B: min w unter (M y)_r ≤ w, y in der Simplex (die Demo rechnet bei m ≤ k mit dem von A)."""
    m, k = M.shape
    c = np.r_[np.zeros(k), 1.0]
    res = linprog(c, A_ub=np.c_[M, -np.ones(m)], b_ub=np.zeros(m), A_eq=[np.r_[np.ones(k), 0.0]], b_eq=[1.0], bounds=[(0, None)] * k + [(None, None)], method="highs")
    assert res.status == 0
    return float(res.fun)


def value_by_supports(M, tol=1e-9):
    """Wert eines Matrixspiels (A maximiert) durch Aufzählung aller Stützen: je Stützenpaar gleicher Größe die Gleichgewichtsgleichungen lösen und die Optimalitätsbedingungen prüfen."""
    M = np.asarray(M, float)
    m, k = M.shape
    for size in range(1, min(m, k) + 1):
        for rows in itertools.combinations(range(m), size):
            for cols in itertools.combinations(range(k), size):
                sub = M[np.ix_(rows, cols)]
                # x auf den Zeilen: xᵀ sub = v · 1, Σ x = 1;  y auf den Spalten: sub y = v · 1, Σ y = 1
                lhs = np.zeros((size + 1, size + 1))
                lhs[:size, :size] = sub.T
                lhs[:size, size] = -1.0
                lhs[size, :size] = 1.0
                rhs = np.r_[np.zeros(size), 1.0]
                lhs2 = np.zeros((size + 1, size + 1))
                lhs2[:size, :size] = sub
                lhs2[:size, size] = -1.0
                lhs2[size, :size] = 1.0
                try:
                    sx = np.linalg.solve(lhs, rhs)
                    sy = np.linalg.solve(lhs2, rhs)
                except np.linalg.LinAlgError:
                    continue
                x, v = sx[:size], sx[size]
                y, v2 = sy[:size], sy[size]
                if (x < -tol).any() or (y < -tol).any() or abs(v - v2) > 1e-7:
                    continue
                xf, yf = np.zeros(m), np.zeros(k)
                xf[list(rows)], yf[list(cols)] = x, y
                if (xf @ M >= v - 1e-7).all() and (M @ yf <= v + 1e-7).all():
                    return float(v)
    raise AssertionError("keine Stütze gefunden")


def test_support_enumeration_oracle_is_right_on_the_hand_matrix():
    assert value_by_supports(np.array([[3.0, 1.0], [2.0, 4.0]])) == pytest.approx(2.5)
    assert value_by_supports(np.array([[3.0, 5.0], [2.0, 4.0]])) == pytest.approx(3.0)       # Sattelpunkt, Stützengröße 1
    assert linprog_value_b_side(np.array([[3.0, 1.0], [2.0, 4.0]])) == pytest.approx(2.5)


# --- (1) Faltung gegen Aufzählung ---------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("n", [2, 3, 4])
def test_convolution_equals_enumeration_on_the_full_matrix(n):
    rng = SplitMix64(1000 + n)
    for k in range(6 if n == 4 else 12):
        a, b = random_teams(rng, n)
        delta = (0.0, 0.2, 0.6, 1.0)[k % 4]
        perms = A.all_permutations(n)
        demo = A.payoff_matrix(A.outcome_table(a, b, delta), perms, perms)
        ref = enumerate_matrix(a, b, [tuple(p) for p in perms], [tuple(p) for p in perms], delta)
        assert np.abs(demo - ref).max() < 1e-12, (n, k, a, b, delta)


def test_convolution_equals_enumeration_for_five_boards_on_random_pairs():
    rng = SplitMix64(1005)
    perms = A.all_permutations(5)
    for k in range(6):
        a, b = random_teams(rng, 5)
        delta = (0.0, 0.2, 0.6)[k % 3]
        table = A.outcome_table(a, b, delta)
        for _ in range(25):
            la, lb = tuple(perms[rng.below(120)]), tuple(perms[rng.below(120)])
            assert A.single_payoff(table, la, lb) == pytest.approx(enumerate_payoff(a, b, la, lb, delta), abs=1e-12)


def test_pairing_values_equal_enumeration_for_five_boards():
    rng = SplitMix64(1006)
    a, b = random_teams(rng, 5)
    for delta in (0.2, 0.6):
        assert np.allclose(A.pairing_values(A.outcome_table(a, b, delta)), pairing_values_by_enumeration(a, b, delta), atol=1e-12)


# --- (2) Spielwert bei beiden frei: linprog gegen Mittel ------------------------------------------------------------------------------------

@pytest.mark.parametrize("n,count", [(3, 8), (4, 5), (5, 1)])
def test_free_game_value_equals_linprog_on_the_enumerated_matrix_and_the_mean(n, count):
    rng = SplitMix64(2000 + n)
    for k in range(count):
        a, b = random_teams(rng, n)
        delta = (0.2, 0.6, 0.0, 1.0)[k % 4]
        perms = [tuple(p) for p in A.all_permutations(n)]
        M = enumerate_matrix(a, b, perms, perms, delta)
        mean_of_pairings = pairing_values_by_enumeration(a, b, delta).mean()
        g = A.solve_game(A.outcome_table(a, b, delta))
        assert linprog_value_b_side(M) == pytest.approx(mean_of_pairings, abs=2e-7)
        assert g.value == pytest.approx(mean_of_pairings, abs=1e-12)
        # die Gleichverteilung sichert den Wert beider Seiten
        assert (np.full(len(perms), 1.0 / len(perms)) @ M).min() == pytest.approx(mean_of_pairings, abs=1e-12)
        assert (M @ np.full(len(perms), 1.0 / len(perms))).max() == pytest.approx(mean_of_pairings, abs=1e-12)


# --- (3) eingeschränkte Spiele: Stützenaufzählung ------------------------------------------------------------------------------------------

@pytest.mark.parametrize("rule_a,rule_b", [(C.RULE_NEAR, C.RULE_NEAR), (C.RULE_NEAR, C.RULE_FREE), (C.RULE_FREE, C.RULE_NEAR), (C.RULE_FIXED, C.RULE_NEAR), (C.RULE_NEAR, C.RULE_FIXED)])
def test_restricted_game_value_equals_the_support_enumeration(rule_a, rule_b):
    rng = SplitMix64(3000)
    for k in range(1 if C.RULE_FREE in (rule_a, rule_b) else 3):          # 24 x 5 Stützenpaare sind teuer: eine Instanz
        a, b = random_teams(rng, 4)
        delta = (0.2, 0.6, 0.4)[k]
        la, lb = A.allowed_lineups(4, rule_a), A.allowed_lineups(4, rule_b)
        M = enumerate_matrix(a, b, [tuple(r) for r in la], [tuple(r) for r in lb], delta)
        g = A.solve_game(A.outcome_table(a, b, delta), rule_a, rule_b)
        assert g.value == pytest.approx(value_by_supports(M), abs=1e-7), (rule_a, rule_b, k)
        assert g.value == pytest.approx(linprog_value_b_side(M), abs=1e-7)
        assert g.lower == pytest.approx(g.upper, abs=1e-6)              # Zertifikat aus der Matrix


def test_standard_case_restricted_values_equal_the_support_enumeration_on_the_enumerated_matrix(standard):
    la = [tuple(r) for r in A.allowed_lineups(4, C.RULE_NEAR)]
    M = enumerate_matrix(standard.a, standard.b, la, la, 0.2)
    assert A.solve_game(A.outcome_table(standard.a, standard.b, 0.2), C.RULE_NEAR, C.RULE_NEAR).value == pytest.approx(value_by_supports(M), abs=1e-9)


# --- (4) Wissensstufen gegen die Aufzählung --------------------------------------------------------------------------------------------------

def test_stage_values_equal_min_and_max_over_all_enumerated_pairings_when_both_are_free():
    rng = SplitMix64(4000)
    for k in range(6):
        a, b = random_teams(rng, 4)
        delta = (0.2, 0.6)[k % 2]
        f = pairing_values_by_enumeration(a, b, delta)
        g = A.solve_game(A.outcome_table(a, b, delta))
        assert g.a_first.value == pytest.approx(f.min(), abs=1e-12)
        assert g.b_first.value == pytest.approx(f.max(), abs=1e-12)


@pytest.mark.parametrize("rule_a,rule_b", [(C.RULE_NEAR, C.RULE_FREE), (C.RULE_FREE, C.RULE_NEAR), (C.RULE_NEAR, C.RULE_NEAR)])
def test_stage_values_equal_maximin_and_minimax_of_the_enumerated_matrix(rule_a, rule_b):
    rng = SplitMix64(4001)
    for _ in range(3):
        a, b = random_teams(rng, 4)
        la, lb = A.allowed_lineups(4, rule_a), A.allowed_lineups(4, rule_b)
        M = enumerate_matrix(a, b, [tuple(r) for r in la], [tuple(r) for r in lb], 0.2)
        g = A.solve_game(A.outcome_table(a, b, 0.2), rule_a, rule_b)
        assert g.a_first.value == pytest.approx(max(min(row) for row in M), abs=1e-12)
        assert g.b_first.value == pytest.approx(min(max(M[:, c]) for c in range(M.shape[1])), abs=1e-12)


# --- (5) Nachspielen --------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("rules", [(C.RULE_FREE, C.RULE_FREE), (C.RULE_NEAR, C.RULE_NEAR), (C.RULE_FREE, C.RULE_NEAR)])
def test_replay_stays_within_4_5_standard_errors_of_the_exact_stage_value(standard, rules):
    table = A.outcome_table(standard.a, standard.b, 0.2)
    g = A.solve_game(table, *rules)
    for stage, exact in ((C.STAGE_SIM, g.value), (C.STAGE_A, g.a_first.value), (C.STAGE_B, g.b_first.value)):
        res = A.replay(table, g, stage, 3000, 100000)
        assert abs(res["freq"] - exact) <= 4.5 * res["se"], (rules, stage, res, exact)
