"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen, jede Hilfe gegen die Rechnung."""

import pytest

import afs_algorithm as A
import afs_constants as C
import afs_evaluation as E
import afs_presets as P
from afs_scenario import make_teams


def _settings(preset):
    teams, error = make_teams(preset["elo_a"], preset["elo_b"])
    assert error is None, error
    return E.Settings(a=teams.a, b=teams.b, delta=preset["delta"], rule_a=preset["rule_a"], rule_b=preset["rule_b"], stage=preset["stage"])


def test_every_preset_has_help_and_the_scenario_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name] and 0 <= preset['seed'] <= C.SEED_MAX and preset['rep_base'] in C.REP_BASES and C.REP_H_MIN <= preset['rep_h'] <= C.REP_H_MAX


def test_preset_values_are_inside_the_bounds():
    for name, preset in C.PRESETS.items():
        teams, error = make_teams(preset["elo_a"], preset["elo_b"])
        assert error is None and C.N_MIN <= teams.n <= C.N_MAX, name
        assert C.DELTA_MIN <= preset["delta"] <= C.DELTA_MAX
        assert preset["rule_a"] in C.RULES and preset["rule_b"] in C.RULES and preset["stage"] in C.STAGES


def test_default_preset_equals_the_default_settings():
    first = next(iter(C.PRESETS.values()))
    assert (first["elo_a"], first["elo_b"], first["delta"], first["rule_a"], first["rule_b"], first["stage"], first["seed"], first["rep_base"], first["rep_h"]) == (
        C.DEFAULT_ELO_A, C.DEFAULT_ELO_B, C.DEFAULT_DELTA, C.DEFAULT_RULE, C.DEFAULT_RULE, C.DEFAULT_STAGE, C.DEFAULT_SEED, C.DEFAULT_REP_BASE, C.DEFAULT_REP_H)
    teams, _ = make_teams(C.DEFAULT_ELO_A, C.DEFAULT_ELO_B)
    assert (teams.a, teams.b) == (E.Settings().a, E.Settings().b)
    assert E.Settings().delta == C.DEFAULT_DELTA and E.Settings().rep_base == C.DEFAULT_REP_BASE and E.Settings().rep_h == C.DEFAULT_REP_H


def test_setting_specs_cover_every_preset_key_and_the_defaults_are_valid():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)
    for key, spec in P.SETTING_SPECS.items():
        if spec.options is not None:
            assert spec.default in spec.options, key
        if spec.lo is not None:
            assert spec.lo <= spec.default <= spec.hi, key


# --- Die Hilfetexte sind Behauptungen: jede wird gegen die Rechnung gelesen ----------------------------------------------------------------

def test_help_of_the_standard_case_four_boards_and_fifty_elo_per_player():
    p = C.PRESETS["Standardfall: A um 50 Elo stärker"]
    teams, _ = make_teams(p["elo_a"], p["elo_b"])
    assert teams.n == 4 and all(x - y == 50 for x, y in zip(teams.a, teams.b)) and p["delta"] == 0.2
    assert p["rule_a"] == p["rule_b"] == C.RULE_FREE and p["stage"] == C.STAGE_SIM


def test_help_of_equal_teams_value_one_half_and_the_two_stages_around_it():
    """Hilfetext: Spielwert genau 50 %, wer zuerst aufstellt und gesehen wird, liegt darunter, wer die Aufstellung des anderen kennt, darüber."""
    an = E.analyse(_settings(C.PRESETS["Gleich starke Mannschaften"]))
    assert an.game.value == pytest.approx(0.5)
    assert an.game.a_first.value < 0.5 < an.game.b_first.value


def test_help_of_stars_equal_average_and_free_rules():
    p = C.PRESETS["Gleicher Schnitt, A mit Stars"]
    teams, _ = make_teams(p["elo_a"], p["elo_b"])
    assert sum(teams.a) / 4 == sum(teams.b) / 4 == 2600.0
    assert E.analyse(_settings(p)).game.value == pytest.approx(0.5)


def test_help_of_the_rule_presets():
    stars = C.PRESETS["Stars, A frei, B höchstens 1 Brett"]
    assert stars["rule_a"] == C.RULE_FREE and stars["rule_b"] == C.RULE_NEAR
    assert E.analyse(_settings(stars)).game.value > 0.5 + 1e-3            # die freie Seite gewinnt etwas
    both = C.PRESETS["Beide höchstens 1 Brett"]
    assert both["rule_a"] == both["rule_b"] == C.RULE_NEAR
    assert len(A.allowed_lineups(4, C.RULE_NEAR)) == 5 and len(A.allowed_lineups(4, C.RULE_FREE)) == 24       # „5 von 24“ der Hilfe


def test_help_of_eight_boards():
    p = C.PRESETS["Acht Bretter"]
    teams, _ = make_teams(p["elo_a"], p["elo_b"])
    assert teams.n == 8 and teams.a[0] == 2800 and teams.a[-1] == 2450 and teams.b[0] == 2750 and len(A.all_permutations(8)) == 40320
    assert all(x - y == 50 for x, y in zip(teams.a, teams.b)) and all(x - y == 50 for x, y in zip(teams.a, teams.a[1:]))
    assert "40.320" in C.PRESET_HELP["Acht Bretter"]
