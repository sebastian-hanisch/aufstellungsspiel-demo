"""Kern der Demo (numpy, scipy): Brettwahrscheinlichkeiten, Mannschaftsmatch durch Faltung, Paarungen, erlaubte Aufstellungen, Auszahlungsmatrix,
Wissensstufen und das lineare Programm als Gegenprobe.

Modell. Zwei Mannschaften mit je n Spielern stellen ihre Spieler auf n Bretter. Auf einem Brett spielt der A-Spieler mit Elo ra gegen den B-Spieler mit Elo rb.
Elo-Erwartung e = 1 / (1 + 10^((rb − ra)/400)); Remisanteil δ, je Brett auf 2·min(e, 1 − e) gekappt: Sieg e − r/2, Remis r, Niederlage 1 − e − r/2 mit r = min(δ, 2·min(e, 1 − e)).
Brettpunkte 1 / ½ / 0, gezählt in Halbpunkten 2 / 1 / 0. Mannschaftsmatch: A siegt bei mehr als n Halbpunkten, Remis bei genau n. Auszahlung an A = P(Sieg) + ½·P(Remis),
exakt durch Faltung der n Brettverteilungen. Die Auszahlung hängt nur davon ab, welcher A-Spieler gegen welchen B-Spieler spielt (die Paarung), nicht von der Brettnummer."""

import itertools
import math
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

import afs_constants as C

LP_TOL = 1e-9
CHUNK = 60000          # Zeilen je Faltungsschritt: begrenzt den Speicher (60.000 x 17 Verteilungswerte)


# --- Brett ------------------------------------------------------------------------------------------------------------------------------

def elo_expectation(ra, rb):
    """Erwartete Punktzahl des Spielers mit Elo ra gegen rb (Elo-Formel, Skalenfaktor 400)."""
    return 1.0 / (1.0 + 10.0 ** ((np.asarray(rb, float) - np.asarray(ra, float)) / 400.0))


def board_probs(ra: float, rb: float, delta: float) -> tuple[float, float, float]:
    """(P(Niederlage), P(Remis), P(Sieg)) des A-Spielers, geordnet nach seinen Halbpunkten 0, 1, 2.

    Der Remisanteil wird auf 2·min(e, 1 − e) gekappt, damit weder Sieg noch Niederlage negativ werden; die erwartete Punktzahl bleibt e."""
    e = float(elo_expectation(ra, rb))
    r = min(delta, 2.0 * min(e, 1.0 - e))
    return max(1.0 - e - r / 2.0, 0.0), r, max(e - r / 2.0, 0.0)


def outcome_table(a, b, delta: float) -> np.ndarray:
    """Tabelle T[i, k, h]: Wahrscheinlichkeit, dass A-Spieler i gegen B-Spieler k h Halbpunkte holt (h = 0, 1, 2)."""
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    e = elo_expectation(a[:, None], b[None, :])
    r = np.minimum(delta, 2.0 * np.minimum(e, 1.0 - e))
    return np.stack([np.maximum(1.0 - e - r / 2.0, 0.0), r, np.maximum(e - r / 2.0, 0.0)], axis=-1)


# --- Mannschaftsmatch -------------------------------------------------------------------------------------------------------------------

def match_distribution(probs: np.ndarray) -> np.ndarray:
    """Verteilung der Halbpunkte von A über n Bretter: probs hat die Form (R, n, 3), das Ergebnis (R, 2n + 1)."""
    R, n, _ = probs.shape
    dist = np.zeros((R, 2 * n + 1))
    dist[:, 0] = 1.0
    for j in range(n):
        p = probs[:, j, :]
        new = dist * p[:, [0]]
        new[:, 1:] += dist[:, :-1] * p[:, [1]]
        new[:, 2:] += dist[:, :-2] * p[:, [2]]
        dist = new
    return dist


def payoff_from_distribution(dist: np.ndarray) -> np.ndarray:
    """Auszahlung an A: P(mehr als n Halbpunkte) + ½·P(genau n Halbpunkte)."""
    n = (dist.shape[1] - 1) // 2
    return dist[:, n + 1:].sum(axis=1) + 0.5 * dist[:, n]


def result_probabilities(dist: np.ndarray) -> tuple[float, float, float]:
    """(P(Sieg), P(Remis), P(Niederlage)) von A aus der Verteilung einer einzigen Aufstellung (Form (2n + 1,))."""
    n = (len(dist) - 1) // 2
    return float(dist[n + 1:].sum()), float(dist[n]), float(dist[:n].sum())


def board_payoffs(table: np.ndarray, a_idx: np.ndarray, b_idx: np.ndarray) -> np.ndarray:
    """Auszahlung an A für R Aufstellungspaare: a_idx[r, j] und b_idx[r, j] sind die Spieler auf Brett j (Form (R, n))."""
    a_idx = np.asarray(a_idx)
    b_idx = np.asarray(b_idx)
    out = np.empty(a_idx.shape[0])
    for lo in range(0, a_idx.shape[0], CHUNK):
        sl = slice(lo, lo + CHUNK)
        out[sl] = payoff_from_distribution(match_distribution(table[a_idx[sl], b_idx[sl]]))
    return out


def single_distribution(table: np.ndarray, lineup_a, lineup_b) -> np.ndarray:
    """Verteilung der Halbpunkte von A für eine einzige Aufstellung beider Seiten (Form (2n + 1,))."""
    la = np.asarray(lineup_a)[None, :]
    lb = np.asarray(lineup_b)[None, :]
    return match_distribution(table[la, lb])[0]


def single_payoff(table: np.ndarray, lineup_a, lineup_b) -> float:
    return float(payoff_from_distribution(single_distribution(table, lineup_a, lineup_b)[None, :])[0])


# --- Paarungen, Aufstellungen, Matrix ---------------------------------------------------------------------------------------------------

@lru_cache(maxsize=None)
def _all_permutations(n: int) -> np.ndarray:
    return np.array(list(itertools.permutations(range(n))), dtype=np.int64)


def all_permutations(n: int) -> np.ndarray:
    """Alle n! Permutationen in lexikografischer Reihenfolge (Zeile 0 ist die Identität)."""
    return _all_permutations(n)


def pairing_values(table: np.ndarray) -> np.ndarray:
    """Auszahlung an A für jede der n! Paarungen (Zeile r der Permutationen: A-Spieler i spielt gegen B-Spieler σ[i])."""
    n = table.shape[0]
    sigmas = all_permutations(n)
    return board_payoffs(table, np.broadcast_to(np.arange(n), sigmas.shape), sigmas)


def allowed_lineups(n: int, rule: str) -> np.ndarray:
    """Erlaubte Aufstellungen als Zeilen: lineup[j] ist der Spieler (Rang 0 = stärkster) auf Brett j; Zeile 0 ist immer die Wertungsreihenfolge.

    Frei: alle n! Aufstellungen. Höchstens 1 Brett Abweichung: jeder Spieler sitzt höchstens ein Brett von seinem Rang entfernt. Fest: nur die Wertungsreihenfolge."""
    if rule == C.RULE_FIXED:
        return np.arange(n)[None, :]
    perms = all_permutations(n)
    if rule == C.RULE_FREE:
        return perms
    if rule == C.RULE_NEAR:
        return perms[(np.abs(perms - np.arange(n)) <= 1).all(axis=1)]
    raise ValueError(f"unbekannte Regel: {rule}")


def perm_rank(rows: np.ndarray) -> np.ndarray:
    """Lexikografischer Rang jeder Permutation (Zeile) unter allen n!; Zeile r von `all_permutations(n)` hat den Rang r (Lehmer-Code)."""
    R, n = rows.shape
    rank = np.zeros(R, dtype=np.int64)
    for i in range(n - 1):
        rank += (rows[:, i + 1:] < rows[:, [i]]).sum(axis=1) * math.factorial(n - 1 - i)
    return rank


def pairings_of(a_idx: np.ndarray, b_idx: np.ndarray) -> np.ndarray:
    """Paarungen σ (Zeilen) aus den Aufstellungen: σ[Spieler von A auf Brett j] = Spieler von B auf Brett j."""
    sigma = np.empty_like(a_idx)
    np.put_along_axis(sigma, a_idx, b_idx, axis=1)
    return sigma


def payoff_matrix(table: np.ndarray, lineups_a: np.ndarray, lineups_b: np.ndarray, values: np.ndarray | None = None) -> np.ndarray:
    """M[r, c]: Auszahlung an A, wenn A die Aufstellung r und B die Aufstellung c wählt.

    Ohne `values` wird jedes Paar durch Faltung gerechnet. Mit `values` (Auszahlung je Paarung aus `pairing_values`) wird nur nachgeschlagen: das gilt, weil die Auszahlung nur an der Paarung hängt."""
    ra, rb = lineups_a.shape[0], lineups_b.shape[0]
    out = np.empty((ra, rb))
    step = max(1, CHUNK // rb)
    for lo in range(0, ra, step):
        part = lineups_a[lo:lo + step]
        a_idx = np.repeat(part, rb, axis=0)
        b_idx = np.tile(lineups_b, (part.shape[0], 1))
        if values is None:
            pay = board_payoffs(table, a_idx, b_idx)
        else:
            pay = values[perm_rank(pairings_of(a_idx, b_idx))]
        out[lo:lo + step] = pay.reshape(part.shape[0], rb)
    return out


def pairing_of(lineup_a, lineup_b) -> tuple[int, ...]:
    """Die Paarung σ einer Aufstellung: σ[Spieler von A] = Spieler von B auf demselben Brett."""
    sigma = [0] * len(lineup_a)
    for x, y in zip(lineup_a, lineup_b):
        sigma[int(x)] = int(y)
    return tuple(sigma)


# --- Wissensstufen ----------------------------------------------------------------------------------------------------------------------

def a_first(M: np.ndarray) -> tuple[float, int, int]:
    """A legt sich zuerst auf eine Aufstellung fest, B antwortet bestmöglich: (Wert für A, Zeile von A, Antwort-Spalte von B); Gleichstände: kleinster Index."""
    row_min = M.min(axis=1)
    r = int(np.argmax(row_min))
    return float(row_min[r]), r, int(np.argmin(M[r]))


def b_first(M: np.ndarray) -> tuple[float, int, int]:
    """B legt sich zuerst fest, A antwortet bestmöglich: (Wert für A, Spalte von B, Antwort-Zeile von A)."""
    col_max = M.max(axis=0)
    c = int(np.argmin(col_max))
    return float(col_max[c]), c, int(np.argmax(M[:, c]))


def _linprog(c, A_ub, b_ub, A_eq, b_eq, bounds):
    from scipy.optimize import linprog

    res = linprog(c, A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=b_eq, bounds=bounds, method="highs")
    if res.status != 0:
        raise RuntimeError(f"Lineares Programm nicht gelöst: {res.message}")
    return res


def _simplex(p: np.ndarray) -> np.ndarray:
    p = np.clip(p, 0.0, None)
    return p / p.sum()


@dataclass(frozen=True)
class Solution:
    value: float           # Wert des Spiels aus dem Programm von A (max_x min_c)
    x: np.ndarray          # optimale gemischte Strategie von A
    y: np.ndarray          # optimale gemischte Strategie von B
    lower: float           # min_c (xᵀM)_c: was x für A sichert
    upper: float           # max_r (M y)_r: was y zulässt


def solve_zero_sum(M: np.ndarray) -> Solution:
    """Wert und optimale Strategien des Matrixspiels (A maximiert) durch ein lineares Programm (HiGHS) über die kleinere Seite; die andere Strategie sind die Randwerte der Ungleichungen.

    Das Zertifikat `lower`/`upper` kommt aus der Matrix, nicht vom Löser: lower ≤ Wert ≤ upper, bei Optimalität gleich."""
    M = np.asarray(M, float)
    m, k = M.shape
    lo, hi = float(M.min()), float(M.max())
    if hi - lo < 1e-12:
        # Alle Einträge gleich: jede Mischung ist optimal; der Löser meldet bei so flachen Matrizen mitunter „unbekannt“.
        x, y = np.full(m, 1.0 / m), np.full(k, 1.0 / k)
        return Solution(lo, x, y, float((x @ M).min()), float((M @ y).max()))
    scale = hi - lo
    M0 = M
    M = (M - lo) / scale          # auf [0, 1] gebracht: die optimalen Strategien ändern sich dadurch nicht, der Löser rechnet gut konditioniert
    if m <= k:
        # A: max v unter (xᵀM)_c ≥ v für alle c, x in der Wahrscheinlichkeitssimplex
        c = np.zeros(m + 1)
        c[-1] = -1.0
        A_eq = np.zeros((1, m + 1))
        A_eq[0, :m] = 1.0
        res = _linprog(c, np.hstack([-M.T, np.ones((k, 1))]), np.zeros(k), A_eq, [1.0], [(0, None)] * m + [(None, None)])
        x = _simplex(res.x[:m])
        y = _simplex(-np.asarray(res.ineqlin.marginals))
    else:
        # B: min w unter (M y)_r ≤ w für alle r, y in der Wahrscheinlichkeitssimplex
        c = np.zeros(k + 1)
        c[-1] = 1.0
        A_eq = np.zeros((1, k + 1))
        A_eq[0, :k] = 1.0
        res = _linprog(c, np.hstack([M, -np.ones((m, 1))]), np.zeros(m), A_eq, [1.0], [(0, None)] * k + [(None, None)])
        y = _simplex(res.x[:k])
        x = _simplex(-np.asarray(res.ineqlin.marginals))
    return Solution(lo + scale * float(res.x[-1]), x, y, float((x @ M0).min()), float((M0 @ y).max()))


# --- Das Aufstellungsspiel --------------------------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Stage:
    """Eine Wissensstufe: der Wert für A und die dabei gespielten Aufstellungen (reine Strategien; bei „gleichzeitig“ je ein Beispiel)."""
    value: float
    lineup_a: tuple[int, ...]
    lineup_b: tuple[int, ...]


@dataclass(frozen=True)
class Game:
    n: int
    rule_a: str
    rule_b: str
    value: float                 # Spielwert: beide stellen gleichzeitig und verdeckt auf (gemischte Strategien)
    a_first: Stage               # A stellt zuerst auf, B sieht sie und antwortet bestmöglich
    b_first: Stage               # B stellt zuerst auf, A antwortet bestmöglich
    closed_form: bool            # beide frei: Wert = Mittel aller Paarungen, ohne Programm
    pair_mean: float             # Mittel über alle n! Paarungen
    pair_min: float
    pair_max: float
    lineups_a: np.ndarray        # erlaubte Aufstellungen von A (Zeilen)
    lineups_b: np.ndarray
    x: np.ndarray                # optimale gemischte Strategie von A über lineups_a (bei beiden frei: Gleichverteilung)
    y: np.ndarray
    lower: float                 # Zertifikat: was x für A sichert
    upper: float                 # was y zulässt


def solve_game(table: np.ndarray, rule_a: str = C.RULE_FREE, rule_b: str = C.RULE_FREE) -> Game:
    """Das Aufstellungsspiel mit den Regeln beider Seiten.

    Beide frei: Die Matrix M[pa, pb] = f(Paarung von pa und pb) ist über der Permutationsgruppe zirkulant. Setzt A die Gleichverteilung über alle Aufstellungen ein, trifft jede
    Aufstellung von B im Mittel jede Paarung genau einmal (und umgekehrt): beide sichern das Mittel f̄ aller Paarungen, also ist der Spielwert f̄ und die Gleichverteilung ein Gleichgewicht.
    Wer zuerst aufstellt, verliert nichts durch die Reihenfolge der eigenen Aufstellung: der Antwortende erreicht jede Paarung, also das Minimum (A zuerst) bzw. Maximum (B zuerst) über alle Paarungen.
    Sonst (mindestens eine Seite eingeschränkt) ist die Matrix nicht mehr zirkulant: Aufstellen und Lineares Programm."""
    n = table.shape[0]
    la = allowed_lineups(n, rule_a)
    lb = allowed_lineups(n, rule_b)
    f = pairing_values(table)
    mean, lo, hi = float(f.mean()), float(f.min()), float(f.max())
    if rule_a == C.RULE_FREE and rule_b == C.RULE_FREE:
        perms = all_permutations(n)
        sigma_lo = perms[int(np.argmin(f))]                    # Paarung mit der kleinsten Auszahlung: B antwortet auf jede Aufstellung von A so
        sigma_hi = perms[int(np.argmax(f))]
        ident = tuple(range(n))
        stage_a = Stage(lo, ident, tuple(int(v) for v in sigma_lo))       # A stellt in Wertungsreihenfolge auf (jede Aufstellung ist gleich gut), B antwortet
        stage_b = Stage(hi, tuple(int(v) for v in np.argsort(sigma_hi)), ident)
        x = np.full(len(la), 1.0 / len(la))
        y = np.full(len(lb), 1.0 / len(lb))
        return Game(n, rule_a, rule_b, mean, stage_a, stage_b, True, mean, lo, hi, la, lb, x, y, mean, mean)
    M = payoff_matrix(table, la, lb, f)
    va, ra, ca = a_first(M)
    vb, cb, rb = b_first(M)
    sol = solve_zero_sum(M)
    return Game(n, rule_a, rule_b, sol.value, Stage(va, tuple(int(v) for v in la[ra]), tuple(int(v) for v in lb[ca])),
                Stage(vb, tuple(int(v) for v in la[rb]), tuple(int(v) for v in lb[cb])), False, mean, lo, hi, la, lb, sol.x, sol.y, sol.lower, sol.upper)


# --- Nachspielen ------------------------------------------------------------------------------------------------------------------------

def play_match(table: np.ndarray, lineup_a, lineup_b, rng) -> tuple[int, ...]:
    """Spielt einen Mannschaftskampf Brett für Brett: Halbpunkte von A je Brett (0, 1, 2); `rng` ist ein SplitMix64."""
    out = []
    for i, k in zip(lineup_a, lineup_b):
        p0, p1, _ = table[int(i), int(k)]
        u = rng.random()
        out.append(0 if u < p0 else (1 if u < p0 + p1 else 2))
    return tuple(out)


def match_outcome(halfpoints) -> str:
    """„Sieg“, „Remis“ oder „Niederlage“ aus Sicht von A nach Halbpunkten über n Bretter."""
    n = len(halfpoints)
    s = sum(halfpoints)
    return "Sieg" if s > n else ("Remis" if s == n else "Niederlage")


def payoff_of_outcome(outcome: str) -> float:
    return {"Sieg": 1.0, "Remis": 0.5, "Niederlage": 0.0}[outcome]


def sample_lineups(game: Game, stage: str, rng) -> tuple[tuple[int, ...], tuple[int, ...]]:
    """Die Aufstellungen, die die Wissensstufe für einen Kampf liefert: reine Strategien bei „zuerst“, bei „gleichzeitig“ je eine Ziehung aus den optimalen Mischungen."""
    if stage == C.STAGE_A:
        return game.a_first.lineup_a, game.a_first.lineup_b
    if stage == C.STAGE_B:
        return game.b_first.lineup_a, game.b_first.lineup_b
    if game.closed_form:
        la, lb = list(range(game.n)), list(range(game.n))
        rng.shuffle(la)
        rng.shuffle(lb)
        return tuple(la), tuple(lb)
    ia = rng.choice(game.x)
    ib = rng.choice(game.y)
    return tuple(int(v) for v in game.lineups_a[ia]), tuple(int(v) for v in game.lineups_b[ib])


def replay(table: np.ndarray, game: Game, stage: str, n_matches: int, seed: int) -> dict:
    """Spielt `n_matches` Mannschaftskämpfe der Wissensstufe nach und gibt die Häufigkeit der Auszahlung (Sieg 1, Remis ½) mit Standardfehler zurück."""
    from afs_rng import SplitMix64

    rng = SplitMix64(seed)
    total = 0.0
    sq = 0.0
    for _ in range(n_matches):
        la, lb = sample_lineups(game, stage, rng)
        pay = payoff_of_outcome(match_outcome(play_match(table, la, lb, rng)))
        total += pay
        sq += pay * pay
    mean = total / n_matches
    var = max(sq / n_matches - mean * mean, 0.0)
    return {"n": n_matches, "freq": mean, "se": (var / n_matches) ** 0.5}
