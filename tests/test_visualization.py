"""Abbildungen: alle Achsen gesperrt, Beschriftungen und Datenpunkte stimmen mit den Zahlen überein, Randfälle zeichnen ohne Fehler."""

import numpy as np
import pytest

import afs_algorithm as A
import afs_constants as C
import afs_evaluation as E
import afs_repertoire as R
import afs_visualization as V
from afs_scenario import generated_teams


def _locked(fig):
    axes = [v for k, v in fig.to_dict()["layout"].items() if k.startswith("xaxis") or k.startswith("yaxis")]
    assert axes and all(ax.get("fixedrange") is True for ax in axes)


@pytest.fixture(scope="module")
def an():
    return E.analyse(E.Settings())


def test_board_chart_has_three_stacked_traces_and_sums_to_100(an):
    rows = E.board_rows(an.table, an.settings.teams, (0, 1, 2, 3), (0, 1, 2, 3))
    fig = V.build_board_probs(rows)
    _locked(fig)
    assert [t.name for t in fig.data] == ["Sieg A", "Remis", "Sieg B"]
    for j in range(4):
        assert sum(t.x[j] for t in fig.data) == pytest.approx(100.0)
    assert fig.data[1].x[0] == pytest.approx(20.0)                         # δ = 0,2 bei Brett 1 (Abstand 50 Elo, e < 0,9)


def test_match_distribution_has_2n_plus_1_bars_with_labels_and_colors(an):
    fig = V.build_match_distribution(an.ident_dist, 4)
    _locked(fig)
    assert list(fig.data[0].x) == ["0", "0,5", "1", "1,5", "2", "2,5", "3", "3,5", "4"]
    assert sum(fig.data[0].y) == pytest.approx(100.0)
    colors = list(fig.data[0].marker.color)
    assert colors[:4] == [C.COLOR_B] * 4 and colors[4] == C.COLOR_GRAY and colors[5:] == [C.COLOR_A] * 4


def test_pairing_histogram_counts_all_pairings(an):
    stats = {"min": float(an.values.min()), "mean": float(an.values.mean()), "max": float(an.values.max())}
    fig = V.build_pairing_histogram(an.values, an.ident_payoff, stats)
    _locked(fig)
    assert len(fig.data[0].x) == 24 and len(fig.layout.shapes) == 4 and len(fig.layout.annotations) == 4


def test_matrix_heatmap_shape_and_range(an):
    perms = A.all_permutations(4)
    M = A.payoff_matrix(an.table, perms, perms)
    fig = V.build_matrix_heatmap(M)
    _locked(fig)
    z = np.array(fig.data[0].z)
    assert z.shape == (24, 24) and z.min() == pytest.approx(100 * an.values.min()) and z.max() == pytest.approx(100 * an.values.max())


def test_levels_chart_axis_covers_the_three_values_and_never_collapses():
    fig = V.build_levels([0.5, 0.5, 0.5], ["A zuerst", "gleichzeitig", "B zuerst"])         # alle gleich: Achse bleibt lesbar
    _locked(fig)
    lo, hi = fig.layout.xaxis.range
    assert lo < 50.0 < hi and hi - lo >= 0.79
    fig = V.build_levels([0.6143, 0.6214, 0.6277], ["a", "b", "c"])
    lo, hi = fig.layout.xaxis.range
    assert lo < 61.43 and hi > 62.77


def test_sweep_charts_rule_heatmap_and_repertoire_charts_draw_for_every_setting():
    rows = E.sweep_n(0.2, 50.0, sizes=(2, 3))
    fig = V.build_sweep(rows, "n", "n")
    _locked(fig)
    assert [t.name for t in fig.data] == ["Spielwert (gleichzeitig)", "A stellt zuerst auf", "B stellt zuerst auf"] and list(fig.data[0].x) == [2, 3]
    fig = V.build_sweep(E.sweep_delta(generated_teams(3)), "delta", "δ", categories=True)
    assert list(fig.data[0].x) == ["0,0", "0,2", "0,4", "0,6", "0,8", "1,0"]
    rt = E.rule_table(generated_teams(3), 0.2)
    fig = V.build_rule_heatmap(rt)
    _locked(fig)
    assert np.array(fig.data[0].z).shape == (3, 3)
    for base in C.REP_BASES:
        r = R.analyse_repertoire(base, 0.08)
        fig = V.build_repertoire_heatmap(r.M)
        _locked(fig)
        assert np.array(fig.data[0].z) == pytest.approx(100.0 * r.M)
        _locked(V.build_strategy_bars(r.x, C.REP_OPENINGS, "Anteil (%)"))
