"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets."""

# --- Mannschaften ---------------------------------------------------------------------------------------------------------------------
N_MIN, N_MAX, DEFAULT_N = 2, 8, 4              # Bretter; 8! = 40.320 Paarungen sind die Grenze der Aufzählung in der App
ELO_MIN, ELO_MAX = 1000, 3000                  # erlaubter Bereich einer Elo-Zahl in den Eingabefeldern
DELTA_MIN, DELTA_MAX, DEFAULT_DELTA = 0.0, 1.0, 0.2   # Remisanteil: so viel Wahrscheinlichkeit liegt auf Remis, höchstens 2 · min(e, 1 − e)
DEFAULT_ELO_A = "2700, 2650, 2600, 2550"
DEFAULT_ELO_B = "2650, 2600, 2550, 2500"

# --- Regeln und Wissensstufen ---------------------------------------------------------------------------------------------------------
RULE_FREE = "Frei: jede Aufstellung"
RULE_NEAR = "Höchstens 1 Brett Abweichung"
RULE_FIXED = "Feste Wertungsreihenfolge"
RULES = (RULE_FREE, RULE_NEAR, RULE_FIXED)
DEFAULT_RULE = RULE_FREE
STAGE_SIM = "Gleichzeitig (verdeckt)"
STAGE_A = "A stellt zuerst auf, B sieht sie"
STAGE_B = "B stellt zuerst auf, A sieht sie"
STAGES = (STAGE_SIM, STAGE_A, STAGE_B)
DEFAULT_STAGE = STAGE_SIM

# --- Messreihen ------------------------------------------------------------------------------------------------------------------------
GEGENPROBE_N_MAX = 5                           # bis n = 5 stellt die App die volle Matrix über alle n! Aufstellungen auf (120 x 120)
SWEEP_N = tuple(range(2, 9))                   # Bretterzahlen der Messreihe „größere n“
SWEEP_DELTA = (0.0, 0.2, 0.4, 0.6, 0.8, 1.0)
SWEEP_GAP = (0, 25, 50, 75, 100, 150, 200)     # Elo-Vorsprung von A je Spieler in der Messreihe über den Stärkeunterschied
SWEEP_CENTER = 2625                            # Mitte der erzeugten Mannschaft A (n = 4 ergibt 2700, 2650, 2600, 2550)
SWEEP_STEP = 50                                # Elo-Abstand zwischen den Spielern einer erzeugten Mannschaft
SWEEP_SPREAD = 150                             # feste Spannweite (bester minus schlechtester Spieler von A) der zweiten Messreihe über n; bei n = 4 gleich 3 · SWEEP_STEP
DEFAULT_GAP = 50
MC_N = 4000                                    # nachgespielte Mannschaftskämpfe der Probe
MC_SEED = 100000                               # fester Zufalls-Seed der Probe (unabhängig vom Seed der Seitenleiste)
MC_SIGMAS = 3.0                                # Breite des Bandes der Probe in Standardfehlern (App); die Tests nehmen 4,5
SEED_MAX, DEFAULT_SEED = 999999, 35

# --- Reiter Repertoire (alle Zahlen erfunden, nur zur Anschauung) -------------------------------------------------------------------------
REP_BASE_EQUAL = "Drei gleich gute Eröffnungen"
REP_BASE_UNEQUAL = "Drei unterschiedlich gute Eröffnungen"
REP_BASE_BEST = "Eine Eröffnung ist klar die beste"
REP_BASES = (REP_BASE_EQUAL, REP_BASE_UNEQUAL, REP_BASE_BEST)
DEFAULT_REP_BASE = REP_BASE_UNEQUAL
REP_Q = {REP_BASE_EQUAL: (0.52, 0.52, 0.52), REP_BASE_UNEQUAL: (0.58, 0.54, 0.50), REP_BASE_BEST: (0.62, 0.52, 0.48)}
REP_H_MIN, REP_H_MAX, DEFAULT_REP_H = 0.0, 0.2, 0.08   # Abschlag, wenn die Gegenvorbereitung genau diese Eröffnung trifft
REP_OPENINGS = ("Eröffnung 1", "Eröffnung 2", "Eröffnung 3")
REP_PREPS = ("Vorbereitung auf 1", "Vorbereitung auf 2", "Vorbereitung auf 3")

# --- Farben --------------------------------------------------------------------------------------------------------------------------
COLOR_A = "#2F6B65"
COLOR_B = "#C0602A"
COLOR_LINE_A = "#4c78a8"
COLOR_LINE_B = "#e45756"
COLOR_LINE_C = "#54a24b"
COLOR_BAND = "rgba(150,150,150,0.35)"
COLOR_GRAY = "rgba(150,150,150,0.55)"

_STANDARD = dict(elo_a=DEFAULT_ELO_A, elo_b=DEFAULT_ELO_B, delta=DEFAULT_DELTA, rule_a=DEFAULT_RULE, rule_b=DEFAULT_RULE, stage=DEFAULT_STAGE,
                 seed=DEFAULT_SEED, rep_base=DEFAULT_REP_BASE, rep_h=DEFAULT_REP_H)      # jedes Preset setzt alle Regler (auch Zufalls-Seed und Reiter Repertoire)
EIGHT_A = ", ".join(str(int(SWEEP_CENTER + SWEEP_STEP * ((8 - 1) / 2 - i))) for i in range(8))
EIGHT_B = ", ".join(str(int(SWEEP_CENTER - DEFAULT_GAP + SWEEP_STEP * ((8 - 1) / 2 - i))) for i in range(8))

PRESETS = {
    "Standardfall: A um 50 Elo stärker": dict(_STANDARD),
    "Gleich starke Mannschaften": dict(_STANDARD, elo_a="2700, 2650, 2600, 2550", elo_b="2700, 2650, 2600, 2550"),
    "Gleicher Schnitt, A mit Stars": dict(_STANDARD, elo_a="2800, 2700, 2500, 2400", elo_b="2650, 2650, 2550, 2550"),
    "Stars, A frei, B höchstens 1 Brett": dict(_STANDARD, elo_a="2800, 2700, 2500, 2400", elo_b="2650, 2650, 2550, 2550", rule_b=RULE_NEAR),
    "Beide höchstens 1 Brett": dict(_STANDARD, rule_a=RULE_NEAR, rule_b=RULE_NEAR),
    "Acht Bretter": dict(_STANDARD, elo_a=EIGHT_A, elo_b=EIGHT_B),
}
PRESET_HELP = {
    "Standardfall: A um 50 Elo stärker": "Vier Bretter, jeder Spieler von A hat 50 Elo mehr als sein Gegenstück bei B, Remisanteil 0,2, jede Aufstellung erlaubt, beide stellen gleichzeitig und verdeckt auf.",
    "Gleich starke Mannschaften": "Beide Mannschaften mit denselben vier Elo-Zahlen: der Spielwert ist genau 50 %; wer zuerst aufstellt und gesehen wird, liegt darunter, wer die Aufstellung des anderen kennt, darüber.",
    "Gleicher Schnitt, A mit Stars": "A hat zwei sehr starke und zwei schwache Spieler, B vier mittlere; beide im Schnitt 2600 und spiegelbildlich um 2600 verteilt (daran liegt der Spielwert 50 %, nicht am Schnitt allein). Jede Aufstellung erlaubt.",
    "Stars, A frei, B höchstens 1 Brett": "Wie „Gleicher Schnitt, A mit Stars“, aber B darf nur um höchstens ein Brett von der Wertungsreihenfolge abweichen, A ist frei.",
    "Beide höchstens 1 Brett": "Standardfall, aber beide Mannschaften dürfen nur um höchstens ein Brett von der Wertungsreihenfolge abweichen (bei vier Brettern 5 von 24 Aufstellungen).",
    "Acht Bretter": "Acht Bretter, Spieler im Abstand von 50 Elo (A: 2800 bis 2450, B jeweils 50 weniger): 40.320 Paarungen werden aufgezählt.",
}
