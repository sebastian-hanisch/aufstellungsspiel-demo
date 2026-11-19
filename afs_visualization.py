"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import numpy as np
import plotly.graph_objects as go

import afs_constants as C


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=340, legend=True):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), plot_bgcolor="rgba(0,0,0,0)", showlegend=legend,
                      legend=dict(orientation="h", y=-0.22))
    return lock_axes(fig)


def _de(x: float, digits: int = 1) -> str:
    return f"{x:.{digits}f}".replace(".", ",")


def build_board_probs(rows):
    """Ein Balken je Brett: Sieg von A, Remis, Sieg von B (Wahrscheinlichkeiten, Summe 1)."""
    labels = [f"Brett {r['Brett']}: {r['Elo A']} gegen {r['Elo B']}" for r in rows]
    fig = go.Figure()
    for name, key, color in (("Sieg A", "Sieg A", C.COLOR_A), ("Remis", "Remis", C.COLOR_GRAY), ("Sieg B", "Sieg B", C.COLOR_B)):
        fig.add_trace(go.Bar(y=labels, x=[100.0 * r[key] for r in rows], name=name, orientation="h", marker_color=color,
                             text=[f"{_de(100.0 * r[key])} %" for r in rows], textposition="inside",
                             hovertemplate="%{y}: " + name + " %{x:.1f} %<extra></extra>"))
    fig.update_layout(barmode="stack")
    fig.update_xaxes(title_text="Wahrscheinlichkeit (%)", range=[0, 100])
    fig.update_yaxes(autorange="reversed")
    return _base(fig, height=120 + 52 * len(rows))


def build_match_distribution(dist, n):
    """Verteilung der Brettpunkte von A über das ganze Match (0 bis n in Halbpunkten); Farbe nach Ausgang: B siegt, Remis, A siegt."""
    labels = [f"{s / 2:g}".replace(".", ",") for s in range(2 * n + 1)]
    colors = [C.COLOR_B if s < n else (C.COLOR_GRAY if s == n else C.COLOR_A) for s in range(2 * n + 1)]
    fig = go.Figure(go.Bar(x=labels, y=[100.0 * float(v) for v in dist], marker_color=colors,
                           hovertemplate="A holt %{x} Brettpunkte: %{y:.2f} %<extra></extra>"))
    fig.update_xaxes(title_text="Brettpunkte von A", type="category")
    fig.update_yaxes(title_text="Wahrscheinlichkeit (%)")
    return _base(fig, legend=False)


def build_pairing_histogram(values, ident_value, stats):
    """Auszahlung an A über alle n! Paarungen; senkrechte Linien: kleinster Wert (A zuerst), Mittel (Spielwert), größter Wert (B zuerst), Wertungsreihenfolge."""
    pct = 100.0 * np.asarray(values, float)
    fig = go.Figure(go.Histogram(x=pct, nbinsx=min(24, max(6, len(pct) // 2)), marker_color=C.COLOR_LINE_A, hovertemplate="%{x:.2f} %: %{y} Paarungen<extra></extra>"))
    lines = ((stats["min"], "Kleinster Wert: A zuerst", C.COLOR_B, 0.98), (stats["mean"], "Mittel: Spielwert", C.COLOR_A, 0.86),
             (stats["max"], "Größter Wert: B zuerst", C.COLOR_LINE_C, 0.74), (ident_value, "Wertungsreihenfolge", "#555555", 0.62))
    for x, text, color, ypos in lines:
        fig.add_vline(x=100.0 * x, line_width=2, line_dash="dash" if text.startswith("Wertung") else "solid", line_color=color)
        fig.add_annotation(x=100.0 * x, y=ypos, yref="paper", text=text, showarrow=False, xanchor="left", xshift=4, bgcolor="rgba(255,255,255,0.85)", font=dict(color="#222222", size=11))
    fig.update_xaxes(title_text="Auszahlung an A (%) bei dieser Paarung")
    fig.update_yaxes(title_text="Zahl der Paarungen")
    return _base(fig, legend=False)


def build_matrix_heatmap(M):
    """Auszahlungsmatrix über alle Aufstellungen beider Seiten (Zeilen: A, Spalten: B), Auszahlung an A in Prozent."""
    fig = go.Figure(go.Heatmap(z=100.0 * np.asarray(M), colorscale="RdBu", zmid=50.0, colorbar=dict(title=dict(text="% für A", side="top"), nticks=4),
                               hovertemplate="Aufstellung A %{y}, Aufstellung B %{x}: %{z:.2f} %<extra></extra>"))
    fig.update_xaxes(title_text=f"Aufstellung von B (1 bis {M.shape[1]}, lexikografisch)", showticklabels=False)
    fig.update_yaxes(title_text=f"Aufstellung von A (1 bis {M.shape[0]})", showticklabels=False, autorange="reversed")
    return _base(fig, height=420, legend=False)


def build_levels(game_values, stage_labels):
    """Wert für A in den drei Wissensstufen als Punkte auf einer Prozentachse (Achse auf den Bereich der drei Werte zugeschnitten)."""
    vals = [100.0 * v for v in game_values]
    pad = max(0.4, 0.35 * (max(vals) - min(vals)))
    colors = [C.COLOR_B, C.COLOR_A, C.COLOR_LINE_C]
    fig = go.Figure(go.Scatter(x=vals, y=stage_labels, mode="markers+text", marker=dict(size=16, color=colors), text=[f"{_de(v, 2)} %" for v in vals], textposition="top center",
                               hovertemplate="%{y}: %{x:.3f} %<extra></extra>"))
    fig.update_xaxes(title_text="Wert für A (%)", range=[min(vals) - pad, max(vals) + pad])
    fig.update_yaxes(autorange="reversed")
    return _base(fig, height=230, legend=False)


def build_sweep(rows, xkey, xtitle, series=(("mean", "Spielwert (gleichzeitig)", C.COLOR_A), ("a_first", "A stellt zuerst auf", C.COLOR_B), ("b_first", "B stellt zuerst auf", C.COLOR_LINE_C)),
                categories=False):
    """Linien über eine Messgröße: Spielwert und die beiden Wissensstufen für A (Prozent)."""
    xs = [r[xkey] for r in rows]
    if categories:
        xs = [str(x).replace(".", ",") for x in xs]
    fig = go.Figure()
    for key, name, color in series:
        fig.add_trace(go.Scatter(x=xs, y=[100.0 * r[key] for r in rows], mode="lines+markers", name=name, line=dict(color=color, width=3),
                                 hovertemplate=name + ": %{y:.2f} %<extra></extra>"))
    fig.update_xaxes(title_text=xtitle, **({"type": "category"} if categories else {}))
    fig.update_yaxes(title_text="Wert für A (%)")
    return _base(fig)


def build_rule_heatmap(rows):
    """3 x 3: Spielwert für A bei jedem Regelpaar (Zeilen: Regel von A, Spalten: Regel von B)."""
    rules = list(C.RULES)
    z = [[next(100.0 * r["value"] for r in rows if r["rule_a"] == ra and r["rule_b"] == rb) for rb in rules] for ra in rules]
    text = [[f"{_de(v, 2)} %" for v in row] for row in z]
    fig = go.Figure(go.Heatmap(z=z, x=[f"B: {r}" for r in rules], y=[f"A: {r}" for r in rules], text=text, texttemplate="%{text}", colorscale="RdBu", zmid=50.0,
                               showscale=False, hovertemplate="%{y}, %{x}: %{z:.2f} %<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    return _base(fig, height=300, legend=False)


def build_repertoire_heatmap(M, x_labels=C.REP_PREPS, y_labels=C.REP_OPENINGS):
    """Erfundene Auszahlungsmatrix Eröffnung x Gegenvorbereitung (Erwartungspunkte von A in Prozent)."""
    z = 100.0 * np.asarray(M)
    text = [[f"{_de(v, 1)} %" for v in row] for row in z]
    fig = go.Figure(go.Heatmap(z=z, x=list(x_labels), y=list(y_labels), text=text, texttemplate="%{text}", colorscale="RdBu", zmid=50.0, showscale=False,
                               hovertemplate="%{y}, %{x}: %{z:.1f} %<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    return _base(fig, height=260, legend=False)


def build_strategy_bars(x, labels, title):
    """Anteile einer gemischten Strategie in Prozent."""
    fig = go.Figure(go.Bar(x=list(labels), y=[100.0 * float(v) for v in x], marker_color=C.COLOR_A, text=[f"{_de(100.0 * float(v))} %" for v in x], textposition="outside",
                           hovertemplate="%{x}: %{y:.1f} %<extra></extra>"))
    fig.update_xaxes(type="category")
    fig.update_yaxes(title_text=title, range=[0, 105])
    return _base(fig, height=240, legend=False)
