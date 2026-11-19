"""Reiter Repertoire: die erfundene Matrix, ihre Werte von Hand und die Verdikte. Alle Zahlen sind Annahmen der Demo, keine Daten."""

import numpy as np
import pytest

import afs_constants as C
import afs_repertoire as R


def test_matrix_by_hand():
    # q = (0,58; 0,54; 0,50), h = 0,08: Diagonale q − h, sonst q
    M = R.rep_matrix(C.REP_BASE_UNEQUAL, 0.08)
    assert M == pytest.approx(np.array([[0.50, 0.58, 0.58], [0.54, 0.46, 0.54], [0.50, 0.50, 0.42]]))
    assert R.rep_matrix(C.REP_BASE_EQUAL, 0.0) == pytest.approx(np.full((3, 3), 0.52))


def test_equal_openings_have_the_uniform_equilibrium_and_the_mean_as_value():
    r = R.analyse_repertoire(C.REP_BASE_EQUAL, 0.08)
    assert r.value == pytest.approx(0.52 - 0.08 / 3)                       # Mittel einer Zeile: (q − h + 2 q) / 3
    assert r.value == pytest.approx(r.mean) and r.uniform_guarantee == pytest.approx(r.value)
    assert r.a_first == pytest.approx(0.52 - 0.08) and r.b_first == pytest.approx(0.52)
    assert r.x == pytest.approx([1 / 3] * 3) and r.y == pytest.approx([1 / 3] * 3)


def test_unequal_openings_by_hand():
    # Zeile 3 wird von Zeile 1 dominiert; A mischt Zeile 1 und 2 je zur Hälfte (Spalten 0,52 / 0,52 / 0,56), B mischt Spalte 1 und 2 mit ¾ und ¼ (Zeilen 0,52 / 0,52 / 0,50)
    r = R.analyse_repertoire(C.REP_BASE_UNEQUAL, 0.08)
    assert r.value == pytest.approx(0.52) and r.a_first == pytest.approx(0.50) and r.b_first == pytest.approx(0.54)
    assert r.x == pytest.approx([0.5, 0.5, 0.0]) and r.y == pytest.approx([0.75, 0.25, 0.0])
    assert r.uniform_guarantee == pytest.approx(1.54 / 3)                      # jede Spalte der Matrix hat die Summe 1,54: die Gleichverteilung sichert 0,5133 < 0,52
    assert r.value != pytest.approx(r.mean)


def test_clearly_best_opening_is_a_saddle_point():
    r = R.analyse_repertoire(C.REP_BASE_BEST, 0.08)
    assert r.value == r.a_first == pytest.approx(0.62 - 0.08) and r.b_first == pytest.approx(0.54) and r.x == pytest.approx([1.0, 0.0, 0.0])


def test_zero_penalty_removes_the_value_of_knowing():
    for base in C.REP_BASES:
        r = R.analyse_repertoire(base, 0.0)
        assert r.a_first == pytest.approx(r.value) == pytest.approx(r.b_first) == pytest.approx(max(C.REP_Q[base]))


def test_certificate_is_tight_for_every_base_and_h():
    for base in C.REP_BASES:
        for h in (0.0, 0.05, 0.1, 0.2):
            r = R.analyse_repertoire(base, h)
            assert r.lower == pytest.approx(r.upper, abs=1e-6) and r.lower == pytest.approx(r.value, abs=1e-6)


def test_verdict_branches():
    kind, text = R.verdict_repertoire(R.analyse_repertoire(C.REP_BASE_EQUAL, 0.08))
    assert kind == "success" and "Spielwert für A 49,33 %" in text and "sind es nur 44,00 %" in text and "5,33 Prozentpunkte weniger" in text and "hat A 52,00 %" in text
    assert "Gleichverteilung über die drei Eröffnungen sichert hier den Spielwert" in text and "Mittel aller Einträge der Matrix ist 49,33 %" in text
    kind, text = R.verdict_repertoire(R.analyse_repertoire(C.REP_BASE_UNEQUAL, 0.08))
    assert kind == "success" and "Spielwert für A 52,00 %" in text and "nur 51,33 %" in text and "Anteilen 0,50, 0,50, 0,00" in text
    kind, text = R.verdict_repertoire(R.analyse_repertoire(C.REP_BASE_BEST, 0.08))
    assert kind == "info" and "Sattelpunkt: Eröffnung 1 sichert 54,00 %" in text and "nichts zu mischen" in text


def test_sweep_h_rows_and_verdict():
    rows = R.sweep_h(C.REP_BASE_UNEQUAL)
    assert [r["h"] for r in rows] == [0.0, 0.02, 0.04, 0.06, 0.08, 0.1, 0.12, 0.14, 0.16, 0.18, 0.2]
    assert rows[0]["mean"] == pytest.approx(0.58) and rows[0]["a_first"] == pytest.approx(0.58)      # ohne Abschlag: die beste Eröffnung q = 0,58
    kind, text = R.verdict_sweep_h(rows)
    assert kind == "info" and "Bei h = 0,00" in text and "58,00 %" in text and "bei h = 0,20" in text
