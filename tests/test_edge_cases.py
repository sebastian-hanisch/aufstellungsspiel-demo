"""Randfälle, an denen Kernroutinen erfahrungsgemäß brechen (DEMO-PLAYBOOK §12): kleinste und größte Mannschaft, Grenzen von δ und Elo, Gleichstände, Eingabefehler."""

import numpy as np
import pytest

import afs_algorithm as A
import afs_constants as C
import afs_evaluation as E
from afs_scenario import elo_text, generated_teams, make_teams, parse_elo_list


def test_exactly_two_boards_is_the_smallest_game():
    """n = 2: die kleinste Mannschaft, in der die Aufstellung etwas verändert (2 Paarungen, 2 Aufstellungen je Seite, beide Regeln fallen zusammen)."""
    t = generated_teams(2)
    g = A.solve_game(A.outcome_table(t.a, t.b, 0.2))
    assert len(g.lineups_a) == 2 and g.closed_form
    near = A.solve_game(A.outcome_table(t.a, t.b, 0.2), C.RULE_NEAR, C.RULE_NEAR)
    assert len(near.lineups_a) == 2 and near.value == pytest.approx(g.value, abs=1e-9)      # bei zwei Brettern ist „höchstens 1 Brett“ gleich „frei“


def test_eight_boards_is_the_largest_game_and_stays_finite():
    t = generated_teams(8)
    g = A.solve_game(A.outcome_table(t.a, t.b, 0.2))
    assert len(g.lineups_a) == 40320
    assert 0.5 < g.a_first.value < g.value < g.b_first.value < 1.0


@pytest.mark.parametrize("delta", [C.DELTA_MIN, C.DELTA_MAX])
def test_delta_limits_give_proper_probabilities(delta):
    t = generated_teams(4)
    table = A.outcome_table(t.a, t.b, delta)
    assert np.isfinite(table).all() and (table >= 0).all() and np.allclose(table.sum(axis=2), 1.0)
    if delta == C.DELTA_MAX:
        # δ = 1: der Remisanteil ist der größtmögliche 2·min(e, 1 − e)
        e = A.elo_expectation(np.array(t.a)[:, None], np.array(t.b)[None, :])
        assert np.allclose(table[..., 1], 2 * np.minimum(e, 1 - e))


def test_extreme_elo_difference_gives_certain_outcomes_without_nan():
    table = A.outcome_table((3000.0, 3000.0), (1000.0, 1000.0), 0.5)
    assert np.isfinite(table).all()
    g = A.solve_game(table)
    assert g.value == pytest.approx(1.0, abs=1e-9) and g.a_first.value == pytest.approx(1.0, abs=1e-9)


def test_equal_elo_inside_a_team_is_handled():
    """Gleiche Elo-Zahlen in einer Mannschaft: mehrere Aufstellungen sind gleichwertig, die Matrix hat gleiche Zeilen, der Wert bleibt das Mittel."""
    a, b = (2600.0, 2600.0, 2600.0, 2600.0), (2650.0, 2650.0, 2550.0, 2550.0)
    table = A.outcome_table(a, b, 0.2)
    g = A.solve_game(table)
    assert g.value == pytest.approx(A.pairing_values(table).mean(), abs=1e-12)
    near = A.solve_game(table, C.RULE_NEAR, C.RULE_NEAR)
    assert near.value == pytest.approx(g.value, abs=1e-7)           # alle Spieler von A gleich stark: die Regel ändert für A nichts, B sitzt wie gelost


def test_a_fixed_rule_for_both_is_a_single_cell():
    t = generated_teams(4)
    table = A.outcome_table(t.a, t.b, 0.2)
    g = A.solve_game(table, C.RULE_FIXED, C.RULE_FIXED)
    assert g.value == g.a_first.value == g.b_first.value == pytest.approx(float(A.pairing_values(table)[0]))
    assert g.x.tolist() == [1.0] and g.y.tolist() == [1.0] and not g.closed_form


# --- Eingabe ---------------------------------------------------------------------------------------------------------------------------

def test_parse_accepts_separators_and_sorts_descending():
    assert parse_elo_list("2500, 2700;2600  2550") == ((2700, 2600, 2550, 2500), None)
    assert parse_elo_list("  2600,2500 ")[0] == (2600, 2500) and parse_elo_list("2600, 2500,")[0] == (2600, 2500)       # ein Komma am Ende stört nicht


@pytest.mark.parametrize("text", ["", "   ", "2700", "2700, abc", "2700, 25.5", "2700, -5", "999, 2600", "2700, 3001", "1,2,3,4,5,6,7,8,9", "2700 2600 2500 2400 2300 2200 2100 2000 1900"])
def test_parse_rejects_bad_lists_with_a_message(text):
    values, error = parse_elo_list(text)
    assert values is None and error


def test_parse_limits_are_inclusive():
    assert parse_elo_list(f"{C.ELO_MIN}, {C.ELO_MAX}")[0] == (C.ELO_MAX, C.ELO_MIN)
    assert parse_elo_list(", ".join(["2500"] * C.N_MAX))[1] is None and parse_elo_list(", ".join(["2500"] * C.N_MIN))[1] is None


def test_make_teams_needs_equal_length_and_names_the_team():
    teams, error = make_teams("2700, 2600, 2500", "2700, 2600")
    assert teams is None and "3" in error and "2" in error
    assert make_teams("x", "2600, 2500")[1].startswith("Mannschaft A")
    assert make_teams("2600, 2500", "")[1].startswith("Mannschaft B")
    teams, error = make_teams("2500, 2700", "2600, 2650")
    assert error is None and teams.a == (2700.0, 2500.0) and teams.b == (2650.0, 2600.0) and teams.n == 2


def test_generated_teams_and_elo_text_round_trip():
    t = generated_teams(4)
    assert t.a == (2700.0, 2650.0, 2600.0, 2550.0) and t.b == (2650.0, 2600.0, 2550.0, 2500.0)
    assert elo_text(t.a) == "2700, 2650, 2600, 2550"
    assert generated_teams(8).a[0] == 2800.0 and generated_teams(8).a[-1] == 2450.0
    assert generated_teams(4, gap=0).b == generated_teams(4).a


def test_presets_text_for_eight_boards_equals_the_generated_teams():
    assert C.EIGHT_A == elo_text(generated_teams(8).a) and C.EIGHT_B == elo_text(generated_teams(8).b)


def test_formatting_helpers():
    assert E.de(0.6214376, 2) == "0,62" and E.pct(0.6214376) == "62,14 %" and E.pp(0.0071) == "0,71 Prozentpunkte" and E.de_int(40320) == "40.320"
    assert E.spp(0.0071) == "+0,71 Prozentpunkte" and E.spp(-0.0071) == "−0,71 Prozentpunkte" and E.spp(0.0) == "0,00 Prozentpunkte" and E.spp(-1e-9) == "0,00 Prozentpunkte"
