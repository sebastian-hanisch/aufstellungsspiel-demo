"""Aufstellungsspiel: wer sieht wessen Aufstellung? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Stück der Linie „Wettbewerbsverzerrung erklärt“: zwei Mannschaften stellen ihre Spieler auf Bretter; die Auszahlung hängt nur an der Paarung, der Spielwert ist bei freier Aufstellung
das Mittel über alle Paarungen, Wissen und Regeln verschieben ihn. Aufbau nach DEMO-PLAYBOOK.md (§2). Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import afs_algorithm as A
import afs_constants as C
import afs_evaluation as E
import afs_repertoire as R
from afs_layout import dunkles_design, kopf_css
from afs_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    randomize_seed,
    sidebar_presets,
    sync_query_params,
)
from afs_scenario import make_teams
from afs_visualization import (
    build_board_probs,
    build_levels,
    build_match_distribution,
    build_matrix_heatmap,
    build_pairing_histogram,
    build_repertoire_heatmap,
    build_rule_heatmap,
    build_strategy_bars,
    build_sweep,
)

st.set_page_config(page_title="Aufstellungsspiel: wer sieht wessen Aufstellung? – Sebastian Hanisch", layout="wide")

RULE_HELP = {
    C.RULE_FREE: "Jede der n! Aufstellungen ist erlaubt.",
    C.RULE_NEAR: "Der Spieler mit Rang i darf nur auf den Brettern i − 1, i und i + 1 sitzen (Rang 1 = stärkster Spieler der Mannschaft). Bei vier Brettern sind das 5 von 24 Aufstellungen.",
    C.RULE_FIXED: "Nur die Wertungsreihenfolge: der stärkste Spieler an Brett 1, der zweitstärkste an Brett 2 und so weiter. Es gibt nichts zu wählen.",
}
STAGE_HELP = {
    C.STAGE_SIM: "Beide stellen verdeckt auf, keine Seite kennt die Aufstellung der anderen. Der Wert ist der Spielwert (gemischte Strategien).",
    C.STAGE_A: "A legt eine Aufstellung fest, B sieht sie und antwortet mit der für B besten. Der Wert ist das Beste, was A gegen diese Antwort erreichen kann.",
    C.STAGE_B: "B legt eine Aufstellung fest, A sieht sie und antwortet mit der für A besten. Der Wert ist das Beste, was B gegen diese Antwort erreichen kann, aus Sicht von A.",
}
SHORT_STAGE = {C.STAGE_A: "A zuerst (B sieht sie)", C.STAGE_SIM: "gleichzeitig", C.STAGE_B: "B zuerst (A sieht sie)"}


@st.cache_data(show_spinner=False)
def _analysis(settings):
    return E.analyse(settings)


@st.cache_data(show_spinner=False)
def _rule_table(a, b, delta):
    return E.rule_table(E.Settings(a=a, b=b).teams, delta)


@st.cache_data(show_spinner=False)
def _sweep_n(delta, gap, spread):
    return E.sweep_n(delta, gap, spread=spread)


@st.cache_data(show_spinner=False)
def _sweep_gap(n, delta):
    return E.sweep_gap(n, delta)


@st.cache_data(show_spinner=False)
def _sweep_delta(a, b):
    return E.sweep_delta(E.Settings(a=a, b=b).teams)


@st.cache_data(show_spinner=False)
def _gegenprobe(settings):
    return E.gegenprobe(E.analyse(settings))


@st.cache_data(show_spinner=False)
def _probe(settings, stage):
    return E.probe(E.analyse(settings), stage)


@st.cache_data(show_spinner=False)
def _repertoire(base, h):
    return R.analyse_repertoire(base, h)


@st.cache_data(show_spinner=False)
def _sweep_h(base):
    return R.sweep_h(base)


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in afs_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("♟️ Aufstellungsspiel: wer sieht wessen Aufstellung?")
st.markdown(
    """
**Zwei Mannschaften stellen ihre n Spieler auf n Bretter, ohne die Aufstellung der anderen zu kennen: Wie viel ist gutes Aufstellen wert, und was ändern Regeln und Wissen?** Die Demo rechnet das Mannschaftsmatch
exakt aus den Elo-Zahlen und einem Remisanteil und zeigt drei Dinge. Erstens hängt die Auszahlung nur davon ab, **wer gegen wen** spielt, nicht auf welchem Brett. Zweitens ist bei **freier Aufstellung**
zufälliges Aufstellen ein Gleichgewicht und der Spielwert das Mittel über alle Paarungen; ein lineares Programm dient nur als Gegenprobe. Drittens können **Wissen** (wer sieht wessen Aufstellung) und **Regeln**
(nur kleine Abweichungen von der Wertungsreihenfolge) den Wert verschieben: bei vier Brettern, den gemessenen Mannschaften und den Remisanteilen 0,2 und 0,6 verschiebt Wissen ihn um 0,62 bis 1,73 Prozentpunkte, die Regel in 8 von 12 Fällen um 0,23 bis 0,86 und in 4 gar nicht. Der Reiter **Repertoire** zeigt dasselbe Matrixspiel als Eröffnung gegen Gegenvorbereitung.
Alles mit erfundenen Mannschaften und Annahmen, keine realen Vereine, keine realen Wertungen.

Weiter unten: **❓ Kernfragen**, die **🔬 Experimente**, **🔍 Gegenprobe**, **🚧 Wo die Annahmen enden** und der Expander **📐 Mathematische Formulierung**.
"""
)

with st.expander("So funktioniert das Aufstellungsspiel", expanded=True):
    st.markdown(
        """
1. **Brett:** Auf jedem Brett spielt ein Spieler von A gegen einen von B. Aus den Elo-Zahlen folgt die Erwartung *e* des A-Spielers; ein fester **Remisanteil δ** (je Brett auf 2·min(*e*, 1 − *e*) gekappt) macht daraus Sieg, Remis und Niederlage mit der erwarteten Punktzahl *e*.
2. **Mannschaftsmatch:** Gezählt werden Brettpunkte (1, ½, 0). Wer mehr Brettpunkte hat, gewinnt das Match, bei Gleichstand ist es Remis. Die **Auszahlung an A** ist P(Sieg) + ½ · P(Remis), exakt durch Faltung der Brettverteilungen.
3. **Aufstellung:** Jede Mannschaft ordnet ihre Spieler den Brettern zu (n! Möglichkeiten). Zählt nur, wer gegen wen spielt, gibt es n! **Paarungen**; jede Aufstellung beider Seiten ergibt eine davon.
4. **Wissen und Regeln:** Stellen beide gleichzeitig und verdeckt auf, entscheidet der **Spielwert**. Stellt eine Seite zuerst auf und die andere sieht es, antwortet diese mit der besten Paarung. Eine **Regel** kann erlaubte Aufstellungen beschränken.
5. **Was gemessen wird:** der Wert für A bei den drei Wissensstufen und neun Regelpaaren, exakt; geprüft gegen die Aufzählung aller Brettausgänge, ein lineares Programm über die volle Matrix und ein Nachspielen mit dem Zufallsgenerator der Demo.
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**♟️ Mannschaften** (gilt für den ersten Reiter)")
    elo_a = st.text_input("Elo-Zahlen Mannschaft A", key="elo_a_input", help=f"{C.N_MIN} bis {C.N_MAX} ganze Zahlen von {C.ELO_MIN} bis {C.ELO_MAX}, mit Komma getrennt. Die App sortiert absteigend: der erste Spieler ist an Brett 1 der Wertungsreihenfolge.")
    elo_b = st.text_input("Elo-Zahlen Mannschaft B", key="elo_b_input", help="Gleich viele Zahlen wie bei A (ein Spieler je Brett).")
    delta = st.slider("Remisanteil δ", *bounds("delta_slider"), key="delta_slider", step=0.05, format="%.2f",
                      help="So viel Wahrscheinlichkeit liegt je Brett auf Remis, höchstens 2·min(e, 1 − e) (dann ist ein Sieg des Schwächeren oder Stärkeren nicht mehr negativ). Die erwartete Punktzahl bleibt e.")
    st.markdown("**📜 Regeln der Aufstellung**")
    rule_a = st.selectbox("Regel für A", C.RULES, key="rule_a_select", help="Welche Aufstellungen A wählen darf.")
    st.caption(RULE_HELP[rule_a])
    rule_b = st.selectbox("Regel für B", C.RULES, key="rule_b_select", help="Welche Aufstellungen B wählen darf.")
    st.caption(RULE_HELP[rule_b])
    st.markdown("**👁️ Wissen**")
    stage = st.selectbox("Wissensstufe", C.STAGES, key="stage_select", help="Wer sieht wessen Aufstellung, bevor er sich festlegt. Bestimmt die Kennzahl oben und den gespielten Kampf.")
    st.caption(STAGE_HELP[stage])
    st.markdown("**🎲 Zufall**")
    seed = st.number_input("Zufalls-Seed", *bounds("seed_input"), key="seed_input", step=1, help="Bestimmt den gespielten Kampf (und bei „gleichzeitig“ die gezogenen Aufstellungen); die Probe hat einen festen Zufalls-Seed.")
    st.button("🎲 Neuen Kampf würfeln", width="stretch", on_click=randomize_seed)
    st.markdown("**📖 Repertoire** (gilt für den zweiten Reiter)")
    rep_base = st.selectbox("Stärke der Eröffnungen", C.REP_BASES, key="rep_base_select", help="Erfundene Grundwerte: Wie gut jede der drei Eröffnungen ohne Gegenvorbereitung ist.")
    rep_h = st.slider("Abschlag h bei Treffer der Vorbereitung", *bounds("rep_h_slider"), key="rep_h_slider", step=0.01, format="%.2f",
                      help="Um so viel sinkt die erwartete Punktzahl von A, wenn B sich genau auf die gewählte Eröffnung vorbereitet hat (erfunden).")

sync_query_params({"elo_a_input": elo_a, "elo_b_input": elo_b, "delta_slider": float(delta), "rule_a_select": rule_a, "rule_b_select": rule_b, "stage_select": stage,
                   "seed_input": int(seed), "rep_base_select": rep_base, "rep_h_slider": float(rep_h)})

teams, error = make_teams(elo_a, elo_b)
tab_game, tab_rep = st.tabs(["♟️ Aufstellungsspiel", "📖 Repertoire"])

# =================================================================================================================================================
# Reiter 1: Aufstellungsspiel
# =================================================================================================================================================
with tab_game:
    if error:
        st.error(f"Die Eingabe ist nicht lesbar. {error}")
        st.stop()
    settings = E.Settings(a=teams.a, b=teams.b, delta=float(delta), rule_a=rule_a, rule_b=rule_b, stage=stage, seed=int(seed), rep_base=rep_base, rep_h=float(rep_h))
    n = teams.n
    with st.spinner(f"Rechne alle {E.de_int(len(A.all_permutations(n)))} Paarungen und die Regeln (bei n = 7 und 8 einige Sekunden) …"):
        an = _analysis(settings)
    g = an.game
    st.caption(f"Wertungsreihenfolge (absteigend sortiert): A {', '.join(str(int(x)) for x in teams.a)}; B {', '.join(str(int(x)) for x in teams.b)}.")

    st.markdown("## 🎯 Ergebnis")
    st.caption(
        "Abgrenzung: [`nullsummenspiel-demo`](https://github.com/sebastian-hanisch/nullsummenspiel-demo) rechnet beliebige Matrixspiele mit linearem Programm (Kulisse Verlader und Kontrolleur, gemischte Strategien gegen einen mitdenkenden Gegner). "
        "Hier entsteht die Matrix aus Elo-Zahlen und Brettmatch, der Wert ist bei freier Aufstellung geschlossen (Mittel über die Paarungen), und gefragt wird nach Wissen und Regeln. "
        "[`hungarian-demo`](https://github.com/sebastian-hanisch/hungarian-demo) ordnet Paare zu, um eine Summe zu minimieren; hier zählt die Wahrscheinlichkeit, mehr Brettpunkte zu holen."
    )
    chosen = E.stage_value(g, stage)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric(f"Wert für A: {SHORT_STAGE[stage]}", E.pct(chosen), delta=f"{E.spp(chosen - 0.5)} gegen 50 %", delta_color="off")
    m2.metric("Gleichzeitig (Spielwert)", E.pct(g.value), delta="gemischte Strategien", delta_color="off")
    m3.metric("A zuerst, B sieht sie", E.pct(g.a_first.value), delta=f"{E.spp(g.a_first.value - g.value)} gegen Spielwert", delta_color="off")
    m4.metric("B zuerst, A sieht sie", E.pct(g.b_first.value), delta=f"{E.spp(g.b_first.value - g.value)} gegen Spielwert", delta_color="off")
    st.plotly_chart(build_levels([g.a_first.value, g.value, g.b_first.value], ["A zuerst", "gleichzeitig", "B zuerst"]), width="stretch", key="levels_chart")
    st.caption("Wert für A (Auszahlung = P(Sieg) + ½ · P(Remis)) in den drei Wissensstufen bei den gewählten Regeln; die Achse zeigt nur den Bereich der drei Werte.")

    st.markdown("### Schritt 1: ein Brett")
    st.caption("Beide Mannschaften in Wertungsreihenfolge: Brett i mit dem i-stärksten Spieler jeder Seite.")
    ident = tuple(range(n))
    rows = E.board_rows(an.table, teams, ident, ident)
    st.plotly_chart(build_board_probs(rows), width="stretch", key="board_chart")
    st.dataframe(
        [{"Brett": r["Brett"], "Elo A": r["Elo A"], "Elo B": r["Elo B"], "Erwartung A (%)": 100.0 * r["Erwartung A"], "Sieg A (%)": 100.0 * r["Sieg A"], "Remis (%)": 100.0 * r["Remis"], "Sieg B (%)": 100.0 * r["Sieg B"]} for r in rows],
        hide_index=True, width="stretch",
        column_config={c: st.column_config.NumberColumn(format="%.1f %%") for c in ("Erwartung A (%)", "Sieg A (%)", "Remis (%)", "Sieg B (%)")},
    )
    st.caption(f"Erwartung e = 1 / (1 + 10^((Elo B − Elo A) / 400)); Remisanteil δ = {E.de(settings.delta)}, je Brett auf 2·min(e, 1 − e) gekappt.")

    st.markdown("### Schritt 2: das Mannschaftsmatch")
    st.plotly_chart(build_match_distribution(an.ident_dist, n), width="stretch", key="match_chart")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("A gewinnt das Match", E.pct(an.ident_win))
    c2.metric("Remis", E.pct(an.ident_draw))
    c3.metric("B gewinnt das Match", E.pct(an.ident_loss))
    c4.metric("Auszahlung an A", E.pct(an.ident_payoff), delta="Sieg + ½ Remis", delta_color="off")
    st.caption("Beide in Wertungsreihenfolge. Die Verteilung der Brettpunkte von A entsteht durch Faltung der n Brettverteilungen; grün: A siegt, grau: Remis, orange: B siegt.")

    st.markdown("### Schritt 3: die Paarung zählt, nicht die Bretternummer")
    pr = E.pairing_examples(an)
    st.dataframe(
        [{"Fall": r["Fall"], "Paarung (A-Rang–B-Rang)": r["Paarung"], "Auszahlung an A (%)": 100.0 * r["Auszahlung an A"]} for r in pr], hide_index=True, width="stretch",
        column_config={"Auszahlung an A (%)": st.column_config.NumberColumn(format="%.2f %%")},
    )
    st.caption("Vertauschen beide Seiten dieselben Bretter, bleibt die Paarung und damit die Auszahlung gleich (dritte Zeile gleich der ersten). Eine andere Paarung ändert die Auszahlung.")
    stats = {"min": float(an.values.min()), "mean": float(an.values.mean()), "max": float(an.values.max())}
    st.plotly_chart(build_pairing_histogram(an.values, an.ident_payoff, stats), width="stretch", key="pairing_chart")
    st.caption(f"Auszahlung an A über alle {E.de_int(len(an.values))} Paarungen: kleinster Wert {E.pct(stats['min'])}, Mittel {E.pct(stats['mean'])}, größter Wert {E.pct(stats['max'])}.")

    st.markdown("### Schritt 4: ein Kampf in der gewählten Wissensstufe")
    ex = E.example_match(an, stage, int(seed))
    st.caption(f"Wissensstufe „{stage}“, Zufalls-Seed {int(seed)}. Ein einzelner Kampf sagt nichts über die Wahrscheinlichkeiten; er zeigt, wie ein Durchgang abläuft.")
    st.dataframe(
        [{"Brett": r["Brett"], "A (Rang, Elo)": f"{r['A-Spieler (Rang)']}, {r['Elo A']}", "B (Rang, Elo)": f"{r['B-Spieler (Rang)']}, {r['Elo B']}", "Erwartung A (%)": 100.0 * r["Erwartung A"], "Ergebnis A": r["Ergebnis A"]}
         for r in ex["rows"]],
        hide_index=True, width="stretch", column_config={"Erwartung A (%)": st.column_config.NumberColumn(format="%.1f %%")},
    )
    outcome_text = {"Sieg": "A gewinnt", "Remis": "Remis", "Niederlage": "B gewinnt"}[ex["outcome"]]
    st.caption(f"Ausgang: {outcome_text} mit {E.de(ex['score_a'], 1)} zu {E.de(ex['score_b'], 1)} Brettpunkten. Bei dieser Aufstellung beträgt die exakte Auszahlung an A {E.pct(ex['exact'])}.")
    if stage == C.STAGE_SIM:
        st.caption("Bei „gleichzeitig“ zieht jede Seite ihre Aufstellung aus der optimalen Mischung" + (" (bei freier Aufstellung: gleichverteilt über alle Aufstellungen)." if g.closed_form else " (aus dem linearen Programm)."))
    elif stage == C.STAGE_A:
        st.caption("A spielt die beste Aufstellung gegen die Antwort von B" + (" (bei freier Aufstellung ist jede Aufstellung gleich gut, hier die Wertungsreihenfolge); B antwortet mit der Paarung, die A am wenigsten übrig lässt." if g.closed_form else "; B antwortet mit der für A schlechtesten erlaubten Aufstellung."))
    else:
        st.caption("B spielt die beste Aufstellung gegen die Antwort von A" + (" (bei freier Aufstellung ist jede Aufstellung gleich gut, hier die Wertungsreihenfolge); A antwortet mit der Paarung, die A am meisten bringt." if g.closed_form else "; A antwortet mit der für A besten erlaubten Aufstellung."))

    st.markdown("---")
    st.markdown("## ❓ Kernfrage 1: Wie viel ist Wissen über die Aufstellung wert?")
    kind, text = E.verdict_levels(g, stage)
    getattr(st, kind)(text)

    st.markdown("## ❓ Kernfrage 2: Was ändern Regeln für die Aufstellung?")
    with st.spinner("Rechne neun Regelpaare (bei n = 7 und 8 einige Sekunden) …"):
        rt = _rule_table(settings.a, settings.b, settings.delta)
    st.plotly_chart(build_rule_heatmap(rt), width="stretch", key="rule_chart")
    kind, text = E.verdict_rules(rt)
    getattr(st, kind)(text)
    st.caption(f"Zeilen: Regel von A, Spalten: Regel von B; Spielwert für A bei gleichzeitigem Aufstellen. Erlaubte Aufstellungen bei n = {n}: frei {E.de_int(len(A.allowed_lineups(n, C.RULE_FREE)))}, "
               f"höchstens 1 Brett Abweichung {E.de_int(len(A.allowed_lineups(n, C.RULE_NEAR)))}, feste Wertungsreihenfolge 1.")
    st.dataframe(
        [{"Regel A": r["rule_a"], "Regel B": r["rule_b"], "A zuerst (%)": 100.0 * r["a_first"], "Spielwert (%)": 100.0 * r["value"], "B zuerst (%)": 100.0 * r["b_first"]} for r in rt],
        hide_index=True, width="stretch", column_config={c: st.column_config.NumberColumn(format="%.2f %%") for c in ("A zuerst (%)", "Spielwert (%)", "B zuerst (%)")},
    )

    st.markdown("---")
    st.subheader("🔬 Experiment 1: Wie hängt der Wert des Wissens am Remisanteil?")
    st.caption("Dieselben Mannschaften wie oben, beide Seiten frei, Remisanteil von 0 bis 1, exakt.")
    rows_d = _sweep_delta(settings.a, settings.b)
    st.plotly_chart(build_sweep(rows_d, "delta", "Remisanteil δ", categories=True), width="stretch", key="sweep_delta_chart")
    kind, text = E.verdict_sweep_delta(rows_d)
    getattr(st, kind)(text)

    st.subheader("🔬 Experiment 2: Wie hängt er am Stärkeunterschied?")
    st.caption(f"Erzeugte Mannschaften mit n = {n} Spielern im Abstand von {C.SWEEP_STEP} Elo (Mitte {C.SWEEP_CENTER}); A ist je Spieler um den Vorsprung stärker, Remisanteil δ = {E.de(settings.delta)}, beide Seiten frei.")
    rows_g = _sweep_gap(n, settings.delta)
    st.plotly_chart(build_sweep(rows_g, "gap", "Elo-Vorsprung von A je Spieler"), width="stretch", key="sweep_gap_chart")
    kind, text = E.verdict_sweep_gap(rows_g)
    getattr(st, kind)(text)

    st.subheader("🔬 Experiment 3: Größere n")
    st.caption(f"Erzeugte Mannschaften mit n = 2 bis 8 Spielern, B jeweils {C.DEFAULT_GAP} Elo unter A, Remisanteil δ = {E.de(settings.delta)}. Bis n = 8 werden alle Paarungen aufgezählt (8! = 40.320); darüber nicht. "
               f"Zwei Reihen, weil bei wachsendem n auch die Spannweite der Mannschaft wachsen kann: **links** im Abstand von {C.SWEEP_STEP} Elo (die Spannweite von A wächst mit n), **rechts** mit fester Spannweite von {C.SWEEP_SPREAD} Elo zwischen bestem und schlechtestem Spieler.")
    with st.spinner("Rechne die Messreihen über n = 2 bis 8 (beim ersten Aufruf einige Sekunden) …"):
        rows_n = _sweep_n(settings.delta, float(C.DEFAULT_GAP), None)
        rows_ns = _sweep_n(settings.delta, float(C.DEFAULT_GAP), float(C.SWEEP_SPREAD))
    cl, cr = st.columns(2)
    with cl:
        st.markdown(f"**Abstand {C.SWEEP_STEP} Elo je Spieler**")
        st.plotly_chart(build_sweep(rows_n, "n", "Zahl der Bretter n"), width="stretch", key="sweep_n_chart")
        kind, text = E.verdict_sweep_n(rows_n)
        getattr(st, kind)(text)
    with cr:
        st.markdown(f"**Feste Spannweite {C.SWEEP_SPREAD} Elo**")
        st.plotly_chart(build_sweep(rows_ns, "n", "Zahl der Bretter n"), width="stretch", key="sweep_ns_chart")
        kind, text = E.verdict_sweep_n(rows_ns)
        getattr(st, kind)(text)
    for title, rows_x in ((f"Abstand {C.SWEEP_STEP} Elo", rows_n), (f"Feste Spannweite {C.SWEEP_SPREAD} Elo", rows_ns)):
        st.caption(title)
        st.dataframe(
            [{"n": r["n"], "Paarungen": r["paarungen"], "Spielwert (%)": 100.0 * r["mean"], "A zuerst (%)": 100.0 * r["a_first"], "B zuerst (%)": 100.0 * r["b_first"],
              "Beide höchstens 1 Brett (%)": 100.0 * r["near"], "Aufstellungen bei höchstens 1 Brett": r["near_count"], "Feste Wertungsreihenfolge (%)": 100.0 * r["fixed"]} for r in rows_x],
            hide_index=True, width="stretch",
            column_config={c: st.column_config.NumberColumn(format="%.2f %%") for c in ("Spielwert (%)", "A zuerst (%)", "B zuerst (%)", "Beide höchstens 1 Brett (%)", "Feste Wertungsreihenfolge (%)")},
        )

    st.subheader("🔬 Experiment 4: Probe durch Nachspielen")
    st.caption(f"{E.de_int(C.MC_N)} Mannschaftskämpfe der Wissensstufe „{stage}“ mit dem Zufallsgenerator der Demo (fester Zufalls-Seed {C.MC_SEED}) gegen den exakten Wert.")
    with st.spinner(f"Spiele {E.de_int(C.MC_N)} Mannschaftskämpfe nach (dauert etwa eine Sekunde) …"):
        res = _probe(settings, stage)
    kind, text = E.verdict_probe(res)
    getattr(st, kind)(text)

    st.markdown("---")
    st.subheader("🔍 Gegenprobe: die volle Matrix und das lineare Programm")
    if n > C.GEGENPROBE_N_MAX:
        st.caption(f"Die volle Matrix über alle n! x n! Aufstellungen stellt die App bis n = {C.GEGENPROBE_N_MAX} auf (bei n = {C.GEGENPROBE_N_MAX} sind es 120 x 120); bei n = {n} sind es {E.de_int(len(A.all_permutations(n)))}² Zellen. "
                   "Dort gilt der Satz über die Paarungsstruktur, die Matrix wird nicht gebildet.")
    elif rule_a != C.RULE_FREE or rule_b != C.RULE_FREE:
        st.caption("Die Gegenprobe gilt für den Fall, dass beide Seiten jede Aufstellung wählen dürfen. Sie ist hier ausgeschaltet; bei einer Regel ist das lineare Programm selbst der Rechenweg.")
    else:
        with st.spinner("Stelle die Matrix auf und löse das lineare Programm …"):
            gp = _gegenprobe(settings)
        st.plotly_chart(build_matrix_heatmap(gp["matrix"]), width="stretch", key="matrix_chart")
        kind, text = E.verdict_gegenprobe(gp)
        getattr(st, kind)(text)
        st.caption(
            f"Jede Zeile der Matrix enthält dieselben {E.de_int(len(an.values))} Werte in anderer Reihenfolge: {'ja' if gp['rows_equal'] else 'nein'}. Die Gleichverteilung über alle Aufstellungen sichert A {E.pct(gp['uniform_guarantee'], 4)}. "
            "Die Muster der Heatmap sind die Gruppenstruktur: gleiche Paarung, gleiche Farbe."
        )

st.markdown("---")

# =================================================================================================================================================
# Reiter 2: Repertoire
# =================================================================================================================================================
with tab_rep:
    ra = _repertoire(rep_base, float(rep_h))
    st.markdown("## 🎯 Ergebnis")
    st.warning("**Alle Zahlen dieses Reiters sind erfunden** und nur zur Anschauung gewählt. Es sind keine Eröffnungs-Statistiken, keine Aussagen über echte Partien und keine über die Datenlage im Schach.")
    st.markdown(
        """
Zweite Kulisse für dasselbe Matrixspiel: **Spieler A wählt eine von drei Eröffnungen, Spieler B bereitet sich auf eine davon vor.** Die Zahl in der Matrix ist die erwartete Punktzahl von A; trifft die Vorbereitung
genau die gewählte Eröffnung, sinkt sie um den Abschlag h. Damit gelten dieselben drei Wissensstufen wie beim Aufstellen. Die Kernaussage „gegen einen mitdenkenden Gegner mischen“ gehört zu
[`nullsummenspiel-demo`](https://github.com/sebastian-hanisch/nullsummenspiel-demo); hier steht nur die Brücke. Zu einem echten Repertoire gibt es die Spielwiese-Lehrseite „Schwarz gegen 2.f4“ (hier nur genannt, nichts von dort übernommen).
        """
    )
    st.plotly_chart(build_repertoire_heatmap(ra.M), width="stretch", key="rep_chart")
    st.caption("Zeilen: Eröffnung von A; Spalten: Vorbereitung von B (auf welche Eröffnung). Erwartete Punktzahl von A in Prozent, erfunden.")
    r1, r2, r3 = st.columns(3)
    r1.metric("Spielwert (gleichzeitig)", E.pct(ra.value), delta="gemischte Strategie", delta_color="off")
    r2.metric("A legt sich zuerst fest", E.pct(ra.a_first), delta=f"Eröffnung {ra.a_first_row + 1}", delta_color="off")
    r3.metric("B legt sich zuerst fest", E.pct(ra.b_first), delta=f"Vorbereitung auf {ra.b_first_col + 1}", delta_color="off")
    s1, s2 = st.columns(2)
    with s1:
        st.markdown("**Optimale Mischung von A (Eröffnungen)**")
        st.plotly_chart(build_strategy_bars(ra.x, C.REP_OPENINGS, "Anteil (%)"), width="stretch", key="rep_x_chart")
    with s2:
        st.markdown("**Optimale Mischung von B (Vorbereitungen)**")
        st.plotly_chart(build_strategy_bars(ra.y, C.REP_PREPS, "Anteil (%)"), width="stretch", key="rep_y_chart")
    st.caption(f"Zertifikat aus der Matrix (ohne den Löser): A sichert mit seiner Mischung {E.pct(ra.lower, 4)}, B lässt mit seiner höchstens {E.pct(ra.upper, 4)} zu.")

    st.markdown("## ❓ Kernfrage: Muss man mischen?")
    kind, text = R.verdict_repertoire(ra)
    getattr(st, kind)(text)

    st.subheader("🔬 Experiment: Wie stark muss die Vorbereitung treffen?")
    st.caption(f"Spielwert und die beiden Wissensstufen für A über den Abschlag h von 0 bis 0,2 bei der Stärke „{rep_base}“, exakt.")
    rows_h = _sweep_h(rep_base)
    st.plotly_chart(build_sweep(rows_h, "h", "Abschlag h", categories=True), width="stretch", key="rep_sweep_chart")
    kind, text = R.verdict_sweep_h(rows_h)
    getattr(st, kind)(text)

    st.markdown("### Was hier anders ist als beim Aufstellen")
    st.markdown(
        """
| | Aufstellen (erster Reiter) | Repertoire (dieser Reiter) |
|---|---|---|
| **Strategien** | n! Aufstellungen | 3 Eröffnungen |
| **Auszahlung** | aus Elo-Zahlen und Brettmatch gerechnet, hängt nur an der Paarung | erfunden, frei gewählte Matrix |
| **Spielwert bei freier Wahl** | geschlossen: Mittel über alle Paarungen | nur im symmetrischen Fall das Mittel aller Einträge, sonst lineares Programm |
| **Gleichverteilt mischen** | ein Gleichgewicht | nur im symmetrischen Fall („Drei gleich gute Eröffnungen“) |
"""
    )

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was passiert, wenn sie verletzt ist | Wer setzt an |
|---|---|---|
| **Elo-Erwartung und ein fester Remisanteil δ für jedes Brett** | Echte Remisraten hängen von Spielern und Stärke ab; Farbe (Weiß, Schwarz) und Heimvorteil sind nicht modelliert | – |
| **Die Bretter sind unabhängig** | Müdigkeit, Druck und der Stand des Kampfes wirken auf andere Bretter nicht | Hot-Hand-Messfehler |
| **Beide Seiten kennen alle Elo-Zahlen beider Mannschaften** | Unsicherheit über die Stärke des Gegners ist nicht modelliert | – |
| **Eine Aufstellung wird einmal gewählt und nicht angepasst** | Ersatzspieler, Wechsel nach dem Stand der Partien und eine Auswahl aus einem größeren Kader sind nicht modelliert | – |
| **Nur der Mannschaftssieg zählt (1, ½, 0)** | Wertet eine Liga nach Brettpunkten, ändert sich die Auszahlung | – |
| **Beide Seiten wollen die Auszahlung maximieren (Nullsumme)** | Haben Mannschaften andere Ziele (Klassenerhalt, Tabellenstand), ist es kein Nullsummenspiel | `nullsummenspiel-demo` (Matrixspiele), Rauschen oder Verzerrung? (wie groß 1 Prozentpunkt neben dem Zufall ist) |
| **Die Regel „höchstens 1 Brett Abweichung“ ist erfunden** | Wie die Regeln realer Wettbewerbe aussehen, ist hier nicht geprüft; der Wortlaut echter Regeln ist nicht nachgelesen | – |
| **Alle n! Paarungen werden aufgezählt (n ≤ 8)** | Für größere n ist die beste Antwort des Wissenden das „Team-Order-Problem“ der Literatur (Aziz u. a.); die Demo zählt nur bis n = 8 auf und sagt zu größeren n nichts | – |
"""
)

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Gegeben:** Elo-Zahlen $R^A_1 \ge \dots \ge R^A_n$ und $R^B_1 \ge \dots \ge R^B_n$, Remisanteil $\delta$. **Gesucht:** die Auszahlung an A für jede Aufstellung beider Seiten und der Wert des Spiels.

| Symbol | Bedeutung |
|---|---|
| $e_{ik}$ | Erwartung des A-Spielers $i$ gegen den B-Spieler $k$ |
| $\delta$ | Remisanteil (Regler) |
| $\sigma$ | Paarung: A-Spieler $i$ spielt gegen B-Spieler $\sigma(i)$ |
| $\pi_A, \pi_B$ | Aufstellungen: $\pi(j)$ ist der Spieler auf Brett $j$ |
| $u(\sigma)$ | Auszahlung an A bei Paarung $\sigma$ |
| $M$ | Auszahlungsmatrix über alle Aufstellungen beider Seiten |
        """
    )
    st.markdown(r"**Ein Brett.** Erwartung und Ausgang des A-Spielers $i$ gegen $k$:")
    st.markdown(r"$$e_{ik} = \frac{1}{1 + 10^{(R^B_k - R^A_i)/400}}$$")
    st.markdown(r"Mit dem gekappten Remisanteil $r_{ik} = \min\big(\delta,\ 2\min(e_{ik},\, 1 - e_{ik})\big)$:")
    st.markdown(r"$$P(\text{Sieg}) = e_{ik} - \tfrac{r_{ik}}{2}, \qquad P(\text{Remis}) = r_{ik}, \qquad P(\text{Niederlage}) = 1 - e_{ik} - \tfrac{r_{ik}}{2}$$")
    st.markdown(r"**Das Match.** Die Halbpunkte $H_j \in \{0, 1, 2\}$ der Bretter $j = 1, \dots, n$ sind unabhängig; $S = \sum_j H_j$. A siegt bei $S > n$, es ist Remis bei $S = n$. Die Auszahlung an A ist:")
    st.markdown(r"$$u = P(S > n) + \tfrac{1}{2}\,P(S = n)$$")
    st.markdown(r"**Nur die Paarung zählt.** Die Verteilung von $S$ ist die Faltung der $n$ Brettverteilungen, und eine Faltung hängt nicht von der Reihenfolge ab. Für Aufstellungen $\pi_A, \pi_B$ ist $\sigma = \pi_B \circ \pi_A^{-1}$ und:")
    st.markdown(r"$$M[\pi_A, \pi_B] = u(\pi_B \circ \pi_A^{-1})$$")
    st.markdown(r"**Spielwert bei freier Aufstellung.** Setzt A die Gleichverteilung über alle $n!$ Aufstellungen ein, ist für jede Aufstellung $\pi_B$ von B:")
    st.markdown(r"$$\frac{1}{n!}\sum_{\pi_A} u(\pi_B \circ \pi_A^{-1}) = \frac{1}{n!}\sum_{\sigma} u(\sigma) =: \bar u$$")
    st.markdown(r"denn $\pi_A \mapsto \pi_B \circ \pi_A^{-1}$ durchläuft jede Paarung genau einmal. Ebenso sichert die Gleichverteilung von B, dass A höchstens $\bar u$ erreicht. Also gilt für den Spielwert $v$:")
    st.markdown(r"$$v = \bar u$$")
    st.markdown(r"und die Gleichverteilung ist für beide Seiten optimal (ob es weitere optimale Strategien gibt, hängt von den Mannschaften ab). Das lineare Programm dient nur als Gegenprobe.")
    st.markdown(r"**Wissen.** Stellt A zuerst auf und B antwortet mit der besten Paarung (bei freier Aufstellung erreicht B jede Paarung), erhält A das Minimum; stellt B zuerst auf, erhält A das Maximum:")
    st.markdown(r"$$\min_\sigma u(\sigma) \;\le\; v \;=\; \bar u \;\le\; \max_\sigma u(\sigma)$$")
    st.markdown(r"**Regeln.** Sind erlaubte Mengen $\Pi_A, \Pi_B$ eingeschränkt, ist $M$ nicht mehr über der Permutationsgruppe zirkulant und der Wert folgt aus dem linearen Programm, mit $x$ als Mischung von A über $\Pi_A$:")
    st.markdown(r"$$v = \max_{x \ge 0,\ \sum x = 1}\ \min_{\pi_B \in \Pi_B}\ \sum_{\pi_A \in \Pi_A} x_{\pi_A}\, M[\pi_A, \pi_B]$$")
    st.markdown(r"Die Wissensstufen sind dann $\max_{\pi_A} \min_{\pi_B} M$ (A zuerst) und $\min_{\pi_B} \max_{\pi_A} M$ (B zuerst).")
    st.markdown(
        r"""
**Literatur.** K. Konishi, C.-Y. Pan und D. Simeonov (Boston College, Working Paper 1025) geben als Proposition 1 den Satz von Hamilton und Romano (1998; selbst nicht gelesen) wieder: bei ungerader Brettzahl, festen Siegwahrscheinlichkeiten je Paarung und Mehrheitssieg ist gleichverteiltes Aufstellen ein Gleichgewicht, und in jedem Gleichgewicht gewinnt A so oft wie bei ausgelosten Paarungen.
Die Fassung dieser Demo (auch gerade Brettzahl, Remis, Wertung Sieg + ½ Remis) steht hier nach eigener Herleitung und Messung. Aziz, Gan, Lisowski und Pourmiri, „The Team Order Problem“ (arXiv 2605.21234) behandeln die beste Antwort auf eine bekannte Aufstellung und geben dafür ein Näherungsschema an (für Wahrscheinlichkeiten mit festem Abstand zu 0 und 1).
Nur aus Suchergebnissen, nicht gelesen: Fu, Lu und Pan (2015) und Rehsmann.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Wettbewerbsverzerrung: Reihenfolge und Anreize](https://sebastianhanisch.net/konzepte-wettbewerbsverzerrung.html)."
)
