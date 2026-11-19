"""Reiter Repertoire: Eröffnung gegen Gegenvorbereitung als kleine Auszahlungsmatrix (alle Zahlen erfunden, nur zur Anschauung).

Dasselbe Matrixspiel wie beim Aufstellungsspiel in anderer Kulisse: Spieler A wählt eine von drei Eröffnungen, Spieler B bereitet sich auf eine davon vor. Auszahlung an A
(Erwartungspunkte, 0 bis 1): M[i, j] = q_i − h, wenn die Vorbereitung genau die Eröffnung trifft (j = i), sonst q_i. Die Werte q_i und h sind Annahmen, keine Messung an Partien."""

from dataclasses import dataclass

import numpy as np

import afs_algorithm as A
import afs_constants as C
from afs_evaluation import SADDLE_TOL, de, pct, pp


def rep_matrix(base: str, h: float) -> np.ndarray:
    """Auszahlungsmatrix (3 x 3) aus den Grundwerten q der gewählten Stärkeverteilung und dem Abschlag h."""
    q = np.array(C.REP_Q[base], float)
    return np.tile(q[:, None], (1, len(q))) - h * np.eye(len(q))


@dataclass(frozen=True)
class RepAnalysis:
    M: np.ndarray
    mean: float            # Mittel aller Einträge der Matrix
    a_first: float         # A legt sich zuerst fest (beste reine Eröffnung), B bereitet sich darauf vor
    a_first_row: int
    b_first: float         # B legt sich zuerst fest, A antwortet
    b_first_col: int
    value: float           # Spielwert (gemischt)
    x: np.ndarray
    y: np.ndarray
    lower: float
    upper: float
    uniform_guarantee: float   # was A mit der Gleichverteilung über die Eröffnungen sichert


def analyse_repertoire(base: str, h: float) -> RepAnalysis:
    M = rep_matrix(base, h)
    va, ra, _ = A.a_first(M)
    vb, cb, _ = A.b_first(M)
    sol = A.solve_zero_sum(M)
    return RepAnalysis(M, float(M.mean()), va, ra, vb, cb, sol.value, sol.x, sol.y, sol.lower, sol.upper, float((np.full(M.shape[0], 1.0 / M.shape[0]) @ M).min()))


def verdict_repertoire(r: RepAnalysis) -> tuple[str, str]:
    """Kernfrage des Reiters: was Festlegen kostet und ob die Gleichverteilung reicht (Zahlen im Text aus der Analyse)."""
    cost = r.value - r.a_first
    if cost <= SADDLE_TOL and r.b_first - r.value <= SADDLE_TOL:
        return "info", (f"Sattelpunkt: Eröffnung {r.a_first_row + 1} sichert {pct(r.a_first)}, und niemand gewinnt etwas, wenn er die Wahl des anderen kennt. "
                        "Hier gibt es nichts zu mischen: die reine Eröffnung ist optimal.")
    uni = abs(r.uniform_guarantee - r.value) <= SADDLE_TOL
    text = (f"Spielwert für A {pct(r.value)}; legt A sich auf die beste reine Eröffnung fest (Eröffnung {r.a_first_row + 1}) und B bereitet sich darauf vor, sind es nur {pct(r.a_first)} "
            f"({pp(cost)} weniger). Legt B sich zuerst fest, hat A {pct(r.b_first)}. ")
    text += (f"Die Gleichverteilung über die drei Eröffnungen sichert hier den Spielwert; das Mittel aller Einträge der Matrix ist {pct(r.mean)}."
             if uni else f"Die Gleichverteilung sichert nur {pct(r.uniform_guarantee)}: hier muss gewichtet gemischt werden, mit den Anteilen {', '.join(de(v, 2) for v in r.x)}.")
    return "success", text


H_SWEEP = tuple(round(0.02 * i, 2) for i in range(0, 11))   # Abschlag h von 0 bis 0,20


def sweep_h(base: str, hs=H_SWEEP) -> list[dict]:
    """Spielwert und beide Wissensstufen über den Abschlag h (Stärkeverteilung `base`)."""
    rows = []
    for h in hs:
        r = analyse_repertoire(base, h)
        rows.append({"h": h, "mean": r.value, "a_first": r.a_first, "b_first": r.b_first})
    return rows


def verdict_sweep_h(rows: list[dict]) -> tuple[str, str]:
    first, last = rows[0], rows[-1]
    return "info", (f"Bei h = {de(first['h'], 2)} (die Vorbereitung kostet nichts) liegt der Spielwert bei {pct(first['mean'])}, wer sich zuerst festlegt, hat {pct(first['a_first'])}; "
                    f"bei h = {de(last['h'], 2)} liegt der Spielwert bei {pct(last['mean'])}, wer sich zuerst festlegt, hat {pct(last['a_first'])}, wer die Wahl des anderen kennt {pct(last['b_first'])}.")
