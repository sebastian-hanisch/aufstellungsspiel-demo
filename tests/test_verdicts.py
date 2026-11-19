"""Verdikte an von Hand gesetzten Werten (DEMO-PLAYBOOK §12): jede Zahl im Text und jede Schwelle der Art steht hier.

Ein Verdikt ist eine reine Funktion (Art, Text) und bekommt Zeilen oder ein Spiel, keine Zufalls-Seeds. Damit prüft der Test jede Grenze und jede genannte Zahl direkt."""

import numpy as np

import afs_algorithm as A
import afs_constants as C
import afs_evaluation as E


def _game(value, a_first, b_first, closed=True, mean=None):
    lineup = np.zeros((1, 4), dtype=int)
    stage_a = A.Stage(a_first, (0, 1, 2, 3), (0, 1, 2, 3))
    stage_b = A.Stage(b_first, (0, 1, 2, 3), (0, 1, 2, 3))
    return A.Game(4, C.RULE_FREE, C.RULE_FREE, value, stage_a, stage_b, closed, value if mean is None else mean, a_first, b_first, lineup, lineup, np.ones(1), np.ones(1), value, value)


def test_levels_verdict_names_all_three_values_and_both_differences():
    kind, text = E.verdict_levels(_game(0.6214, 0.6143, 0.6277), C.STAGE_SIM)
    assert kind == "success"
    assert "**gleichzeitig 62,14 %**" in text and "**61,43 %**" in text and "**62,77 %**" in text
    assert "verliert A 0,71 Prozentpunkte" in text and "gewinnt A 0,63 Prozentpunkte" in text      # 62,14 − 61,43 und 62,77 − 62,14
    assert "Mittel über alle Paarungen (62,14 %)" in text and "Gleichverteilung ist ein Gleichgewicht" in text


def test_levels_verdict_with_a_restriction_points_to_the_linear_program():
    kind, text = E.verdict_levels(_game(0.6242, 0.6233, 0.6277, closed=False, mean=0.6214), C.STAGE_A)
    assert kind == "info" and "linearen Programm" in text and "nicht mehr das Mittel" in text and "Gleichgewicht" not in text


def test_levels_verdict_saddle_point_threshold():
    kind, text = E.verdict_levels(_game(0.5, 0.5, 0.5), C.STAGE_SIM)
    assert kind == "info" and "allen drei Wissensstufen 50,00 %" in text and "Sattelpunkt" in text and "ändert das Wissen nichts" in text
    assert "Sattelpunkt" in E.verdict_levels(_game(0.5, 0.5 - 1e-10, 0.5 + 1e-10), C.STAGE_SIM)[1]       # unter der Toleranz 1e-9: gleich
    assert "Sattelpunkt" not in E.verdict_levels(_game(0.5, 0.5 - 1e-8, 0.5), C.STAGE_SIM)[1]            # darüber: Wissen zählt


def _rule_rows(values):
    rows = []
    for (ra, rb), v in zip([(a, b) for a in C.RULES for b in C.RULES], values):
        rows.append({"rule_a": ra, "rule_b": rb, "value": v, "a_first": v, "b_first": v, "count_a": 1, "count_b": 1})
    return rows


def test_rules_verdict_names_extremes_and_span():
    rows = _rule_rows([0.6214, 0.6242, 0.6277, 0.6188, 0.6237, 0.6246, 0.6143, 0.6233, 0.6246])
    kind, text = E.verdict_rules(rows)
    assert kind == "success"
    assert f"**61,43 %** (A: {C.RULE_FIXED}, B: {C.RULE_FREE})" in text and f"**62,77 %** (A: {C.RULE_FREE}, B: {C.RULE_FIXED})" in text
    assert "Spannweite von 1,34 Prozentpunkten" in text and "beide frei) sind es 62,14 %" in text


def test_rules_verdict_without_any_effect_is_info():
    kind, text = E.verdict_rules(_rule_rows([0.5] * 9))
    assert kind == "info" and "Spannweite von 0,00 Prozentpunkten" in text


def test_sweep_verdicts_name_first_and_last_row():
    rows_n = [{"n": 2, "mean": 0.58, "a_first": 0.57, "b_first": 0.59}, {"n": 5, "mean": 0.6, "a_first": 0.59, "b_first": 0.61}, {"n": 8, "mean": 0.66, "a_first": 0.60, "b_first": 0.72}]
    text = E.verdict_sweep_n(rows_n)[1]
    assert "Bei n = 2 Brettern: Spielwert 58,00 %, A zuerst 57,00 %, B zuerst 59,00 %." in text
    assert "Bei n = 8: Spielwert 66,00 %, A zuerst 60,00 %, B zuerst 72,00 %." in text and "Abstand zwischen A zuerst und B zuerst: 2,00 Prozentpunkte bei n = 2, 12,00 Prozentpunkte bei n = 8." in text
    rows_g = [{"gap": 0, "mean": 0.5, "a_first": 0.493, "b_first": 0.507}, {"gap": 200, "mean": 0.896, "a_first": 0.8899, "b_first": 0.9011}]
    text = E.verdict_sweep_gap(rows_g)[1]
    assert "Ohne Vorsprung (0 Elo) liegt der Spielwert bei 50,00 %, A zuerst bei 49,30 %" in text
    assert "bei 200 Elo Vorsprung je Spieler bei 89,60 %, A zuerst bei 88,99 %, B zuerst bei 90,11 %" in text
    rows_d = [{"delta": 0.0, "mean": 0.6, "a_first": 0.59}, {"delta": 1.0, "mean": 0.72, "a_first": 0.70}]
    text = E.verdict_sweep_delta(rows_d)[1]
    assert "Bei Remisanteil 0,0 liegt der Spielwert bei 60,00 % (A zuerst 59,00 %), bei 1,0 bei 72,00 % (A zuerst 70,00 %)" in text


def test_probe_verdict_inside_and_outside_the_band():
    res = {"n": 4000, "freq": 0.6175, "se": 0.0077, "exact": 0.6214, "inside": True}
    kind, text = E.verdict_probe(res)
    assert kind == "success" and "4.000 nachgespielte" in text and "61,75 %" in text and "exakt 62,14 %" in text and "±2,31 Prozentpunkte" in text and "im Band" in text
    kind, text = E.verdict_probe(dict(res, inside=False))
    assert kind == "warning" and "außerhalb des Bandes" in text


def test_probe_flag_follows_the_band_of_three_standard_errors():
    an = E.analyse(E.Settings())
    res = E.probe(an, C.STAGE_SIM)
    assert res["inside"] == (abs(res["freq"] - res["exact"]) <= C.MC_SIGMAS * res["se"])


def test_gegenprobe_verdict_agreement_and_disagreement():
    g = {"lp_value": 0.62143765, "mean": 0.62143766, "lower": 0.6214376, "upper": 0.6214377, "size": 24}
    kind, text = E.verdict_gegenprobe(g)
    assert kind == "success" and "24 x 24 Aufstellungen" in text and "Wert 62,1438 %" in text and "Beide Werte stimmen überein" in text
    kind, text = E.verdict_gegenprobe(dict(g, lp_value=0.6215))                      # 1e-4 daneben, über der Toleranz 1e-6
    assert kind == "warning" and "weichen ab" in text
    assert E.verdict_gegenprobe(dict(g, upper=0.6215))[0] == "warning"               # Zertifikat klafft auseinander
    assert E.verdict_gegenprobe(dict(g, lp_value=g["mean"] + 5e-7))[0] == "success"  # unter der Toleranz 1e-6
