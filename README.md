# Aufstellungsspiel: wer sieht wessen Aufstellung? – Streamlit-Demo

<!-- Live-Link nach dem Deploy direkt hierher setzen (Leerzeile davor und danach):
**[→ Demo live ausprobieren](https://sebastianhanisch-aufstellungsspiel-demo.streamlit.app/)** -->

Stück der Linie **„Wettbewerbsverzerrung erklärt“** (Bereich Wertung und Wahl, Konzepte-Reihe für die Website „Sebastian Hanisch – Operations Research und Machine Learning“). Die Demo fragt: **Zwei Mannschaften stellen ihre n Spieler auf n Bretter; wie viel ist gutes Aufstellen wert, und was ändern Regeln und Wissen?**
Es ist die Frage nach der Mannschaftsaufstellung in Mannschaftskämpfen mit Brettern (zum Beispiel im Schach): Wer sieht die Aufstellung des anderen zuerst, und darf man frei aufstellen? Wie die Regeln realer Wettbewerbe aussehen, ist hier nicht geprüft. Das Brett-Ergebnis folgt aus Elo-Zahlen und einem Remisanteil, das Mannschaftsmatch wird exakt gefaltet. Alles mit erfundenen Mannschaften, keine realen Vereine, keine realen Wertungen, keine Felddaten.
Ein zweiter Reiter **Repertoire** zeigt dasselbe Matrixspiel in der Kulisse „Eröffnung gegen Gegenvorbereitung“ mit erfundenen Werten.

## Abgrenzung im Portfolio

- [`nullsummenspiel-demo`](https://github.com/sebastian-hanisch/nullsummenspiel-demo) rechnet **beliebige Matrixspiele** mit dem linearen Programm (Kulisse Verlader und Kontrolleur: Wert, optimale gemischte Strategien, Lernverfahren, Muster gegen Zähler, allgemeine Zwei-Personen-Spiele). Dort geht es um das **Mischen gegen einen mitdenkenden Gegner**.
  Hier entsteht die Matrix **aus Elo-Zahlen und Brettmatch**, hat n! Zeilen und Spalten und ist über der Permutationsgruppe zirkulant; der Wert ist bei freier Aufstellung **geschlossen** (Mittel über alle Paarungen), das lineare Programm ist nur Gegenprobe und bei Regeln Rechenweg. Die Fragen sind Informationswert und Regelwirkung. Das Mischen als Kernaussage bleibt bei `nullsummenspiel-demo`; der Reiter Repertoire ist nur die Brücke dorthin.
  Ein Rückverweis von `nullsummenspiel-demo` auf diese Demo steht noch nicht (dort nichts geändert).
- [`hungarian-demo`](https://github.com/sebastian-hanisch/hungarian-demo) findet eine kostenminimale Zuordnung (Summe über Paare). Hier zählt die Wahrscheinlichkeit, mehr Brettpunkte zu holen, und die Wahl der Zuordnung ist ein Spiel gegen die andere Mannschaft; die beste Antwort des Wissenden ist keine Summe, sondern das Minimum (oder Maximum) einer Wahrscheinlichkeit über alle Paarungen.
- Zu einem echten Repertoire gibt es die Spielwiese-Lehrseite „Schwarz gegen 2.f4“; sie wird hier nur beim Namen genannt, nichts wird von dort übernommen.

## Ergebnis in Kürze

Alle Zahlen sind **exakt gerechnet** (Faltung der Brettverteilungen, Aufzählung aller Paarungen, lineares Programm) und stehen in den Tests (die Tabelle „Befunde“ nennt je Zahl den Test); nur die Probe durch Nachspielen würfelt (fester Zufalls-Seed). „A um 50 stärker“ heißt: vier Bretter, A mit 2700, 2650, 2600, 2550 gegen B mit 2650, 2600, 2550, 2500, Remisanteil δ = 0,2, wenn nichts anderes steht.

- **Nur die Paarung zählt, nicht die Bretternummer.** Tauschen beide Seiten dieselben Bretter, ändert sich die Auszahlung nicht (n = 4 und 5, je 30 Zufallspaare und 3 Umstellungen; Faltung hängt nicht von der Reihenfolge ab). Eine andere Paarung ändert sie: im Standardfall 62,46 % bei Wertungsreihenfolge gegen Wertungsreihenfolge, 61,84 % bei umgekehrter Reihenfolge von B, 62,77 % bei der besten und 61,43 % bei der schlechtesten der 24 Paarungen.
- **Bei freier Aufstellung beider Seiten ist der Spielwert das Mittel über alle Paarungen,** und zufälliges Aufstellen (Gleichverteilung über alle n! Aufstellungen) ist für beide Seiten optimal. Das lineare Programm über die volle Matrix gibt in **96 von 96** Zufallsinstanzen (n = 2: 30, n = 3: 30, n = 4: 30, n = 5: 6; Elo 2300 bis 2980, δ aus {0; 0,2; 0,5; 1}) denselben Wert auf unter 1e-8 genau (größte gemessene Abweichung 2e-10 bei n = 4: Messung dieser README, der Test prüft nur die Grenze 1e-8). Standardfall: 62,1438 % beide (4 Stellen).
- **Wissen kostet.** Sieht B die Aufstellung von A, bevor es seine wählt, verliert A gegenüber dem Spielwert; sieht A die von B, gewinnt A. Standardfall: Spielwert **62,14 %**, A zuerst **61,43 %** (−0,71 Prozentpunkte), B zuerst **62,77 %** (+0,62). In allen **zwölf** Messfällen (drei Mannschaftspaare, δ = 0,2 und 0,6, beide Richtungen) liegt die Verschiebung zwischen **0,62 und 1,73 Prozentpunkten**: gleich starke Mannschaften 0,70 (δ = 0,2) und 1,02 (δ = 0,6), gleicher Schnitt mit Stars 1,73 und 1,08, Standardfall 0,71 / 0,62 und 1,03 / 0,96.
- **Wissen wird bei mehr Brettern nicht automatisch wertvoller.** Bei Abstand 50 Elo je Spieler wächst der Verlust durch Wissen von 0,09 (n = 2) auf 5,72 Prozentpunkte (n = 8), aber dort wächst auch die Spannweite der Mannschaft von 50 auf 350 Elo. Bei fester Spannweite 150 Elo liegt er zwischen 0,59 und 1,05 Prozentpunkten (n = 2 bis 8) und fällt ab n = 4 mit jedem Brett mehr (0,71 / 0,65 / 0,64 / 0,60 / 0,59).
- **Die erfundene Regel „höchstens 1 Brett Abweichung“ verschiebt den Wert nur um Bruchteile eines Prozentpunkts; eine feste Wertungsreihenfolge gegen einen freien Gegner verschiebt ihn in den gemessenen Fällen (δ = 0,2 und 0,6) um bis zu 1,73 Prozentpunkte (siehe „Wissen kostet“).** Dürfen beide Seiten nur um höchstens ein Brett von der Wertungsreihenfolge abweichen (bei n = 4: 5 von 24 Aufstellungen), steigt der Spielwert im Standardfall von 62,14 auf 62,37 %; A frei und B eingeschränkt 62,42 %, A eingeschränkt und B frei 61,88 %. Über zwei Mannschaftspaare, zwei δ und drei Regelpaare liegen die von null verschiedenen Regelwirkungen zwischen **0,23 und 0,86 Prozentpunkten** (8 von 12 Fällen; die übrigen 4 sind genau 0: gleicher Schnitt mit Stars, beide eingeschränkt oder A eingeschränkt).
- **Eine feste Wertungsreihenfolge verrät die Aufstellung.** Ist A auf die Wertungsreihenfolge festgelegt und B frei, hat A den Wert „A zuerst“ (gemessen in den drei Mannschaftspaaren mit δ = 0,2 und 0,6 und in 6 Zufallsinstanzen mit n = 4, jeweils auf 1e-12; Standardfall 61,43 %; gleicher Schnitt mit Stars 48,27 %); ist B festgelegt und A frei, den Wert „B zuerst“ (62,77 % und 51,73 %).
- **Auch bei gleich starken Mannschaften hat, wer freier aufstellen darf, einen leichten Vorteil:** A frei, B höchstens 1 Brett Abweichung: 50,26 % (δ = 0,2) und 50,37 % (δ = 0,6); umgekehrt 49,74 % und 49,63 % (für diese Elo-Zahlen und diese erfundene Regel).

## Kernfrage

Eine Mannschaft stellt ihre Spieler auf Bretter, die andere auch. Wie viel hängt davon ab, **wie** man aufstellt, wenn der Gegner mitdenkt, und was ändert sich, wenn er die eigene Aufstellung kennt oder eine Regel die Wahl begrenzt? Die Demo trennt drei Fragen: (1) Hängt die Auszahlung an der Bretternummer oder nur an der Paarung? (2) Was ist der Wert, wenn beide verdeckt und frei aufstellen? (3) Was verschieben Wissen und Regeln?

## Modell

(`afs_algorithm.py`) Spieler von A und B haben Elo-Zahlen, absteigend sortiert (Index 0 = stärkster, Wertungsreihenfolge). Auf einem Brett spielt ein Spieler von A mit Elo *ra* gegen einen von B mit Elo *rb*:
Erwartung *e* = 1 / (1 + 10^((rb − ra)/400)); Remisanteil δ, je Brett auf 2·min(*e*, 1 − *e*) gekappt, damit Sieg und Niederlage nicht negativ werden: Sieg *e* − r/2, Remis r, Niederlage 1 − *e* − r/2 mit r = min(δ, 2·min(*e*, 1 − *e*)). Die erwartete Punktzahl bleibt *e*. Die Bretter sind unabhängig.
**Mannschaftsmatch:** Brettpunkte 1, ½, 0 (in Halbpunkten 2, 1, 0); A siegt bei mehr als n Halbpunkten, Remis bei genau n. **Auszahlung an A** = P(Sieg) + ½ · P(Remis), exakt durch Faltung der n Brettverteilungen.
**Aufstellung:** jede Mannschaft ordnet ihre Spieler den Brettern zu (n! Aufstellungen). **Paarung:** welcher A-Spieler gegen welchen B-Spieler spielt (n! Paarungen); jedes Aufstellungspaar ergibt eine. **Regeln:** *frei* (alle n!), *höchstens 1 Brett Abweichung* (der Spieler mit Rang i sitzt auf Brett i − 1, i oder i + 1; die Zahlen 2, 3, 5, 8, 13, 21, 34 für n = 2 bis 8, die Fibonacci-Zahlen), *feste Wertungsreihenfolge* (eine Aufstellung). Die Regel „höchstens 1 Brett“ ist **erfunden**, nicht aus einer echten Liga.
**Wissensstufen:** *gleichzeitig* (beide verdeckt: der Spielwert mit gemischten Strategien), *A zuerst* (A legt sich auf eine Aufstellung fest, B sieht sie und antwortet bestmöglich: Maximin), *B zuerst* (Minimax). Bei freier Aufstellung erreicht der Antwortende jede Paarung: A zuerst gibt das Minimum der Auszahlung über alle Paarungen, B zuerst das Maximum.
**Beweisidee des Spielwerts** (eigene Herleitung, im 📐-Expander der App): Die Matrix M[π_A, π_B] = u(π_B ∘ π_A⁻¹) hängt nur an der Paarung. Setzt A die Gleichverteilung ein, trifft jede Aufstellung von B im Mittel jede Paarung genau einmal und A erhält das Mittel ū aller Paarungen; ebenso hält die Gleichverteilung von B die Auszahlung auf ū. Also ist der Spielwert ū. Der Satz gilt nur, wenn beide Seiten jede Aufstellung wählen dürfen; bei einer Regel ist die Matrix nicht mehr zirkulant.
**Repertoire** (`afs_repertoire.py`, **alle Zahlen erfunden**): drei Eröffnungen mit Grundwerten q (z. B. 0,58 / 0,54 / 0,50), die erwartete Punktzahl von A sinkt um h, wenn die Vorbereitung von B genau die Eröffnung trifft: M[i, j] = q_i − h·[i = j]. Dieselben Wissensstufen, dasselbe lineare Programm; keine Eröffnungsstatistik, keine Aussage über echte Partien.

## Methodik

- **Kleine Einheiten mit Mini-Instanzen von Hand** (DEMO-PLAYBOOK §1b): Elo-Erwartung und Brettwahrscheinlichkeiten (Kappung bei 400 Elo Unterschied: Remis 2/11, Sieg 9/11), Faltung zweier Bretter (0,16 / 0,16 / 0,36 / 0,16 / 0,16), ein sicher gewonnenes und ein offenes Brett (0,75), zwei Bretter ohne Remis (Auszahlung = Mittel der Erwartungen), die drei erlaubten Aufstellungen bei n = 3, Rang und Paarung aus zwei Aufstellungen, Maximin und Minimax einer 2×2-Matrix (Wert 2,5, Strategien ½ / ½ und ¾ / ¼), Nachspielen mit vorgegebenen Zufallszahlen, die erfundene Repertoire-Matrix (Werte 49,33 / 52,00 / 54,00 % von Hand).
- **Orakel** (`tests/test_oracle_aufstellungsspiel.py`, anderer Rechenweg): (1) jede Zelle der vollen Matrix für n = 2, 3, 4 und zufällige Paare für n = 5 durch **Aufzählung aller 3^n Brettausgänge** in reinem Python (eigene Herleitung der Wahrscheinlichkeiten über min(δ/2, e, 1 − e)) gegen die Faltung der Demo; (2) der Spielwert beider freier Seiten durch `scipy.optimize.linprog` im eigenen Aufbau (Programm von B) auf der aufgezählten Matrix gegen das Mittel und gegen den Wert der Demo (n = 3, 4, 5);
  (3) eingeschränkte Spiele (fünf Regelpaare) gegen eine **Stützenaufzählung** (Gleichungssysteme auf allen Stützen, ohne Löser), vorher an der Handmatrix geprüft; (4) die Wissensstufen gegen Minimum und Maximum der aufgezählten Paarungen bzw. gegen Maximin und Minimax der aufgezählten Matrix; (5) das Nachspielen mit dem Zufallsgenerator der Demo gegen die exakten Werte im Band von 4,5 Standardfehlern (drei Regelpaare, drei Wissensstufen).
- **Eigenschaftstests** (`tests/test_eigenschaften_aufstellungsspiel.py`): Addieren einer Konstanten zu allen Elo-Zahlen ändert nichts; Vertauschen der Mannschaften spiegelt die Auszahlung zu 1 − x (auch Spielwert und beide Wissensstufen); gleich starke Mannschaften haben den Wert ½; Bretternummern spielen keine Rolle; jede Zeile und Spalte der Matrix enthält dieselben n! Werte; die Gleichverteilung sichert das Mittel; „A zuerst ≤ Spielwert ≤ B zuerst“ in allen neun Regelpaaren; mehr Freiheit schadet nie dem, der sie hat;
  die feste Reihenfolge gegen einen freien Gegner ist „zuerst“; die δ-Monotonie (nur mit benannter Ausnahme, siehe Befunde); ein stärkeres Team hat einen höheren Wert.
- **Zufall:** SplitMix64 (`afs_rng.py`, wörtliche Kopie der geprüften Vorlage aus den Website-Werkzeugen, `tests/test_copies.py`), plattformfest. Er würfelt nur den gezeigten Kampf, die Ziehung der Aufstellungen bei „gleichzeitig“ und die Probe; alle Messreihen sind exakt. Gleiche Reglerwerte und gleicher Zufalls-Seed geben dasselbe Ergebnis.
- **Lineares Programm** (`afs_algorithm.solve_zero_sum`, HiGHS): ein Programm über die kleinere Seite, die andere Strategie aus den Randwerten der Ungleichungen; die Matrix wird vorher auf [0, 1] gebracht, weil HiGHS bei fast flachen Matrizen (alle Einträge um 1e-12 verschieden) mit „Status unbekannt“ abbrach. Das **Zertifikat** (`lower` und `upper`) kommt aus der Matrix, nicht vom Löser.
- **Verdikte** sind reine Funktionen (`tests/test_verdicts.py`); die Texte der Presets sind gegen die Rechnung getestet (`tests/test_presets.py`).

## Befunde (gemessen, keine Behauptungen)

Alles exakt gerechnet, zwei Stellen in Prozent; „Test“ nennt die Datei und, wo es nötig ist, die Funktion in `tests/`.

| Frage | Befund | Test |
|---|---|---|
| Stimmt der Kern? | Faltung gleich der Aufzählung aller 3^n Brettausgänge in jeder Zelle der vollen Matrix (n = 2, 3, 4; 12 / 12 / 6 Instanzen) und auf 150 Zufallspaaren (n = 5), bis 1e-12; Spielwert gleich linprog und Mittel; eingeschränkte Spiele gleich Stützenaufzählung | `test_oracle_aufstellungsspiel.py` |
| Hängt die Auszahlung an der Bretternummer? | **Nein**, nur an der Paarung (n = 4, 5; je 30 Paare, 3 Umstellungen); jede Zeile und Spalte der Matrix enthält dieselben n! Werte (n = 3, 4; 10 Instanzen) | `test_eigenschaften_aufstellungsspiel.py` |
| Spielwert bei freier Aufstellung? | **Mittel über alle Paarungen**, linprog-Wert gleich dem Mittel in 96 / 96 Zufallsinstanzen (n = 2 bis 5), Abweichung unter 1e-8; die Gleichverteilung sichert beiden Seiten das Mittel | `test_claims.py::test_value_of_the_free_game_equals_the_mean_of_the_pairings_in_96_of_96_random_instances`, `test_eigenschaften_aufstellungsspiel.py::test_uniform_mixing_secures_the_mean_for_both_sides` |
| Wie viel verschiebt Wissen? | Spielwert / A zuerst / B zuerst: A um 50 stärker 62,14 / 61,43 / 62,77 % (δ = 0,2), 66,62 / 65,58 / 67,58 % (δ = 0,6); gleicher Schnitt mit Stars 50,00 / 48,27 / 51,73 und 50,00 / 48,92 / 51,08; gleich stark 50,00 / 49,30 / 50,70 und 50,00 / 48,98 / 51,02. Verschiebung 0,62 bis 1,73 Prozentpunkte in 12 / 12 Fällen | `test_claims.py::test_value_and_the_two_knowledge_stages_for_three_pairs_of_teams`, `…::test_knowledge_moves_the_value_by_0_62_to_1_73_percentage_points_in_the_twelve_cases` |
| Wer antwortet wie? | Standardfall: die schlechteste Paarung für A ist A1–B4, A2–B1, A3–B2, A4–B3 (61,43 %), die beste A1–B2, A2–B3, A3–B4, A4–B1 (62,77 %); Wertungsreihenfolge 62,46 %, B umgekehrt 61,84 %, beide tauschen Brett 1 und 2 gleich wie Wertungsreihenfolge (62,46 %) | `test_claims.py::test_the_best_reply_to_the_rating_order_in_the_standard_case` |
| Ausgang bei Wertungsreihenfolge | Standardfall: A gewinnt das Match mit 51,47 %, Remis 21,99 %, B gewinnt 26,54 %, Auszahlung 62,46 % | `test_claims.py::test_match_probabilities_of_the_standard_case_in_rating_order` |
| Ist jede Aufstellung des Ersten gleich gut? | Bei freier Aufstellung ja: gegen die beste Antwort liefert jede Aufstellung von A das Minimum aller Paarungen (8 Instanzen, n = 4) | `test_eigenschaften_aufstellungsspiel.py::test_with_free_lineups_every_lineup_of_the_first_mover_is_equally_good` |
| Was ändern Regeln? (Standardfall, δ = 0,2 / 0,6) | beide frei 62,14 / 66,62; beide höchstens 1 Brett 62,37 / 66,86; A frei, B höchstens 1 Brett 62,42 / 67,00; A höchstens 1 Brett, B frei 61,88 / 66,24; beide fest 62,46 / 66,95 | `test_claims.py::test_rule_table_of_the_standard_case_for_both_remis_shares` |
| Regeln bei gleichem Schnitt mit Stars (δ = 0,2; beide Listen liegen spiegelbildlich um 2600, daran liegt der Spielwert 50,00, nicht am Schnitt allein) | beide frei 50,00; A frei und B höchstens 1 Brett 50,86 (δ = 0,6: 50,54); A höchstens 1 Brett und B frei 50,00; A fest und B frei 48,27, A frei und B fest 51,73 | `test_claims.py::test_rule_table_of_the_stars_case_and_equal_teams` |
| Größe der Regelwirkung | 0,23 bis 0,86 Prozentpunkte in den 8 von 12 Fällen mit Wirkung, 4 genau 0 | `test_claims.py::test_rule_effect_against_the_free_game_is_0_23_to_0_86_percentage_points_where_it_exists` |
| Gleich stark: wer freier aufstellt | A frei, B höchstens 1 Brett: 50,26 % (δ = 0,2), 50,37 % (0,6); A höchstens 1 Brett, B frei 49,74 % und 49,63 % | `test_claims.py::test_rule_table_of_the_stars_case_and_equal_teams`, `…::test_equal_teams_the_freer_side_gains_a_little` |
| Feste Wertungsreihenfolge gegen freien Gegner | Wert gleich „zuerst“ (alle drei Mannschaftspaare, δ = 0,2 und 0,6; je Richtung) | `test_claims.py::test_a_fixed_order_against_a_free_b_is_the_value_of_moving_first_in_all_three_teams`, `test_eigenschaften_aufstellungsspiel.py` |
| Größere n, Abstand 50 Elo (δ = 0,2, B jeweils 50 Elo unter A) | n = 2 bis 8: Spielwert 58,49 / 60,93 / 62,14 / 63,56 / 64,53 / 65,50 / 66,26 %, A zuerst 58,40 / 60,58 / 61,43 / 62,17 / 62,00 / 61,48 / 60,54 %, B zuerst 58,58 / 61,13 / 62,77 / 64,90 / 66,76 / 68,99 / 71,56 %; beide höchstens 1 Brett 58,49 / 61,04 / 62,37 / 63,95 / 65,13 / 66,34 / 67,37 % | `test_claims.py::test_sweep_over_n_with_a_growing_spread` |
| Größere n, feste Spannweite 150 Elo | Spielwert 57,88 / 60,76 / 62,14 / 63,76 / 64,96 / 66,17 / 67,22 %; Verlust durch Wissen (Spielwert minus A zuerst) 0,70 / 1,05 / 0,71 / 0,65 / 0,64 / 0,60 / 0,59 Prozentpunkte; Gewinn (B zuerst minus Spielwert) 0,70 / 0,73 / 0,62 / 0,59 / 0,55 / 0,53 / 0,51 | `test_claims.py::test_sweep_over_n_with_a_fixed_spread_of_150_elo`, `…::test_both_series_agree_at_n_equal_4_because_the_spread_is_the_same` |
| Stärkeunterschied (n = 4, δ = 0,2) | Elo-Vorsprung von A je Spieler 0 bis 200: Spielwert 50,00 bis 89,60 %, A zuerst 49,30 bis 88,99 %, B zuerst 50,70 bis 90,11 %; in allen 7 Stufen A zuerst < Spielwert < B zuerst | `test_claims.py::test_sweep_over_the_elo_lead_at_four_boards` |
| Remisanteil (Standardfall) | δ = 0: 60,31 / 59,74 / 60,78 %; δ = 1: 72,25 / 70,02 / 75,97 %; Abstand A zuerst bis B zuerst 1,04 und 5,95 Prozentpunkte | `test_claims.py::test_sweep_over_the_remis_share_in_the_standard_case` |
| Steigt die Auszahlung eines Favoriten mit δ? | Bei Paarungen mit mindestens 0,2 Brettpunkten Erwartungsvorsprung (oder Rückstand) monoton in **677 von 677** (40 Zufallsinstanzen, n = 4, δ in Zehnteln; nur für diese Stichprobe, keine Regel); bei Vorsprung unter 0,2 nur in **205 von 283**: dort hängt es von der Paarung ab | `test_claims.py::test_remis_share_monotonicity_counts`, `test_eigenschaften_aufstellungsspiel.py::test_remisanteil_raises_the_payoff_of_a_clearly_favoured_pairing` |
| Gegenprobe | Standardfall: Matrix 24 × 24, lineares Programm 62,1438 %, Mittel 62,1438 %, Zertifikat aus der Matrix bis 1e-6 gleich; jede Zeile dieselben 24 Werte; die Gegenprobe gibt es für n ≤ 5, bei Regeln nicht | `test_claims.py::test_gegenprobe_of_the_standard_case`, `…::test_gegenprobe_exists_up_to_five_boards_only` |
| Probe durch Nachspielen | 4.000 Kämpfe je Wissensstufe (Zufalls-Seed 100000, Standardfall): in allen drei Stufen im Band von 3 Standardfehlern | `test_claims.py::test_the_probe_is_inside_the_band_for_all_three_stages_in_the_standard_case`, `test_oracle_aufstellungsspiel.py` (4,5 Standardfehler, drei Regelpaare) |
| Zählungen | Aufstellungen bei höchstens 1 Brett Abweichung n = 4, 5, 6, 8: 5, 8, 13, 34; Paarungen 24, 120, 720, 40.320 | `test_claims.py::test_counts_of_lineups_and_pairings`, `test_algorithm.py` |
| Repertoire (erfundene Matrix, h = 0,08) | drei gleich gute Eröffnungen (q = 0,52): Spielwert 49,33 % (= Mittel der Matrix), sich zuerst festlegen 44,00 %, der andere zuerst 52,00 %; drei unterschiedlich gute (q = 0,58 / 0,54 / 0,50): Spielwert 52,00 %, festlegen 50,00 %, anderer zuerst 54,00 %, Mischung 50 / 50 / 0 gegen 75 / 25 / 0, die Gleichverteilung sichert nur 51,33 %; eine klar beste (q = 0,62 / 0,52 / 0,48): Sattelpunkt, 54,00 % | `test_repertoire.py` |
| Presets | Jede Hilfe passt zur Rechnung (gleich stark: Spielwert genau 50 %, A zuerst unter, B zuerst über 50 %; „5 von 24“; acht Bretter 40.320 Paarungen) | `test_presets.py`, `test_app_aufstellung.py::test_every_preset_shows_the_core_value` |

## Befunde und Korrekturen gegenüber dem Plan

Die Vormessung (Scratchpad, nicht im Repo) maß mit anderem Code; die Zahlen dieser README sind neu gemessen. Übereinstimmung: Spielwert gleich Mittel, 0,6214 / 0,6662 (A um 50 stärker), 0,5000 (gleicher Schnitt), Regeln 0,6237 / 0,6242 / 0,6188 und 0,6686 / 0,6700 / 0,6624, Stars 0,5086 / 0,5054 (alle auf vier Stellen). Abweichungen und Ergänzungen:

- **Informationswert „0,3 bis 1,7 Prozentpunkte“ der Vormessung:** gemessen sind 0,62 bis 1,73 Prozentpunkte in zwölf Fällen; der kleinere Wert 0,3 wurde **nicht reproduziert**. Die Spanne gilt für n = 4, die genannten Mannschaften und δ = 0,2 / 0,6.
- **Die Vormessung nannte „größere n“ nicht;** die erste Messreihe über n (Abstand 50 Elo je Spieler) zeigte den Verlust durch Wissen von 0,09 auf 5,72 Prozentpunkte wachsen. Das war **ein Artefakt der wachsenden Spannweite** (50 Elo bei n = 2, 350 bei n = 8); bei fester Spannweite 150 Elo bleibt er zwischen 0,59 und 1,05 Prozentpunkten. Der Satz „je mehr Bretter, desto mehr Wissen“ steht deshalb nicht in der Demo; beide Reihen stehen nebeneinander.
- **Eine feste Wertungsreihenfolge ist „A zuerst“** (neu gegenüber der Vormessung; gemessen und getestet): wer die Aufstellung festschreiben muss, verrät sie dem freien Gegner.
- **Gleich starke Mannschaften:** die Seite, die freier aufstellen darf, steht leicht über 50 %. Die Vormessung nannte das nicht.
- **δ-Monotonie ist keine Regel:** der Satz „mit mehr Remis steigt die Auszahlung des Favoriten“ gilt in 677 von 677 Paarungen dieser Stichprobe mit klarem Vorsprung (mindestens 0,2 Brettpunkte), aber nur in 205 von 283 Paarungen mit kleinem Vorsprung. Beim Schreiben des Eigenschaftstests zeigte sich das; der Test nennt die Ausnahme. Auch die Schwelle 0,2 ist keine hinreichende Bedingung: in einer anderen Stichprobe der unabhängigen Prüfung (n = 4, Elo-Auswahl der Tests) waren 2 von 14.863 Paarungen mit Vorsprung ab 0,2 nicht monoton (Messung der Prüfung, nicht im Test; Beispiel in der Wertungsreihenfolge: A 2740, 2520, 2860, 2660 gegen B 2900, 2680, 2460, 2800, Vorsprung −0,213: die Auszahlung fällt bis δ = 0,5 auf 0,3557 und steigt dann leicht auf 0,3567).
- **Lineares Programm:** HiGHS lieferte bei einer fast flachen Matrix (Mannschaft A über 3280, B unter 3300, alle Auszahlungen etwa 1) „Status unbekannt“; seitdem wird die Matrix auf [0, 1] gebracht (Test `test_zero_sum_is_stable_for_tiny_spread`). Die Toleranz des Lösers liegt bei 1e-7: der Vergleich in der App nennt Gleichheit ab 1e-6.
- **Die Beweisidee wurde gemessen und per Test abgesichert, nicht nur behauptet:** Gleichverteilung sichert das Mittel für beide Seiten (Gleichheit bis 1e-12), der linprog-Wert gleicht dem Mittel bis 1e-8 (96 Instanzen).
- **Port:** 10068 ist nur vergeben (nicht in `.claude/launch.json`).

## Ehrliche Grenzen

- **Elo-Erwartung mit festem Remisanteil ist eine Annahme,** keine Messung an Partien. Echte Remisraten hängen von Spielern und Stärke ab; Farbe (Weiß, Schwarz) und Heimvorteil sind nicht modelliert.
- **Die Regel „höchstens 1 Brett Abweichung“ ist erfunden.** Wie die Regeln realer Wettbewerbe aussehen, ist hier nicht geprüft; ihr Wortlaut ist nicht nachgelesen. Die Regelwirkung (0,23 bis 0,86 Prozentpunkte) gilt für diese Regel und diese Mannschaften. Der Spielwert 50,00 % im Preset „Gleicher Schnitt, A mit Stars“ folgt aus der Symmetrie beider Elo-Listen um 2600 (A 2800, 2700, 2500, 2400 gegen B 2650, 2650, 2550, 2550, also ±200 und ±100 gegen ±50): Spiegeln aller Elo-Abstände bildet jede Paarung auf eine mit Auszahlung 1 − x ab; bei gleichem Schnitt ohne diese Symmetrie ist der Spielwert im Allgemeinen nicht 50 %.
- **Nullsumme und Kenntnis aller Elo-Zahlen:** beide Seiten wollen die Auszahlung maximieren und kennen die Elo-Zahlen beider Mannschaften; Mannschaften mit anderen Zielen (Klassenerhalt, Tabellenstand) und unvollständiges Wissen über die Stärke sind nicht modelliert.
- **Die Bretter sind unabhängig.** Müdigkeit, Druck und der Stand des Kampfes wirken nicht auf andere Bretter; eine Aufstellung wird einmal gewählt, nicht nach Brettergebnissen angepasst.
- **Nur der Mannschaftssieg zählt (1, ½, 0).** Ligen mit Wertung nach Brettpunkten haben eine andere Auszahlung.
- **Die Spanne 0,62 bis 1,73 Prozentpunkte gilt für n = 4 und die Remisanteile 0,2 und 0,6** (bei δ = 1 sind es im Standardfall 2,23 und 3,72); die Messreihe über n gilt für erzeugte Mannschaften mit gleichem Abstand und gleicher Spannweite, B jeweils 50 Elo unter A. Wie sich der Informationswert für andere Formen der Mannschaften mit n verhält, ist nicht gemessen.
- **Aufzählung bis n = 8** (40.320 Paarungen). Für größere n wird nichts behauptet; die beste Antwort des Wissenden ist das „Team-Order-Problem“ der Literatur (siehe unten), über dessen Schwere diese Demo nichts sagt.
- **Reiter Repertoire: alle Zahlen erfunden.** Er sagt nichts über Eröffnungen, Vorbereitung oder die Datenlage im Schach.
- **Nur mit dem Streamlit-Testrahmen (AppTest) geprüft,** nicht mit echten Mausklicks im Browser und nicht mit dem Linux-Check (Docker).

## Bewusst nicht umgesetzt

- **Reale Mannschaften, reale Wertungen, Felddaten** und Eröffnungsstatistiken.
- **Auswahl der Spieler aus einem größeren Kader,** Ersatzspieler, Wechsel nach dem Stand der Partien, Brettfarbe, Heimvorteil.
- **n über 8** und eine Näherung für die beste Antwort (Team-Order-Problem).
- **Mischen als Kernaussage und Lernverfahren im Matrixspiel:** dafür ist `nullsummenspiel-demo` da.
- **Eine echte Regel einer Liga** (nicht nachgelesen); **eine Erklärseite „verständlich erklärt“** und der PDF-Export (die Demo hat keine Ergebnisse, die man ausdrucken müsste).

## Literatur

* **Konishi, Pan und Simeonov**, Boston College, Working Paper 1025 (gelesen: Einleitung und die Abschnitte zum gleichzeitigen Aufstellen): Proposition 1 gibt den Satz von **Hamilton und Romano (1998)** wieder (selbst nicht gelesen). Bei ungerader Brettzahl, festen Siegwahrscheinlichkeiten je Paarung und Mehrheitssieg ist gleichverteiltes Aufstellen ein Gleichgewicht, und in jedem Gleichgewicht gewinnt A so oft wie bei ausgelosten Paarungen.
* **Aziz, Gan, Lisowski und Pourmiri**, „The Team Order Problem: Maximizing the Probability of Matching Being Large Enough“, arXiv 2605.21234: beste Antwort auf eine bekannte Aufstellung des Gegners; ein Näherungsschema (PTAS, für Wahrscheinlichkeiten mit festem Abstand zu 0 und 1) und lösbare Spezialfälle.
* Nur aus Suchergebnissen, nicht gelesen: Fu, Lu und Pan (2015) und Rehsmann.

Die Fassung dieser Demo (auch gerade Brettzahl, Remis, Wertung Sieg + ½ Remis) steht hier nach **eigener Herleitung und Messung**. Keine Zahl dieser README stammt aus der Literatur.

## Verifikation

- **Kern:** Handrechnungen auf Mini-Instanzen, Orakel (Aufzählung, linprog im eigenen Aufbau, Stützenaufzählung, Nachspielen), Eigenschaftstests, Randfälle (n = 2 und n = 8, δ = 0 und δ = 1, Elo 1000 gegen 3000, gleiche Elo in einer Mannschaft, eine einzige erlaubte Aufstellung, Eingabefehler).
- **Presets:** vollständig, Werte innerhalb der Reglergrenzen, Standard-Preset gleich Standardeinstellung, jede Hilfe gegen die Rechnung.
- **Oberfläche:** AppTest: jeder Knopf, jeder Regler an Minimum und Maximum, alle Minima und alle Maxima zugleich, jede Option jeder Auswahl, Eingabefehler, andere Bretterzahlen (2, 3, 8), Permalink mit ungültigen Werten, Kennzahlen aus den Reglerwerten (Kernwerte im deutschen Format), Verdikte gegen die Kernrechnung, Footer, Laufzeit-Importe.
- **Layout:** Schnellstart oben in der Seitenleiste, fester Kopf, aktives Preset hervorgehoben; jede Regleränderung hebt die Markierung auf (`tests/test_layout.py`).
- **Nicht geprüft:** Docker/Linux-Check, Browseransicht (KaTeX, Sticky-Kopf, Plotly), Lesetest der Texte.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Canary |
| `.gitignore` | venv, Caches, Streamlit-Secrets |
| `.streamlit/config.toml` | Streamlit-Einstellungen (keine Nutzungsstatistik) |
| `app.py` | Streamlit-App: zwei Reiter, Experimente, Gegenprobe, Annahmen, Formeln |
| `afs_algorithm.py` | Kern: Brett, Faltung, Paarungen, erlaubte Aufstellungen, Matrix, Wissensstufen, lineares Programm, Nachspielen |
| `afs_constants.py` | Regler-Grenzen, feste Annahmen, Farben, Presets |
| `afs_evaluation.py` | Analyse, Messreihen, Verdikte als reine Funktionen |
| `afs_layout.py` | Fester Kopf (Stylesheet) |
| `afs_presets.py` | Permalink (Begrenzen), Presets (Schnellstart in der Seitenleiste, aktives Preset hervorgehoben), Zufalls-Seed-Button |
| `afs_repertoire.py` | Reiter Repertoire: erfundene Matrix, Wissensstufen, Messreihe über h, Verdikte |
| `afs_rng.py` | SplitMix64, wörtliche Kopie der geprüften Vorlage |
| `afs_scenario.py` | Elo-Listen lesen und prüfen, erzeugte Mannschaften der Messreihen |
| `afs_visualization.py` | Plotly-Abbildungen (Achsen gesperrt) |
| `requirements-dev.txt` | Laufzeit plus pytest |
| `requirements.txt` | Laufzeit-Bibliotheken (ungepinnt): Streamlit, NumPy, SciPy, Plotly |
| `tests/` | Handrechnungen, Orakel, Eigenschaften, Claims, Verdikte, Randfälle, Presets, Repertoire, Abbildungen, Layout, AppTest, Footer, Laufzeit-Importe, Kopie-Test |

## Tests

**205 Tests**, grün; Laufzeit unter Windows im Test-venv seriell **63 Sekunden** bei geringer Last (der größte Einzeltest ist der 8-Bretter-Lauf mit einer eingeschränkten Seite, 19 Sekunden). Aufruf: `pytest tests/ -q`. Unter hoher Last durch parallele Sitzungen dauerte derselbe Lauf mehrfach ein Vielfaches (ein Lauf mit `-n 6` und ein serieller Gesamtlauf wurden abgebrochen); dabei meldete der Python-Fehlerhandler in drei Läufen „Windows fatal exception: access violation“ (Python 3.14, Windows, in Streamlit-AppTest-Läufen, jedes Mal mit anderem Stack ohne Bezug zum Demo-Code; in zwei Läufen liefen die Tests danach grün weiter, in einem (mit `-n 6`) kam danach bis zum Abbruch keine weitere Ausgabe; die Ursache ist nicht geklärt, ein reiner Rechenlauf mit acht Brettern ohne Streamlit zeigte es in zwei Durchgängen nicht).

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly, NumPy und SciPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Wettbewerbsverzerrung: Reihenfolge und Anreize](https://sebastianhanisch.net/konzepte-wettbewerbsverzerrung.html).
