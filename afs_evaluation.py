"""Kennzahlen, Messreihen und Verdikte (reine Funktionen: die App ruft st.<Art>(Text), die Tests prüfen jede Zahl im Text an handgesetzten Werten)."""

from dataclasses import dataclass

import numpy as np

import afs_algorithm as A
import afs_constants as C
from afs_scenario import Teams, generated_teams

LP_CHECK_TOL = 1e-6    # Abstand, unter dem Wert des Programms, Zertifikat und Mittel als gleich gelten (HiGHS rechnet mit Toleranz 1e-7)
SADDLE_TOL = 1e-9      # Abstand, unter dem „A zuerst“, Spielwert und „B zuerst“ als gleich gelten (Sattelpunkt)


@dataclass(frozen=True, kw_only=True)
class Settings:
    a: tuple[float, ...] = (2700.0, 2650.0, 2600.0, 2550.0)
    b: tuple[float, ...] = (2650.0, 2600.0, 2550.0, 2500.0)
    delta: float = C.DEFAULT_DELTA
    rule_a: str = C.DEFAULT_RULE
    rule_b: str = C.DEFAULT_RULE
    stage: str = C.DEFAULT_STAGE
    seed: int = C.DEFAULT_SEED
    rep_base: str = C.DEFAULT_REP_BASE
    rep_h: float = C.DEFAULT_REP_H

    @property
    def teams(self) -> Teams:
        return Teams(tuple(self.a), tuple(self.b))


# --- Formatierung (deutsches Dezimalkomma) ---------------------------------------------------------------------------------------------

def de(x: float, digits: int = 2) -> str:
    return f"{x:.{digits}f}".replace(".", ",")


def pct(x: float, digits: int = 2) -> str:
    """Anteil als Prozent mit Komma: 0,6214 -> „62,14 %“."""
    return f"{de(100.0 * x, digits)} %"


def pp(x: float, digits: int = 2) -> str:
    """Differenz zweier Anteile in Prozentpunkten mit Komma: 0,0071 -> „0,71 Prozentpunkte“."""
    return f"{de(abs(100.0 * x), digits)} Prozentpunkte"


def spp(x: float, digits: int = 2) -> str:
    """Vorzeichenbehaftete Differenz in Prozentpunkten: 0,0071 -> „+0,71 Prozentpunkte“, −0,0071 -> „−0,71 Prozentpunkte“, 0 -> „0,00 Prozentpunkte“."""
    v = 100.0 * x
    if round(v, digits) == 0:
        return f"{de(0.0, digits)} Prozentpunkte"
    return f"{'+' if v > 0 else '−'}{de(abs(v), digits)} Prozentpunkte"


def de_int(n: int) -> str:
    return f"{n:,}".replace(",", ".")


# --- Analyse ---------------------------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Analysis:
    settings: Settings
    table: np.ndarray
    values: np.ndarray          # Auszahlung an A je Paarung (n! Werte, Zeile 0 = Wertungsreihenfolge gegen Wertungsreihenfolge)
    ident_dist: np.ndarray      # Halbpunkteverteilung von A bei beiden in Wertungsreihenfolge
    ident_win: float
    ident_draw: float
    ident_loss: float
    ident_payoff: float
    game: A.Game
    n: int


def analyse(settings: Settings) -> Analysis:
    teams = settings.teams
    table = A.outcome_table(teams.a, teams.b, settings.delta)
    n = teams.n
    values = A.pairing_values(table)
    ident = tuple(range(n))
    dist = A.single_distribution(table, ident, ident)
    win, draw, loss = A.result_probabilities(dist)
    game = A.solve_game(table, settings.rule_a, settings.rule_b)
    return Analysis(settings, table, values, dist, win, draw, loss, float(values[0]), game, n)


def stage_value(game: A.Game, stage: str) -> float:
    """Wert für A in der gewählten Wissensstufe."""
    if stage == C.STAGE_A:
        return game.a_first.value
    if stage == C.STAGE_B:
        return game.b_first.value
    return game.value


def knowledge_gain(game: A.Game) -> dict:
    """Was Wissen verändert, in Anteilspunkten (Auszahlung 0 bis 1): was A verliert, wenn B die Aufstellung von A kennt (Spielwert minus A zuerst),
    und was A gewinnt, wenn A die von B kennt (B zuerst minus Spielwert)."""
    return {"a_loses_if_seen": game.value - game.a_first.value, "a_gains_if_seeing": game.b_first.value - game.value}


def board_rows(table: np.ndarray, teams: Teams, lineup_a, lineup_b, halfpoints=None) -> list[dict]:
    """Eine Zeile je Brett: wer gegen wen, Erwartung und Wahrscheinlichkeiten; mit `halfpoints` auch das gespielte Ergebnis."""
    rows = []
    for j, (i, k) in enumerate(zip(lineup_a, lineup_b)):
        loss, draw, win = table[int(i), int(k)]
        row = {"Brett": j + 1, "A-Spieler (Rang)": int(i) + 1, "Elo A": int(teams.a[int(i)]), "B-Spieler (Rang)": int(k) + 1, "Elo B": int(teams.b[int(k)]),
               "Erwartung A": float(win + draw / 2.0), "Sieg A": float(win), "Remis": float(draw), "Sieg B": float(loss)}
        if halfpoints is not None:
            row["Ergebnis A"] = {0: "0", 1: "½", 2: "1"}[halfpoints[j]]
        rows.append(row)
    return rows


def pairing_examples(an: Analysis) -> list[dict]:
    """Fünf Paarungen zum Vergleich: Wertungsreihenfolge, B umgekehrt, beide tauschen Brett 1 und 2 (gleiche Paarung), die beste und die schlechteste Paarung für A."""
    n = an.n
    ident = tuple(range(n))
    perms = A.all_permutations(n)
    best = tuple(int(v) for v in perms[int(np.argmax(an.values))])
    worst = tuple(int(v) for v in perms[int(np.argmin(an.values))])
    swapped = (1, 0) + tuple(range(2, n))

    def show(sigma):
        return ", ".join(f"A{i + 1}–B{int(k) + 1}" for i, k in enumerate(sigma))

    return [
        {"Fall": "Beide in Wertungsreihenfolge", "Paarung": show(ident), "Auszahlung an A": A.single_payoff(an.table, ident, ident)},
        {"Fall": "B in umgekehrter Reihenfolge", "Paarung": show(ident[::-1]), "Auszahlung an A": A.single_payoff(an.table, ident, ident[::-1])},
        {"Fall": "Beide tauschen Brett 1 und 2", "Paarung": show(ident), "Auszahlung an A": A.single_payoff(an.table, swapped, swapped)},
        {"Fall": "Beste Paarung für A", "Paarung": show(best), "Auszahlung an A": float(an.values.max())},
        {"Fall": "Schlechteste Paarung für A", "Paarung": show(worst), "Auszahlung an A": float(an.values.min())},
    ]


def example_match(an: Analysis, stage: str, seed: int) -> dict:
    """Ein einzelner Mannschaftskampf in der gewählten Wissensstufe, Brett für Brett gespielt (SplitMix64, Zufalls-Seed der Seitenleiste)."""
    from afs_rng import SplitMix64

    rng = SplitMix64(seed)
    la, lb = A.sample_lineups(an.game, stage, rng)
    halfpoints = A.play_match(an.table, la, lb, rng)
    outcome = A.match_outcome(halfpoints)
    return {
        "lineup_a": la, "lineup_b": lb, "rows": board_rows(an.table, an.settings.teams, la, lb, halfpoints), "halfpoints": halfpoints, "outcome": outcome,
        "score_a": sum(halfpoints) / 2.0, "score_b": len(halfpoints) - sum(halfpoints) / 2.0, "exact": A.single_payoff(an.table, la, lb), "stage": stage,
    }


def probe(an: Analysis, stage: str) -> dict:
    """Nachspielen: C.MC_N Mannschaftskämpfe der Wissensstufe (C.MC_SEED) gegen den exakten Wert; Band ±C.MC_SIGMAS Standardfehler."""
    res = A.replay(an.table, an.game, stage, C.MC_N, C.MC_SEED)
    exact = stage_value(an.game, stage)
    res.update(exact=exact, inside=abs(res["freq"] - exact) <= C.MC_SIGMAS * res["se"])
    return res


def gegenprobe(an: Analysis) -> dict | None:
    """Beide frei und n ≤ C.GEGENPROBE_N_MAX: die volle Matrix über alle n! x n! Aufstellungen, das lineare Programm und das Mittel über die Paarungen nebeneinander.

    Gibt None zurück, wenn die Regeln eine Seite einschränken oder n zu groß ist."""
    s = an.settings
    if s.rule_a != C.RULE_FREE or s.rule_b != C.RULE_FREE or an.n > C.GEGENPROBE_N_MAX:
        return None
    perms = A.all_permutations(an.n)
    M = A.payoff_matrix(an.table, perms, perms)
    sol = A.solve_zero_sum(M)
    # Jede Zeile der Matrix enthält dieselben n! Werte (nur in anderer Reihenfolge): die Paarungen.
    sorted_rows = np.sort(M, axis=1)
    return {
        "matrix": M, "lp_value": sol.value, "lower": sol.lower, "upper": sol.upper, "mean": float(an.values.mean()),
        "rows_equal": bool(np.allclose(sorted_rows, sorted_rows[0], atol=1e-12)),
        "uniform_guarantee": float((np.full(len(perms), 1.0 / len(perms)) @ M).min()),
        "size": len(perms),
    }


# --- Messreihen ------------------------------------------------------------------------------------------------------------------------

def game_for(teams: Teams, delta: float, rule_a: str = C.RULE_FREE, rule_b: str = C.RULE_FREE) -> A.Game:
    return A.solve_game(A.outcome_table(teams.a, teams.b, delta), rule_a, rule_b)


def sweep_n(delta: float, gap: float = C.DEFAULT_GAP, sizes=C.SWEEP_N, spread: float | None = None) -> list[dict]:
    """Erzeugte Mannschaften (A im Abstand 50 Elo oder, mit `spread`, mit fester Spannweite; B jeweils `gap` weniger) für n = 2 bis 8: Spielwert (Mittel), A zuerst, B zuerst,
    beide höchstens 1 Brett Abweichung, feste Wertungsreihenfolge."""
    rows = []
    for n in sizes:
        t = generated_teams(n, gap, spread)
        table = A.outcome_table(t.a, t.b, delta)
        g = A.solve_game(table)
        near = A.solve_game(table, C.RULE_NEAR, C.RULE_NEAR)
        rows.append({
            "n": n, "paarungen": len(g.lineups_a), "mean": g.value, "a_first": g.a_first.value, "b_first": g.b_first.value,
            "near": near.value, "near_count": len(near.lineups_a), "fixed": float(A.pairing_values(table)[0]),
        })
    return rows


def sweep_gap(n: int, delta: float, gaps=C.SWEEP_GAP) -> list[dict]:
    """Erzeugte Mannschaften mit n Spielern, A jeweils um `gap` Elo je Spieler stärker: Spielwert, A zuerst, B zuerst (beide frei)."""
    rows = []
    for gap in gaps:
        t = generated_teams(n, gap)
        g = game_for(t, delta)
        rows.append({"gap": gap, "mean": g.value, "a_first": g.a_first.value, "b_first": g.b_first.value})
    return rows


def sweep_delta(teams: Teams, deltas=C.SWEEP_DELTA) -> list[dict]:
    """Dieselben Mannschaften bei verschiedenem Remisanteil: Spielwert, A zuerst, B zuerst (beide frei)."""
    rows = []
    for d in deltas:
        g = game_for(teams, d)
        rows.append({"delta": d, "mean": g.value, "a_first": g.a_first.value, "b_first": g.b_first.value})
    return rows


def rule_table(teams: Teams, delta: float) -> list[dict]:
    """Alle neun Regelpaare (A, B) für dieselben Mannschaften: Spielwert und Wissensstufen für A."""
    table = A.outcome_table(teams.a, teams.b, delta)
    rows = []
    for ra in C.RULES:
        for rb in C.RULES:
            g = A.solve_game(table, ra, rb)
            rows.append({"rule_a": ra, "rule_b": rb, "value": g.value, "a_first": g.a_first.value, "b_first": g.b_first.value,
                         "count_a": len(g.lineups_a), "count_b": len(g.lineups_b)})
    return rows


# --- Verdikte --------------------------------------------------------------------------------------------------------------------------

def verdict_levels(game: A.Game, stage: str) -> tuple[str, str]:
    """Kernfrage 1: Wert für A in den drei Wissensstufen und was Wissen verändert; nennt die gewählte Stufe."""
    gain = knowledge_gain(game)
    sim, af, bf = game.value, game.a_first.value, game.b_first.value
    if gain["a_loses_if_seen"] <= SADDLE_TOL and gain["a_gains_if_seeing"] <= SADDLE_TOL:
        return "info", (f"Wert für A in allen drei Wissensstufen {pct(sim)}: Es gibt einen Sattelpunkt, eine Aufstellung je Seite, bei der keine Seite etwas gewinnt, wenn sie die Aufstellung der anderen kennt. "
                        "Hier ändert das Wissen nichts.")
    text = (f"Wert für A: **gleichzeitig {pct(sim)}**, wenn A zuerst aufstellt und B sie sieht **{pct(af)}**, wenn B zuerst aufstellt und A sie sieht **{pct(bf)}**. "
            f"Kennt B die Aufstellung von A, verliert A {pp(gain['a_loses_if_seen'])} gegenüber dem Spielwert; kennt A die von B, gewinnt A {pp(gain['a_gains_if_seeing'])}. ")
    if game.closed_form:
        return "success", text + f"Beide Seiten dürfen jede Aufstellung wählen: der Spielwert ist das Mittel über alle Paarungen ({pct(game.pair_mean)}), die Gleichverteilung ist ein Gleichgewicht."
    return "info", text + "Eine Seite ist durch die Regel eingeschränkt: der Spielwert kommt hier aus dem linearen Programm und ist nicht mehr das Mittel der Paarungen."


def verdict_rules(rows: list[dict]) -> tuple[str, str]:
    """Kernfrage 2: Spannweite des Spielwerts über die neun Regelpaare; nennt die beiden Extreme."""
    best = max(rows, key=lambda r: r["value"])
    worst = min(rows, key=lambda r: r["value"])
    free = next(r for r in rows if r["rule_a"] == C.RULE_FREE and r["rule_b"] == C.RULE_FREE)
    span = best["value"] - worst["value"]
    text = (f"Über die neun Regelpaare liegt der Spielwert für A zwischen **{pct(worst['value'])}** (A: {worst['rule_a']}, B: {worst['rule_b']}) und **{pct(best['value'])}** "
            f"(A: {best['rule_a']}, B: {best['rule_b']}), eine Spannweite von {de(100.0 * span)} Prozentpunkten; ohne Regel (beide frei) sind es {pct(free['value'])}.")
    return ("success" if span > 1e-9 else "info"), text


def verdict_sweep_n(rows: list[dict]) -> tuple[str, str]:
    """Messreihe über n: nennt Spielwert und die beiden Wissenswerte bei kleinstem und größtem n."""
    first, last = rows[0], rows[-1]
    return "info", (f"Bei n = {first['n']} Brettern: Spielwert {pct(first['mean'])}, A zuerst {pct(first['a_first'])}, B zuerst {pct(first['b_first'])}. "
                    f"Bei n = {last['n']}: Spielwert {pct(last['mean'])}, A zuerst {pct(last['a_first'])}, B zuerst {pct(last['b_first'])}. "
                    f"Abstand zwischen A zuerst und B zuerst: {pp(first['b_first'] - first['a_first'])} bei n = {first['n']}, {pp(last['b_first'] - last['a_first'])} bei n = {last['n']}.")


def verdict_sweep_gap(rows: list[dict]) -> tuple[str, str]:
    first, last = rows[0], rows[-1]
    return "info", (f"Ohne Vorsprung ({first['gap']} Elo) liegt der Spielwert bei {pct(first['mean'])}, A zuerst bei {pct(first['a_first'])}; bei {last['gap']} Elo Vorsprung je Spieler "
                    f"bei {pct(last['mean'])}, A zuerst bei {pct(last['a_first'])}, B zuerst bei {pct(last['b_first'])}.")


def verdict_sweep_delta(rows: list[dict]) -> tuple[str, str]:
    first, last = rows[0], rows[-1]
    return "info", (f"Bei Remisanteil {de(first['delta'], 1)} liegt der Spielwert bei {pct(first['mean'])} (A zuerst {pct(first['a_first'])}), bei {de(last['delta'], 1)} bei {pct(last['mean'])} "
                    f"(A zuerst {pct(last['a_first'])}).")


def verdict_probe(res: dict) -> tuple[str, str]:
    text = (f"{de_int(res['n'])} nachgespielte Mannschaftskämpfe: Auszahlung an A {pct(res['freq'])}, exakt {pct(res['exact'])} "
            f"(Band ±{C.MC_SIGMAS:.0f} Standardfehler = ±{pp(C.MC_SIGMAS * res['se'])}).")
    return ("success", text + " Die Häufigkeit liegt im Band.") if res["inside"] else ("warning", text + " Die Häufigkeit liegt außerhalb des Bandes.")


def verdict_gegenprobe(g: dict) -> tuple[str, str]:
    ok = abs(g["lp_value"] - g["mean"]) < LP_CHECK_TOL and abs(g["lower"] - g["upper"]) < LP_CHECK_TOL
    text = (f"Matrix über alle {de_int(g['size'])} x {de_int(g['size'])} Aufstellungen, lineares Programm: Wert {pct(g['lp_value'], 4)}; Mittel über die Paarungen {pct(g['mean'], 4)}; "
            f"Zertifikat aus der Matrix {pct(g['lower'], 4)} bis {pct(g['upper'], 4)}. ")
    text += "Beide Werte stimmen überein." if ok else "Die Werte weichen ab."
    return ("success" if ok else "warning"), text
