"""Jede Zahl der README steht hier: die Messungen (exakt gerechnet, auf zwei Stellen in Prozent) und ihre Zählungen.

Die Zahlen sind exakt berechnet (Faltung, Aufzählung aller Paarungen, lineares Programm), nicht gewürfelt; nur die Probe durch Nachspielen nutzt den Zufallsgenerator (fester Zufalls-Seed).
Zwei Stellen in Prozent sind die Genauigkeit der README; das Programm rechnet auf etwa 1e-9 genau, die Rundung der genannten Stellen ist darum plattformfest."""

import numpy as np
import pytest

import afs_algorithm as A
import afs_constants as C
import afs_evaluation as E
from afs_rng import SplitMix64
from afs_scenario import Teams, generated_teams
from conftest import random_teams

STANDARD = Teams((2700.0, 2650.0, 2600.0, 2550.0), (2650.0, 2600.0, 2550.0, 2500.0))
STARS = Teams((2800.0, 2700.0, 2500.0, 2400.0), (2650.0, 2650.0, 2550.0, 2550.0))
EQUAL = Teams((2700.0, 2650.0, 2600.0, 2550.0), (2700.0, 2650.0, 2600.0, 2550.0))


def p2(x):
    """Prozent auf zwei Stellen als Zahl (Rundung wie die App)."""
    return round(100.0 * x, 2)


def _levels(teams, delta):
    g = E.game_for(teams, delta)
    return p2(g.value), p2(g.a_first.value), p2(g.b_first.value), p2(g.value - g.a_first.value), p2(g.b_first.value - g.value)


# --- Der Spielwert bei freier Aufstellung ist das Mittel über alle Paarungen -------------------------------------------------------------

def test_value_of_the_free_game_equals_the_mean_of_the_pairings_in_96_of_96_random_instances():
    rng = SplitMix64(100000)
    worst = {}
    total = 0
    for n, count in ((2, 30), (3, 30), (4, 30), (5, 6)):
        worst[n] = 0.0
        for _ in range(count):
            a, b = random_teams(rng, n)
            delta = (0.0, 0.2, 0.5, 1.0)[rng.below(4)]
            table = A.outcome_table(a, b, delta)
            perms = A.all_permutations(n)
            sol = A.solve_zero_sum(A.payoff_matrix(table, perms, perms))
            worst[n] = max(worst[n], abs(sol.value - A.pairing_values(table).mean()))
            total += 1
    assert total == 96
    assert max(worst.values()) < 1e-8, worst            # gemessen: n = 2, 3: 1e-16; n = 4: 2e-10; n = 5: 1e-10 (Toleranz des Lösers 1e-7)


# --- Wissen: Spielwert, A zuerst, B zuerst ---------------------------------------------------------------------------------------------

@pytest.mark.parametrize("teams,delta,expected", [
    (STANDARD, 0.2, (62.14, 61.43, 62.77, 0.71, 0.62)),
    (STANDARD, 0.6, (66.62, 65.58, 67.58, 1.03, 0.96)),
    (STARS, 0.2, (50.00, 48.27, 51.73, 1.73, 1.73)),
    (STARS, 0.6, (50.00, 48.92, 51.08, 1.08, 1.08)),
    (EQUAL, 0.2, (50.00, 49.30, 50.70, 0.70, 0.70)),
    (EQUAL, 0.6, (50.00, 48.98, 51.02, 1.02, 1.02)),
])
def test_value_and_the_two_knowledge_stages_for_three_pairs_of_teams(teams, delta, expected):
    assert _levels(teams, delta) == pytest.approx(expected, abs=1e-9)


def test_knowledge_moves_the_value_by_0_62_to_1_73_percentage_points_in_the_twelve_cases():
    diffs = []
    for teams in (STANDARD, STARS, EQUAL):
        for delta in (0.2, 0.6):
            _, _, _, loss, gain = _levels(teams, delta)
            diffs += [loss, gain]
    assert len(diffs) == 12 and min(diffs) == pytest.approx(0.62) and max(diffs) == pytest.approx(1.73)


def test_the_best_reply_to_the_rating_order_in_the_standard_case():
    an = E.analyse(E.Settings())
    rows = {r["Fall"]: p2(r["Auszahlung an A"]) for r in E.pairing_examples(an)}
    assert rows == {"Beide in Wertungsreihenfolge": 62.46, "B in umgekehrter Reihenfolge": 61.84, "Beide tauschen Brett 1 und 2": 62.46, "Beste Paarung für A": 62.77, "Schlechteste Paarung für A": 61.43}
    perms = A.all_permutations(4)
    assert perms[int(np.argmin(an.values))].tolist() == [3, 0, 1, 2]          # A1–B4, A2–B1, A3–B2, A4–B3
    assert perms[int(np.argmax(an.values))].tolist() == [1, 2, 3, 0]          # A1–B2, A2–B3, A3–B4, A4–B1


def test_match_probabilities_of_the_standard_case_in_rating_order():
    an = E.analyse(E.Settings())
    assert (p2(an.ident_win), p2(an.ident_draw), p2(an.ident_loss), p2(an.ident_payoff)) == (51.47, 21.99, 26.54, 62.46)


# --- Regeln -----------------------------------------------------------------------------------------------------------------------------

def _rules(teams, delta):
    return {(r["rule_a"], r["rule_b"]): p2(r["value"]) for r in E.rule_table(teams, delta)}


def test_rule_table_of_the_standard_case_for_both_remis_shares():
    t2, t6 = _rules(STANDARD, 0.2), _rules(STANDARD, 0.6)
    F, N, X = C.RULE_FREE, C.RULE_NEAR, C.RULE_FIXED
    assert (t2[F, F], t2[N, N], t2[F, N], t2[N, F], t2[X, X], t2[X, F], t2[F, X]) == pytest.approx((62.14, 62.37, 62.42, 61.88, 62.46, 61.43, 62.77))
    assert (t6[F, F], t6[N, N], t6[F, N], t6[N, F], t6[X, X]) == pytest.approx((66.62, 66.86, 67.00, 66.24, 66.95))


def test_rule_table_of_the_stars_case_and_equal_teams():
    F, N, X = C.RULE_FREE, C.RULE_NEAR, C.RULE_FIXED
    s2, s6 = _rules(STARS, 0.2), _rules(STARS, 0.6)
    assert (s2[F, F], s2[N, N], s2[F, N], s2[N, F], s2[X, F], s2[F, X]) == pytest.approx((50.00, 50.00, 50.86, 50.00, 48.27, 51.73))
    assert (s6[F, N], s6[N, F]) == pytest.approx((50.54, 50.00))
    e2, e6 = _rules(EQUAL, 0.2), _rules(EQUAL, 0.6)
    assert (e2[F, N], e2[N, F], e2[N, N]) == pytest.approx((50.26, 49.74, 50.00)) and (e6[F, N], e6[N, F]) == pytest.approx((50.37, 49.63))


def test_rule_effect_against_the_free_game_is_0_23_to_0_86_percentage_points_where_it_exists():
    """Zwölf Regelwirkungen (zwei Teams, zwei δ, drei Regelpaare mit „höchstens 1 Brett“); 4 davon sind genau 0 (Stars: beide eingeschränkt, A eingeschränkt)."""
    effects = []
    for teams in (STANDARD, STARS):
        for delta in (0.2, 0.6):
            t = _rules(teams, delta)
            base = t[C.RULE_FREE, C.RULE_FREE]
            effects += [round(abs(t[C.RULE_NEAR, C.RULE_NEAR] - base), 2), round(abs(t[C.RULE_FREE, C.RULE_NEAR] - base), 2), round(abs(t[C.RULE_NEAR, C.RULE_FREE] - base), 2)]
    nonzero = [e for e in effects if e > 0]
    assert len(effects) == 12 and len(nonzero) == 8 and min(nonzero) == pytest.approx(0.23) and max(nonzero) == pytest.approx(0.86)


def test_equal_teams_the_freer_side_gains_a_little():
    """Gleich stark, A frei und B höchstens 1 Brett: A steht bei δ = 0,2 über 50 % (50,26), bei δ = 0,6 (50,37); umgekehrt darunter."""
    t = _rules(EQUAL, 0.2)
    assert t[C.RULE_FREE, C.RULE_NEAR] > 50.0 > t[C.RULE_NEAR, C.RULE_FREE]


def test_a_fixed_order_against_a_free_b_is_the_value_of_moving_first_in_all_three_teams():
    for teams in (STANDARD, STARS, EQUAL):
        for delta in (0.2, 0.6):
            t = _rules(teams, delta)
            assert t[C.RULE_FIXED, C.RULE_FREE] == p2(E.game_for(teams, delta).a_first.value)
            assert t[C.RULE_FREE, C.RULE_FIXED] == p2(E.game_for(teams, delta).b_first.value)


# --- Messreihen -------------------------------------------------------------------------------------------------------------------------

def _row(r):
    return (r["n"], p2(r["mean"]), p2(r["a_first"]), p2(r["b_first"]), p2(r["mean"] - r["a_first"]), p2(r["b_first"] - r["mean"]), p2(r["near"]), p2(r["fixed"]))


def test_sweep_over_n_with_a_growing_spread():
    rows = [_row(r) for r in E.sweep_n(0.2)]
    expected = [
        (2, 58.49, 58.40, 58.58, 0.09, 0.09, 58.49, 58.58), (3, 60.93, 60.58, 61.13, 0.35, 0.20, 61.04, 61.08), (4, 62.14, 61.43, 62.77, 0.71, 0.62, 62.37, 62.46),
        (5, 63.56, 62.17, 64.90, 1.40, 1.33, 63.95, 64.03), (6, 64.53, 62.00, 66.76, 2.53, 2.23, 65.13, 65.24), (7, 65.50, 61.48, 68.99, 4.02, 3.49, 66.34, 66.44),
        (8, 66.26, 60.54, 71.56, 5.72, 5.30, 67.37, 67.49)]
    # neuere pytest-Versionen lehnen pytest.approx über verschachtelte Folgen ab: Zeilen flach vergleichen
    assert [x for r in rows for x in r] == pytest.approx([x for r in expected for x in r], abs=1e-9)


def test_sweep_over_n_with_a_fixed_spread_of_150_elo():
    rows = [_row(r) for r in E.sweep_n(0.2, spread=150.0)]
    expected = [
        (2, 57.88, 57.18, 58.58, 0.70, 0.70, 57.88, 58.58), (3, 60.76, 59.70, 61.49, 1.05, 0.73, 60.99, 61.08), (4, 62.14, 61.43, 62.77, 0.71, 0.62, 62.37, 62.46),
        (5, 63.76, 63.11, 64.35, 0.65, 0.59, 63.98, 64.03), (6, 64.96, 64.33, 65.52, 0.64, 0.55, 65.20, 65.24), (7, 66.17, 65.57, 66.70, 0.60, 0.53, 66.41, 66.44),
        (8, 67.22, 66.63, 67.73, 0.59, 0.51, 67.47, 67.49)]
    assert [x for r in rows for x in r] == pytest.approx([x for r in expected for x in r], abs=1e-9)
    losses = [r[4] for r in rows]
    assert losses[2:] == sorted(losses[2:], reverse=True) and losses[2] > losses[-1]          # ab n = 4 fällt der Verlust durch Wissen mit n (0,71 auf 0,59)


def test_both_series_agree_at_n_equal_4_because_the_spread_is_the_same():
    assert _row(E.sweep_n(0.2, sizes=(4,))[0]) == _row(E.sweep_n(0.2, sizes=(4,), spread=150.0)[0])


def test_sweep_over_the_elo_lead_at_four_boards():
    rows = E.sweep_gap(4, 0.2)
    assert [r["gap"] for r in rows] == [0, 25, 50, 75, 100, 150, 200]
    first, last = rows[0], rows[-1]
    assert (p2(first["mean"]), p2(first["a_first"]), p2(first["b_first"])) == pytest.approx((50.00, 49.30, 50.70))
    assert (p2(last["mean"]), p2(last["a_first"]), p2(last["b_first"])) == pytest.approx((89.60, 88.99, 90.11))
    assert all(r["a_first"] < r["mean"] < r["b_first"] for r in rows) and all(x["mean"] < y["mean"] for x, y in zip(rows, rows[1:]))


def test_sweep_over_the_remis_share_in_the_standard_case():
    rows = E.sweep_delta(STANDARD)
    first, last = rows[0], rows[-1]
    assert (p2(first["mean"]), p2(first["a_first"]), p2(first["b_first"])) == pytest.approx((60.31, 59.74, 60.78))
    assert (p2(last["mean"]), p2(last["a_first"]), p2(last["b_first"])) == pytest.approx((72.25, 70.02, 75.97))
    assert [p2(r["b_first"] - r["a_first"]) for r in (first, last)] == pytest.approx([1.04, 5.95])


def test_remis_share_monotonicity_counts():
    """δ von 0 bis 1 in Schritten von 0,1, 40 Zufallsinstanzen mit n = 4, je 24 Paarungen: 677 von 677 Paarungen mit Abstand ≥ 0,2 von der Halbzeit sind monoton, 205 von 283 der übrigen."""
    deltas = [i / 10 for i in range(11)]
    rng = SplitMix64(5800)
    far = [0, 0]
    near = [0, 0]
    perms = A.all_permutations(4)
    for _ in range(40):
        a, b = random_teams(rng, 4)
        values = np.array([A.pairing_values(A.outcome_table(a, b, d)) for d in deltas])
        for r in range(24):
            margin = float(A.elo_expectation(np.array(a), np.array(b)[perms[r]]).sum() - 2.0)
            d = np.diff(values[:, r])
            ok = (d >= -1e-12).all() if margin > 0 else (d <= 1e-12).all()
            bucket = far if abs(margin) >= 0.2 else near
            bucket[0] += bool(ok)
            bucket[1] += 1
    assert far == [677, 677] and near == [205, 283]


# --- Gegenprobe und Probe ---------------------------------------------------------------------------------------------------------------

def test_gegenprobe_of_the_standard_case():
    gp = E.gegenprobe(E.analyse(E.Settings()))
    assert gp["size"] == 24 and gp["rows_equal"]
    assert abs(gp["lp_value"] - gp["mean"]) < 1e-6 and abs(gp["upper"] - gp["lower"]) < 1e-6
    assert (E.pct(gp["lp_value"], 4), E.pct(gp["mean"], 4)) == ("62,1438 %", "62,1438 %")
    assert abs(gp["uniform_guarantee"] - gp["mean"]) < 1e-12


def test_gegenprobe_exists_up_to_five_boards_only():
    t = generated_teams(6)
    assert E.gegenprobe(E.analyse(E.Settings(a=t.a, b=t.b))) is None
    t5 = generated_teams(5)
    assert E.gegenprobe(E.analyse(E.Settings(a=t5.a, b=t5.b)))["size"] == 120
    assert E.gegenprobe(E.analyse(E.Settings(rule_a=C.RULE_NEAR))) is None


def test_the_probe_is_inside_the_band_for_all_three_stages_in_the_standard_case():
    an = E.analyse(E.Settings())
    for stage in C.STAGES:
        res = E.probe(an, stage)
        assert res["n"] == C.MC_N == 4000 and res["inside"], (stage, res)


# --- Zählungen der README ---------------------------------------------------------------------------------------------------------------

def test_counts_of_lineups_and_pairings():
    assert [len(A.allowed_lineups(n, C.RULE_NEAR)) for n in (4, 5, 6, 8)] == [5, 8, 13, 34]
    assert [len(A.all_permutations(n)) for n in (4, 5, 6, 8)] == [24, 120, 720, 40320]
    assert len(A.allowed_lineups(4, C.RULE_FREE)) == 24 and len(A.allowed_lineups(4, C.RULE_FIXED)) == 1
