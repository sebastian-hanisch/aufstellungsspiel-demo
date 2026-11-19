"""AppTest der eigenen Fälle dieser Demo: Kennzahlen gegen den Kern, jede Auswahl, Eingabefehler, Randwerte, Permalink, Reiter Repertoire."""

import os

import pytest
from streamlit.testing.v1 import AppTest

import afs_constants as C
import afs_evaluation as E
from afs_scenario import elo_text, generated_teams, make_teams

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _fresh_app() -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _metric(at, label_start):
    return next(m for m in at.metric if m.label.startswith(label_start))


def _core(elo_a=C.DEFAULT_ELO_A, elo_b=C.DEFAULT_ELO_B, delta=C.DEFAULT_DELTA, rule_a=C.RULE_FREE, rule_b=C.RULE_FREE):
    teams, _ = make_teams(elo_a, elo_b)
    return E.analyse(E.Settings(a=teams.a, b=teams.b, delta=delta, rule_a=rule_a, rule_b=rule_b)).game


def test_standard_metrics_are_the_core_values_in_german_format():
    at = _fresh_app()
    g = _core()
    assert _metric(at, "Gleichzeitig (Spielwert)").value == E.pct(g.value) == "62,14 %"
    assert _metric(at, "A zuerst, B sieht sie").value == E.pct(g.a_first.value) == "61,43 %"
    assert _metric(at, "B zuerst, A sieht sie").value == E.pct(g.b_first.value) == "62,77 %"
    assert _metric(at, "Wert für A: gleichzeitig").value == "62,14 %"
    assert _metric(at, "A zuerst, B sieht sie").delta == "−0,71 Prozentpunkte gegen Spielwert"
    assert _metric(at, "B zuerst, A sieht sie").delta == "+0,62 Prozentpunkte gegen Spielwert"


@pytest.mark.parametrize("stage,label", [(C.STAGE_SIM, "Wert für A: gleichzeitig"), (C.STAGE_A, "Wert für A: A zuerst (B sieht sie)"), (C.STAGE_B, "Wert für A: B zuerst (A sieht sie)")])
def test_the_headline_metric_follows_the_knowledge_stage(stage, label):
    at = _fresh_app()
    at.selectbox(key="stage_select").set_value(stage).run(timeout=TIMEOUT)
    assert not at.exception
    g = _core()
    expected = {C.STAGE_SIM: g.value, C.STAGE_A: g.a_first.value, C.STAGE_B: g.b_first.value}[stage]
    assert _metric(at, "Wert für A:").label == label and _metric(at, "Wert für A:").value == E.pct(expected)


@pytest.mark.parametrize("key,options", [("rule_a_select", C.RULES), ("rule_b_select", C.RULES), ("stage_select", C.STAGES), ("rep_base_select", C.REP_BASES)])
def test_every_option_of_every_selection_runs(key, options):
    for option in options:
        at = _fresh_app()
        at.selectbox(key=key).set_value(option).run(timeout=TIMEOUT)
        assert not at.exception, (key, option, [str(e) for e in at.exception])


def test_rule_selection_changes_the_value_like_the_core():
    at = _fresh_app()
    at.selectbox(key="rule_b_select").set_value(C.RULE_NEAR).run(timeout=TIMEOUT)
    assert _metric(at, "Gleichzeitig (Spielwert)").value == E.pct(_core(rule_b=C.RULE_NEAR).value) == "62,42 %"
    assert any("linearen Programm" in e.value for e in at.info)                  # Verdikt: eine Seite ist eingeschränkt


def test_gegenprobe_is_only_available_for_free_rules_and_small_n():
    at = _fresh_app()
    assert any("Beide Werte stimmen überein" in e.value for e in at.success)
    at.selectbox(key="rule_a_select").set_value(C.RULE_NEAR).run(timeout=TIMEOUT)
    assert not any("Beide Werte stimmen überein" in e.value for e in at.success)
    assert any("Die Gegenprobe gilt für den Fall" in c.value for c in at.caption)


@pytest.mark.parametrize("field,text,fragment", [("elo_a_input", "abc", "keine ganze Zahl"), ("elo_b_input", "2600", "erlaubt sind 2 bis 8"), ("elo_a_input", "2700, 2600, 2500", "gleich viele")])
def test_unreadable_input_shows_an_error_and_no_exception(field, text, fragment):
    at = _fresh_app()
    at.text_input(key=field).set_value(text).run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    assert any(fragment in e.value for e in at.error), (text, [e.value for e in at.error])
    assert not [m for m in at.metric if m.label.startswith("Wert für A")]        # im ersten Reiter wird nichts gerechnet


def test_elo_lists_are_sorted_and_shown():
    at = _fresh_app()
    at.text_input(key="elo_a_input").set_value("2550, 2700, 2650, 2600").run(timeout=TIMEOUT)
    assert not at.exception
    assert any("A 2700, 2650, 2600, 2550" in c.value for c in at.caption)
    assert _metric(at, "Gleichzeitig (Spielwert)").value == "62,14 %"            # die Reihenfolge der Eingabe ändert nichts


@pytest.mark.parametrize("n", [2, 3, 8])
def test_other_numbers_of_boards_run_and_match_the_core(n):
    t = generated_teams(n)
    ea, eb = elo_text(t.a), elo_text(t.b)
    at = _fresh_app()
    at.text_input(key="elo_a_input").set_value(ea)
    at.text_input(key="elo_b_input").set_value(eb).run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    assert _metric(at, "Gleichzeitig (Spielwert)").value == E.pct(_core(ea, eb).value)
    if n == 8:
        assert any("Die volle Matrix über alle" in c.value for c in at.caption)  # keine Gegenprobe über 40.320² Zellen


def test_n8_with_one_restricted_side_runs():
    t = generated_teams(8)
    ea, eb = elo_text(t.a), elo_text(t.b)
    at = _fresh_app()
    at.text_input(key="elo_a_input").set_value(ea)
    at.text_input(key="elo_b_input").set_value(eb)
    at.selectbox(key="rule_b_select").set_value(C.RULE_NEAR).run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    assert _metric(at, "Gleichzeitig (Spielwert)").value == E.pct(_core(ea, eb, rule_b=C.RULE_NEAR).value)


def test_all_minima_and_all_maxima_at_once():
    for edge in ("min", "max"):
        at = _fresh_app()
        for s in at.slider:
            value = s.min if edge == "min" else s.max
            s.set_value(int(value) if isinstance(s.value, int) else value)
        at.run(timeout=TIMEOUT)
        assert not at.exception, (edge, [str(e) for e in at.exception])


def test_delta_limits_show_the_core_numbers():
    for delta in (C.DELTA_MIN, C.DELTA_MAX):
        at = _fresh_app()
        at.slider(key="delta_slider").set_value(delta).run(timeout=TIMEOUT)
        assert not at.exception
        assert _metric(at, "Gleichzeitig (Spielwert)").value == E.pct(_core(delta=delta).value)


def test_seed_changes_the_example_match_but_not_the_values():
    at = _fresh_app()
    value = _metric(at, "Gleichzeitig (Spielwert)").value
    at.number_input(key="seed_input").set_value(4711).run(timeout=TIMEOUT)
    assert not at.exception
    assert _metric(at, "Gleichzeitig (Spielwert)").value == value
    assert any("Zufalls-Seed 4711" in c.value for c in at.caption)


def test_every_preset_shows_the_core_value():
    for name, preset in C.PRESETS.items():
        at = _fresh_app()
        at.sidebar.button(key=f"preset_{name}").click().run(timeout=TIMEOUT)
        assert not at.exception, (name, [str(e) for e in at.exception])
        g = _core(preset["elo_a"], preset["elo_b"], preset["delta"], preset["rule_a"], preset["rule_b"])
        assert _metric(at, "Gleichzeitig (Spielwert)").value == E.pct(g.value), name
        assert _metric(at, "A zuerst, B sieht sie").value == E.pct(g.a_first.value), name


def test_permalink_sets_the_values_and_ignores_or_clamps_bad_ones():
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    at.query_params["delta"] = "7"                       # über der Grenze 1: wird begrenzt
    at.query_params["rb"] = "unbekannt"                  # ungültige Option: ignoriert
    at.query_params["stage"] = C.STAGE_A
    at.query_params["ea"] = "2800, 2700"
    at.query_params["eb"] = "2750, 2650"
    at.run(timeout=TIMEOUT)
    assert not at.exception, [str(e) for e in at.exception]
    assert at.slider(key="delta_slider").value == 1.0 and at.selectbox(key="rule_b_select").value == C.RULE_FREE and at.selectbox(key="stage_select").value == C.STAGE_A
    assert at.text_input(key="elo_a_input").value == "2800, 2700" and at.text_input(key="elo_b_input").value == "2750, 2650"


def test_repertoire_tab_shows_the_invented_values_notice_and_core_numbers():
    at = _fresh_app()
    assert any("Alle Zahlen dieses Reiters sind erfunden" in w.value for w in at.warning)
    assert _metric(at, "Spielwert (gleichzeitig)").value == "52,00 %"
    at.selectbox(key="rep_base_select").set_value(C.REP_BASE_BEST).run(timeout=TIMEOUT)
    assert not at.exception and _metric(at, "Spielwert (gleichzeitig)").value == "54,00 %" and any("Sattelpunkt" in i.value for i in at.info)


def test_the_expanders_are_found_by_title():
    labels = [e.label for e in _fresh_app().expander]
    assert "📐 Mathematische Formulierung" in labels and "So funktioniert das Aufstellungsspiel" in labels
