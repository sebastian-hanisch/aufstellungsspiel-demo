"""Szenario: zwei synthetische Mannschaften als Elo-Listen (keine realen Vereine, keine realen Wertungen).

Eine Mannschaft ist eine absteigend sortierte Liste von Elo-Zahlen; der Spieler mit Index 0 ist der stärkste (Wertungsreihenfolge: Brett 1 bis Brett n)."""

import re
from dataclasses import dataclass

import afs_constants as C


@dataclass(frozen=True)
class Teams:
    a: tuple[float, ...]
    b: tuple[float, ...]

    @property
    def n(self) -> int:
        return len(self.a)


def parse_elo_list(text: str) -> tuple[tuple[int, ...] | None, str | None]:
    """Liest eine Liste ganzer Elo-Zahlen („2700, 2650 2600“) und sortiert sie absteigend.

    Rückgabe (Liste, None) oder (None, Fehlermeldung). Erlaubt sind C.N_MIN bis C.N_MAX Zahlen im Bereich C.ELO_MIN bis C.ELO_MAX."""
    parts = [p for p in re.split(r"[,;\s]+", (text or "").strip()) if p]
    if not parts:
        return None, "Die Liste ist leer."
    values = []
    for p in parts:
        if not re.fullmatch(r"\d{1,5}", p):
            return None, f"„{p}“ ist keine ganze Zahl."
        values.append(int(p))
    if not C.N_MIN <= len(values) <= C.N_MAX:
        return None, f"{len(values)} Zahlen: erlaubt sind {C.N_MIN} bis {C.N_MAX}."
    bad = [v for v in values if not C.ELO_MIN <= v <= C.ELO_MAX]
    if bad:
        return None, f"{bad[0]} liegt außerhalb von {C.ELO_MIN} bis {C.ELO_MAX}."
    return tuple(sorted(values, reverse=True)), None


def make_teams(elo_a: str, elo_b: str) -> tuple[Teams | None, str | None]:
    """Beide Listen lesen; beide müssen gleich lang sein (ein Spieler je Brett)."""
    a, err = parse_elo_list(elo_a)
    if err:
        return None, f"Mannschaft A: {err}"
    b, err = parse_elo_list(elo_b)
    if err:
        return None, f"Mannschaft B: {err}"
    if len(a) != len(b):
        return None, f"A hat {len(a)} und B hat {len(b)} Spieler: beide Mannschaften brauchen gleich viele (ein Spieler je Brett)."
    return Teams(tuple(float(x) for x in a), tuple(float(x) for x in b)), None


def generated_teams(n: int, gap: float = C.DEFAULT_GAP, spread: float | None = None) -> Teams:
    """Erzeugte Mannschaften der Messreihen: A im Abstand SWEEP_STEP um SWEEP_CENTER (n = 4: 2700, 2650, 2600, 2550), B jeweils `gap` Elo darunter.

    Mit `spread` liegen bester und schlechtester Spieler von A genau `spread` Elo auseinander (Abstand spread / (n − 1)); dann hängt die Spannweite nicht an n."""
    step = C.SWEEP_STEP if spread is None else spread / (n - 1)
    a = tuple(C.SWEEP_CENTER + step * ((n - 1) / 2 - i) for i in range(n))
    return Teams(a, tuple(x - gap for x in a))


def elo_text(values) -> str:
    return ", ".join(str(int(round(v))) for v in values)
