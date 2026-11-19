"""Kern gegen Handrechnung auf Mini-Instanzen (DEMO-PLAYBOOK §1b): Brett, Faltung, Paarungen, Regeln, Wissensstufen, lineares Programm, Nachspielen."""

import numpy as np
import pytest

import afs_algorithm as A
import afs_constants as C
from afs_rng import SplitMix64

# --- Brett -----------------------------------------------------------------------------------------------------------------------------


def test_elo_expectation_by_hand():
    assert A.elo_expectation(2600, 2600) == pytest.approx(0.5)
    assert A.elo_expectation(2900, 2500) == pytest.approx(10 / 11)       # Unterschied 400: 1 / (1 + 10^-1)
    assert A.elo_expectation(2500, 2900) == pytest.approx(1 / 11)


def test_board_probabilities_by_hand():
    assert A.board_probs(2600, 2600, 0.2) == pytest.approx((0.4, 0.2, 0.4))
    assert A.board_probs(2600, 2600, 0.0) == pytest.approx((0.5, 0.0, 0.5))
    assert A.board_probs(2600, 2600, 1.0) == pytest.approx((0.0, 1.0, 0.0))
    # e = 10/11; die Kappung 2·(1 − e) = 2/11 begrenzt den Remisanteil 0,5: Remis 2/11, Sieg 10/11 − 1/11 = 9/11, Niederlage 0
    assert A.board_probs(2900, 2500, 0.5) == pytest.approx((0.0, 2 / 11, 9 / 11))
    assert A.board_probs(2500, 2900, 0.5) == pytest.approx((9 / 11, 2 / 11, 0.0))


def test_expected_score_of_a_board_is_the_elo_expectation_for_every_delta():
    for delta in (0.0, 0.2, 0.5, 1.0):
        loss, draw, win = A.board_probs(2650, 2550, delta)
        assert win + draw / 2 == pytest.approx(float(A.elo_expectation(2650, 2550)))
        assert loss + draw + win == pytest.approx(1.0)


def test_outcome_table_matches_board_probs_and_sums_to_one():
    a, b = (2700.0, 2600.0), (2650.0, 2500.0)
    t = A.outcome_table(a, b, 0.3)
    assert t.shape == (2, 2, 3)
    assert np.allclose(t.sum(axis=2), 1.0)
    for i in range(2):
        for k in range(2):
            assert t[i, k] == pytest.approx(A.board_probs(a[i], b[k], 0.3))


# --- Faltung ---------------------------------------------------------------------------------------------------------------------------


def _probs(*boards):
    return np.array([boards], dtype=float)         # Form (1, n, 3)


def test_two_equal_boards_distribution_by_hand():
    # (0,4; 0,2; 0,4) zweimal gefaltet: S = 0: 0,16 · S = 1: 2·0,4·0,2 = 0,16 · S = 2: 0,2² + 2·0,4² = 0,36 · S = 3: 0,16 · S = 4: 0,16
    dist = A.match_distribution(_probs((0.4, 0.2, 0.4), (0.4, 0.2, 0.4)))[0]
    assert dist == pytest.approx([0.16, 0.16, 0.36, 0.16, 0.16])
    assert A.payoff_from_distribution(dist[None, :])[0] == pytest.approx(0.32 + 0.5 * 0.36)       # P(S > 2) + ½ P(S = 2) = 0,5


def test_certain_outcomes():
    assert A.payoff_from_distribution(A.match_distribution(_probs((0, 0, 1), (0, 0, 1), (0, 0, 1))))[0] == pytest.approx(1.0)       # S = 6 > 3
    assert A.payoff_from_distribution(A.match_distribution(_probs((0, 1, 0), (0, 1, 0), (0, 1, 0))))[0] == pytest.approx(0.5)       # S = 3 = n: Remis
    assert A.payoff_from_distribution(A.match_distribution(_probs((1, 0, 0), (1, 0, 0))))[0] == pytest.approx(0.0)


def test_one_sure_win_and_one_coin_flip():
    # Brett 1 sicher gewonnen (2 Halbpunkte), Brett 2 mit 0,5 / 0,5: S = 2 (Remis) oder S = 4 (Sieg), je 0,5 -> 0,5 · 0,5 + 0,5 = 0,75
    dist = A.match_distribution(_probs((0, 0, 1), (0.5, 0, 0.5)))[0]
    assert dist == pytest.approx([0, 0, 0.5, 0, 0.5])
    assert A.payoff_from_distribution(dist[None, :])[0] == pytest.approx(0.75)


def test_one_board_payoff_is_the_expectation():
    t = A.outcome_table((2900.0,), (2500.0,), 0.0)
    assert A.single_payoff(t, (0,), (0,)) == pytest.approx(10 / 11)


def test_two_boards_without_draws_payoff_is_the_mean_of_the_expectations():
    # n = 2, δ = 0: P(S = 4) = p1·p2, P(S = 2) = p1 + p2 − 2·p1·p2, Auszahlung = p1·p2 + ½ (p1 + p2 − 2·p1·p2) = (p1 + p2) / 2
    a, b = (2700.0, 2580.0), (2640.0, 2500.0)
    t = A.outcome_table(a, b, 0.0)
    values = A.pairing_values(t)                                     # Paarungen (0, 1) und (1, 0)
    e = lambda i, k: float(A.elo_expectation(a[i], b[k]))            # noqa: E731
    assert values[0] == pytest.approx((e(0, 0) + e(1, 1)) / 2)
    assert values[1] == pytest.approx((e(0, 1) + e(1, 0)) / 2)


def test_result_probabilities_split_the_distribution_at_n():
    dist = np.array([0.1, 0.1, 0.2, 0.3, 0.3])                       # n = 2: Sieg S > 2, Remis S = 2, Niederlage S < 2
    assert A.result_probabilities(dist) == pytest.approx((0.6, 0.2, 0.2))


# --- Paarungen und erlaubte Aufstellungen -----------------------------------------------------------------------------------------------


def test_all_permutations_are_lexicographic_with_identity_first():
    p = A.all_permutations(3)
    assert p.tolist() == [[0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]]


def test_perm_rank_inverts_the_enumeration_order():
    for n in (2, 3, 4, 5):
        p = A.all_permutations(n)
        assert A.perm_rank(p).tolist() == list(range(len(p)))


def test_pairing_from_two_lineups_by_hand():
    # Brett 1: A-Spieler 1 gegen B-Spieler 2, Brett 2: A0 gegen B1, Brett 3: A2 gegen B0  ->  σ(0) = 1, σ(1) = 2, σ(2) = 0
    assert A.pairing_of((1, 0, 2), (2, 1, 0)) == (1, 2, 0)
    assert A.pairings_of(np.array([[1, 0, 2]]), np.array([[2, 1, 0]])).tolist() == [[1, 2, 0]]


def test_near_lineups_for_three_boards_by_hand():
    # |π(j) − j| ≤ 1: (0,1,2), (0,2,1), (1,0,2); (1,2,0) scheitert am Spieler 0 auf Brett 3 (Abstand 2)
    assert A.allowed_lineups(3, C.RULE_NEAR).tolist() == [[0, 1, 2], [0, 2, 1], [1, 0, 2]]


def test_number_of_near_lineups_follows_the_fibonacci_numbers():
    assert [len(A.allowed_lineups(n, C.RULE_NEAR)) for n in range(2, 9)] == [2, 3, 5, 8, 13, 21, 34]


def test_free_and_fixed_lineups():
    assert len(A.allowed_lineups(4, C.RULE_FREE)) == 24 and len(A.allowed_lineups(5, C.RULE_FREE)) == 120
    assert A.allowed_lineups(4, C.RULE_FIXED).tolist() == [[0, 1, 2, 3]]
    for rule in C.RULES:
        assert A.allowed_lineups(5, rule)[0].tolist() == [0, 1, 2, 3, 4]       # Zeile 0 ist immer die Wertungsreihenfolge
    with pytest.raises(ValueError):
        A.allowed_lineups(4, "irgendwas")


def test_payoff_matrix_lookup_equals_direct_convolution(table_standard):
    la = A.allowed_lineups(4, C.RULE_FREE)
    lb = A.allowed_lineups(4, C.RULE_NEAR)
    f = A.pairing_values(table_standard)
    assert np.allclose(A.payoff_matrix(table_standard, la, lb, f), A.payoff_matrix(table_standard, la, lb), atol=1e-13)


# --- Wissensstufen und lineares Programm ------------------------------------------------------------------------------------------------

M22 = np.array([[3.0, 1.0], [2.0, 4.0]])


def test_pure_levels_by_hand():
    # Zeilenminima (1, 2): A zuerst legt Zeile 1 fest (Wert 2), B antwortet mit Spalte 0. Spaltenmaxima (3, 4): B zuerst legt Spalte 0 fest (Wert 3), A antwortet mit Zeile 0.
    assert A.a_first(M22) == (2.0, 1, 0)
    assert A.b_first(M22) == (3.0, 0, 0)


def test_zero_sum_value_by_hand():
    # kein Sattelpunkt (2 < 3): Wert (3·4 − 1·2) / (3 + 4 − 1 − 2) = 2,5, x = (½, ½), y = (¾, ¼)
    s = A.solve_zero_sum(M22)
    assert s.value == pytest.approx(2.5) and s.x == pytest.approx([0.5, 0.5]) and s.y == pytest.approx([0.75, 0.25])
    assert s.lower == pytest.approx(2.5) and s.upper == pytest.approx(2.5)


def test_zero_sum_handles_both_shapes():
    for M in (np.array([[0.4, 0.7, 0.2], [0.6, 0.3, 0.5]]), np.array([[0.4, 0.7, 0.2], [0.6, 0.3, 0.5]]).T):
        s = A.solve_zero_sum(M)
        assert s.lower == pytest.approx(s.upper, abs=1e-7) and s.lower <= s.value + 1e-7 <= s.upper + 2e-7
        assert s.x.sum() == pytest.approx(1.0) and s.y.sum() == pytest.approx(1.0)


def test_zero_sum_with_a_saddle_point_and_flat_matrices():
    s = A.solve_zero_sum(np.array([[3.0, 5.0], [2.0, 4.0]]))                  # Sattelpunkt: Zeile 0, Spalte 0, Wert 3
    assert s.value == pytest.approx(3.0) and s.x == pytest.approx([1.0, 0.0])
    flat = A.solve_zero_sum(np.full((3, 2), 0.6))                              # alle gleich: Wert 0,6, jede Mischung optimal
    assert flat.value == pytest.approx(0.6) and flat.lower == pytest.approx(0.6) and flat.upper == pytest.approx(0.6)
    one = A.solve_zero_sum(np.array([[0.7]]))
    assert one.value == pytest.approx(0.7) and one.x.tolist() == [1.0]


def test_zero_sum_is_stable_for_tiny_spread():
    """Alle Einträge liegen fast bei 1 (Elo-Abstand von 1.000): ein ungeskalter Aufruf bricht in HiGHS ab."""
    t = A.outcome_table((3000.0, 2980.0, 2960.0, 2940.0), (2300.0, 2200.0, 2100.0, 2000.0), 0.0)
    perms = A.all_permutations(4)
    s = A.solve_zero_sum(A.payoff_matrix(t, perms, perms))
    assert s.value == pytest.approx(A.pairing_values(t).mean(), abs=1e-9)


# --- Das Spiel -------------------------------------------------------------------------------------------------------------------------


def test_free_game_for_two_boards_is_the_mean_min_and_max_of_the_two_pairings():
    t = A.outcome_table((2700.0, 2580.0), (2640.0, 2500.0), 0.2)
    f = A.pairing_values(t)
    g = A.solve_game(t)
    assert g.closed_form and g.value == pytest.approx(f.mean())
    assert g.a_first.value == pytest.approx(f.min()) and g.b_first.value == pytest.approx(f.max())
    assert g.pair_min == pytest.approx(f.min()) and g.pair_max == pytest.approx(f.max())


def test_one_board_game_is_the_expectation():
    g = A.solve_game(A.outcome_table((2900.0,), (2500.0,), 0.0))
    assert g.value == pytest.approx(10 / 11) and g.a_first.value == pytest.approx(10 / 11) and g.b_first.value == pytest.approx(10 / 11)


@pytest.mark.parametrize("rule_a", C.RULES)
@pytest.mark.parametrize("rule_b", C.RULES)
def test_stage_lineups_realise_the_stage_values(table_standard, rule_a, rule_b):
    g = A.solve_game(table_standard, rule_a, rule_b)
    for stage in (g.a_first, g.b_first):
        assert A.single_payoff(table_standard, stage.lineup_a, stage.lineup_b) == pytest.approx(stage.value, abs=1e-12)
    # A zuerst: B findet unter seinen erlaubten Aufstellungen keine bessere Antwort; B zuerst: A keine bessere
    lb = A.allowed_lineups(4, rule_b)
    la = A.allowed_lineups(4, rule_a)
    assert min(A.single_payoff(table_standard, g.a_first.lineup_a, row) for row in lb) == pytest.approx(g.a_first.value, abs=1e-12)
    assert max(A.single_payoff(table_standard, row, g.b_first.lineup_b) for row in la) == pytest.approx(g.b_first.value, abs=1e-12)
    assert g.a_first.value <= g.value + 1e-7 and g.value <= g.b_first.value + 1e-7
    assert g.lower == pytest.approx(g.upper, abs=1e-6)


def test_fixed_order_of_a_against_a_free_b_equals_a_moving_first(table_standard):
    """Legt eine Regel A auf die Wertungsreihenfolge fest und ist B frei, antwortet B auf eine bekannte Aufstellung: derselbe Wert wie „A zuerst“ bei freien Seiten."""
    free = A.solve_game(table_standard)
    fixed = A.solve_game(table_standard, C.RULE_FIXED, C.RULE_FREE)
    assert fixed.value == pytest.approx(free.a_first.value)


# --- Nachspielen -----------------------------------------------------------------------------------------------------------------------


class _Stub:
    """Zufallsquelle mit vorgegebener Folge, um das Brett-für-Brett-Spielen von Hand nachzurechnen."""

    def __init__(self, values):
        self.values = list(values)

    def random(self):
        return self.values.pop(0)


def test_play_match_by_hand():
    table = np.array([[[0.4, 0.2, 0.4]]])                      # ein Spieler je Seite: Niederlage 0,4 · Remis 0,2 · Sieg 0,4
    assert A.play_match(table, (0,), (0,), _Stub([0.39])) == (0,)
    assert A.play_match(table, (0,), (0,), _Stub([0.41])) == (1,)
    assert A.play_match(table, (0,), (0,), _Stub([0.59])) == (1,)
    assert A.play_match(table, (0,), (0,), _Stub([0.61])) == (2,)


def test_match_outcome_and_payoff_of_outcome():
    assert A.match_outcome((2, 1, 0, 1)) == "Remis"            # 4 Halbpunkte = n
    assert A.match_outcome((2, 1, 1, 1)) == "Sieg"
    assert A.match_outcome((0, 1, 1, 1)) == "Niederlage"
    assert [A.payoff_of_outcome(o) for o in ("Sieg", "Remis", "Niederlage")] == [1.0, 0.5, 0.0]


def test_sample_lineups_are_valid_and_reproducible(table_standard):
    for rule_a, rule_b in ((C.RULE_FREE, C.RULE_FREE), (C.RULE_NEAR, C.RULE_FREE)):
        g = A.solve_game(table_standard, rule_a, rule_b)
        for stage in C.STAGES:
            la, lb = A.sample_lineups(g, stage, SplitMix64(7))
            assert sorted(la) == [0, 1, 2, 3] and sorted(lb) == [0, 1, 2, 3]
            assert (la, lb) == A.sample_lineups(g, stage, SplitMix64(7))
        la, _ = A.sample_lineups(g, C.STAGE_SIM, SplitMix64(11))
        assert la in [tuple(r) for r in A.allowed_lineups(4, rule_a)]


def test_replay_is_reproducible_and_counts_the_matches(table_standard):
    g = A.solve_game(table_standard)
    r1 = A.replay(table_standard, g, C.STAGE_A, 300, 5)
    assert r1 == A.replay(table_standard, g, C.STAGE_A, 300, 5)
    assert r1["n"] == 300 and 0.0 < r1["freq"] < 1.0 and r1["se"] > 0
    assert A.replay(table_standard, g, C.STAGE_A, 300, 6)["freq"] != r1["freq"]
