"""German / English UI texts.  Use tr(key, lang)."""
from __future__ import annotations

TEXTS: dict[str, dict[str, str]] = {
    # ---------------------------------------------------------------- general
    "title": {"de": "Leistung & Netzqualität im Niederspannungsnetz",
              "en": "Power & Power Quality in a Low-Voltage Grid"},
    "subtitle": {"de": "Wirk-/Blindleistung, Spannungsfall und Oberschwingungen – interaktiv",
                 "en": "Active/reactive power, voltage drop and harmonics – interactive"},
    "language": {"de": "Sprache", "en": "Language"},
    "scenario": {"de": "Szenario", "en": "Scenario"},
    "sec_grid": {"de": "MS-Netz (Verknüpfungspunkt)", "en": "MV grid (point of connection)"},
    "sec_trafo": {"de": "Transformator", "en": "Transformer"},
    "sec_line": {"de": "Leitung", "en": "Line"},
    "sec_load": {"de": "Last", "en": "Load"},
    "sec_pfc": {"de": "Kompensation an der Sammelschiene", "en": "PF correction at busbar"},
    # ---------------------------------------------------------------- scenarios
    "sc_strong_urban": {"de": "Starkes städtisches Netz", "en": "Strong urban grid"},
    "sc_weak_rural": {"de": "Schwaches ländliches Netz", "en": "Weak rural grid"},
    "sc_long_ohl_q": {"de": "Lange Freileitung – Blindleistung", "en": "Long overhead line – reactive power"},
    "sc_pfc_resonance": {"de": "Kompensation – Resonanz", "en": "PF correction – resonance"},
    "sc_led_office": {"de": "Bürogebäude mit LED / IT", "en": "Office building with LED / IT"},
    "sc_pv_feed_in": {"de": "PV-Einspeisung am Kabelende", "en": "PV feed-in at cable end"},
    "scd_strong_urban": {
        "de": "Hohe Kurzschlussleistung, kurzes Kabel. Der Frequenzumrichter verursacht nur geringe "
              "Spannungsverzerrung. Vergleiche mit dem schwachen Netz!",
        "en": "High short-circuit power, short cable. The drive causes only little voltage "
              "distortion. Compare with the weak grid!"},
    "scd_weak_rural": {
        "de": "Kleiner Trafo, lange Freileitung: Spannungsfall und THDu an der Last sind hoch, obwohl die "
              "Last klein ist. Erhöhe Sₖ\" oder die Trafoleistung und beobachte THDu.",
        "en": "Small transformer, long overhead line: voltage drop and THDu at the load are high although "
              "the load is small. Increase Sₖ\" or the transformer rating and watch THDu."},
    "scd_long_ohl_q": {
        "de": "Bei Freileitungen dominiert X. Der Spannungsfall wird vor allem durch Blindleistung "
              "verursacht. Kompensiere mit dem C-Anteil der Last (ca. 40 kvar) und beobachte U an der Last.",
        "en": "On overhead lines X dominates, so the voltage drop is mainly caused by reactive power. "
              "Compensate with the load's C part (~40 kvar) and watch U at the load."},
    "scd_pfc_resonance": {
        "de": "Unverdrosselte Kompensation bildet mit der Netzinduktivität einen Parallelschwingkreis nahe "
              "der 7. Harmonischen. Wähle eine Verdrosselung p = 7 % und vergleiche THDu.",
        "en": "Non-detuned capacitors form a parallel resonance with the grid inductance near the 7th "
              "harmonic. Select a detuning reactor p = 7 % and compare THDu."},
    "scd_led_office": {
        "de": "Einphasige Schaltnetzteile erzeugen viel 3. Harmonische. Diese addiert sich im "
              "Neutralleiter und wird im Dreieck des Dyn-Trafos ‚gefangen‘ – im MS-Netz ist sie nicht sichtbar.",
        "en": "Single-phase power supplies produce a lot of 3rd harmonic. It adds up in the neutral and "
              "is ‘trapped’ in the delta winding of the Dyn transformer – invisible in the MV grid."},
    "scd_pv_feed_in": {
        "de": "Rückspeisung über ein Kabel: Weil beim Kabel R dominiert, hebt die Wirkleistung die "
              "Spannung an. Erhöhe die Länge und beobachte die Spannungsgrenze +10 %.",
        "en": "Feed-in through a cable: since R dominates in cables, active power raises the voltage. "
              "Increase the length and watch the +10 % voltage limit."},
    # ---------------------------------------------------------------- inputs
    "u_mv": {"de": "Nennspannung MS [kV]", "en": "MV nominal voltage [kV]"},
    "sk": {"de": "Kurzschlussleistung Sₖ\" [MVA]", "en": "Short-circuit power Sₖ\" [MVA]"},
    "rx": {"de": "R/X-Verhältnis Netz", "en": "Grid R/X ratio"},
    "tr_sr": {"de": "Bemessungsleistung Sᵣ", "en": "Rated power Sᵣ"},
    "tr_uk": {"de": "Kurzschlussspannung uₖ [%]", "en": "Short-circuit voltage uₖ [%]"},
    "tr_ur": {"de": "Ohmscher Anteil uᵣ [%]", "en": "Resistive part uᵣ [%]"},
    "u0": {"de": "Leerlaufspannung sekundär [V]", "en": "Secondary no-load voltage [V]"},
    "u0_help": {"de": "Entspricht der Stufenstellung des Transformators.",
                "en": "Corresponds to the transformer tap position."},
    "line_kind": {"de": "Leitungsart", "en": "Line kind"},
    "cable": {"de": "Kabel", "en": "Cable"},
    "ohl": {"de": "Freileitung", "en": "Overhead line"},
    "line_type": {"de": "Leitertyp", "en": "Conductor type"},
    "line_len": {"de": "Länge [m]", "en": "Length [m]"},
    "line_manual": {"de": "R′/X′ manuell eingeben", "en": "Enter R′/X′ manually"},
    "line_r": {"de": "R′ [Ω/km]", "en": "R′ [Ω/km]"},
    "line_x": {"de": "X′ [Ω/km]", "en": "X′ [Ω/km]"},
    "p_r": {"de": "R-Anteil: Wirkleistung P [kW]", "en": "R part: active power P [kW]"},
    "q_l": {"de": "L-Anteil: induktive Blindleistung Q [kvar]", "en": "L part: inductive reactive power Q [kvar]"},
    "q_c": {"de": "C-Anteil: kapazitive Blindleistung Q [kvar]", "en": "C part: capacitive reactive power Q [kvar]"},
    "load_help": {"de": "R, L und C als konstante Impedanzen, angegeben bei 400 V.",
                  "en": "R, L and C as constant impedances, rated at 400 V."},
    "nl_type": {"de": "Nichtlineare Last", "en": "Non-linear load"},
    "nl_vfd": {"de": "6-Puls-Gleichrichter / Frequenzumrichter", "en": "6-pulse rectifier / VFD"},
    "nl_smps": {"de": "Schaltnetzteile / LED (1-phasig)", "en": "Switch-mode PSU / LED (1-phase)"},
    "nl_inverter": {"de": "Wechselrichter AFE (E-Auto / PV)", "en": "AFE inverter (EV / PV)"},
    "p_nl": {"de": "Nichtlineare Last: P [kW]", "en": "Non-linear load: P [kW]"},
    "feed_in": {"de": "Einspeisung (PV) statt Bezug", "en": "Feed-in (PV) instead of consumption"},
    "pfc_q": {"de": "Kompensationsleistung Qc [kvar]", "en": "Capacitor bank Qc [kvar]"},
    "pfc_p": {"de": "Verdrosselung p", "en": "Detuning p"},
    "pfc_none": {"de": "unverdrosselt", "en": "not detuned"},
    "line_info": {"de": "R′ = {r:.3f} Ω/km · X′ = {x:.3f} Ω/km · Iz ≈ {iz:.0f} A",
                  "en": "R′ = {r:.3f} Ω/km · X′ = {x:.3f} Ω/km · Iz ≈ {iz:.0f} A"},
    "trafo_info": {"de": "Typische Werte: uₖ = {uk:.1f} %, Pₖ = {pk:.2f} kW",
                   "en": "Typical values: uₖ = {uk:.1f} %, Pₖ = {pk:.2f} kW"},
    # ---------------------------------------------------------------- KPIs
    "k_u_load": {"de": "Spannung an der Last", "en": "Voltage at load"},
    "k_du": {"de": "Spannungsfall gesamt", "en": "Total voltage drop"},
    "k_cos_mv": {"de": "cos φ am MS-Netz", "en": "cos φ at MV grid"},
    "k_thd_b": {"de": "THDu Sammelschiene", "en": "THDu busbar"},
    "k_thd_l": {"de": "THDu Last", "en": "THDu load"},
    "k_sk_b": {"de": "Sₖ\" Sammelschiene", "en": "Sₖ\" busbar"},
    # ---------------------------------------------------------------- warnings
    "w_u_low": {"de": "Spannung an der Last unter −10 % Uₙ (EN 50160).",
                "en": "Voltage at load below −10 % Uₙ (EN 50160)."},
    "w_u_high": {"de": "Spannung an der Last über +10 % Uₙ (EN 50160).",
                 "en": "Voltage at load above +10 % Uₙ (EN 50160)."},
    "w_line": {"de": "Leitung überlastet: I = {i:.0f} A > Iz ≈ {iz:.0f} A.",
               "en": "Line overloaded: I = {i:.0f} A > Iz ≈ {iz:.0f} A."},
    "w_trafo": {"de": "Transformator überlastet: {pct:.0f} % von Sᵣ.",
                "en": "Transformer overloaded: {pct:.0f} % of Sᵣ."},
    "w_thd": {"de": "THDu an {node} = {v:.1f} % > 8 % (EN 50160).",
              "en": "THDu at {node} = {v:.1f} % > 8 % (EN 50160)."},
    "w_hd": {"de": "Einzelharmonische an {node} über dem Grenzwert: {orders}.",
             "en": "Individual harmonics at {node} above limit: {orders}."},
    "w_cap": {"de": "Kondensatorstrom {r:.2f} × I₁ > 1,3 × I₁ (IEC 60831) – Überlastung durch Oberschwingungen.",
              "en": "Capacitor current {r:.2f} × I₁ > 1.3 × I₁ (IEC 60831) – overload by harmonics."},
    "w_resonance": {"de": "Parallelresonanz bei h ≈ {h:.1f} ({f:.0f} Hz) liegt nahe an einer Harmonischen der Last.",
                    "en": "Parallel resonance at h ≈ {h:.1f} ({f:.0f} Hz) is close to a harmonic of the load."},
    "all_ok": {"de": "Alle Grenzwerte eingehalten.", "en": "All limits met."},
    # ---------------------------------------------------------------- nodes
    "node_q": {"de": "MS-Netz", "en": "MV grid"},
    "node_b": {"de": "Sammelschiene", "en": "Busbar"},
    "node_l": {"de": "Last", "en": "Load"},
    # ---------------------------------------------------------------- tabs
    "tab_values": {"de": "Werte", "en": "Values"},
    "tab_phasor": {"de": "Zeiger & Leistung", "en": "Phasors & power"},
    "tab_harm": {"de": "Oberschwingungen", "en": "Harmonics"},
    "tab_pfc": {"de": "Kompensation & Resonanz", "en": "PFC & resonance"},
    "tab_theory": {"de": "Formeln", "en": "Formulas"},
    "sld": {"de": "Einpoliges Schema", "en": "Single-line diagram"},
    # ---------------------------------------------------------------- tables
    "col_node": {"de": "Knoten", "en": "Node"},
    "col_elem": {"de": "Betriebsmittel", "en": "Equipment"},
    "col_loading": {"de": "Auslastung", "en": "Loading"},
    "col_ploss": {"de": "Verluste P [kW]", "en": "Losses P [kW]"},
    "col_qcons": {"de": "Blindleistungsbedarf Q [kvar]", "en": "Reactive demand Q [kvar]"},
    "col_z": {"de": "Impedanz R + jX [mΩ]", "en": "Impedance R + jX [mΩ]"},
    "el_grid": {"de": "MS-Netz (auf 400 V bezogen)", "en": "MV grid (referred to 400 V)"},
    "el_trafo": {"de": "Transformator", "en": "Transformer"},
    "el_line": {"de": "Leitung", "en": "Line"},
    "el_pfc": {"de": "Kompensation", "en": "PF correction"},
    "loads_title": {"de": "Lastanteile (Grundschwingung)", "en": "Load components (fundamental)"},
    "harm_losses": {"de": "Zusätzliche Verluste durch Oberschwingungen", "en": "Additional losses due to harmonics"},
    # ---------------------------------------------------------------- phasor tab
    "phasor_title": {"de": "Zeiger an der Last (Uₗ bei 0°)",
                     "en": "Phasors at load (Uₗ at 0°)"},
    "scaled": {"de": "skaliert", "en": "scaled"},
    "phasor_zoom": {"de": "Spannungsfall-Dreieck (vergrößert)", "en": "Voltage-drop triangle (zoomed)"},
    "phasor_note": {"de": "Ströme sind für die Darstellung skaliert. Spannungen: Strangwerte (Leiter–N).",
                    "en": "Currents are scaled for display. Voltages are phase-to-neutral values."},
    "tri_load": {"de": "Leistungsdreieck Last", "en": "Power triangle at load"},
    "tri_mv": {"de": "Leistungsdreieck MS-Netz", "en": "Power triangle at MV grid"},
    "expl_phasor": {
        "de": "Der Strom erzeugt an jedem Betriebsmittel einen Spannungsfall **I·R** (parallel zum Strom) "
            "und **j·I·X** (90° voraus). Die Netzspannung E ist die Summe aller Zeiger. Der Längsspannungsfall "
            "bestimmt den Betrag von U: ΔU ≈ (R·P + X·Q)/U. Bei Kabeln (R ≫ X) zählt vor allem P, bei "
            "Freileitungen und Transformatoren (X ≫ R) vor allem Q.",
        "en": "The current causes a voltage drop **I·R** (parallel to the current) and **j·I·X** (90° ahead) "
            "across each element. The source voltage E is the sum of all phasors. The longitudinal drop "
            "determines the magnitude of U: ΔU ≈ (R·P + X·Q)/U. In cables (R ≫ X) P matters most, in "
            "overhead lines and transformers (X ≫ R) Q matters most."},
    # ---------------------------------------------------------------- harmonics tab
    "node_select": {"de": "Knoten", "en": "Node"},
    "wave_u": {"de": "Spannung Leiter–N", "en": "Voltage phase–N"},
    "wave_i": {"de": "Ströme", "en": "Currents"},
    "ideal_sine": {"de": "ideale Sinusspannung", "en": "ideal sine wave"},
    "i_load_wave": {"de": "Laststrom (Leiter)", "en": "Load current (phase)"},
    "i_n_wave": {"de": "Neutralleiterstrom", "en": "Neutral current"},
    "spec_u": {"de": "Spannungsspektrum Uₕ/U₁", "en": "Voltage spectrum Uₕ/U₁"},
    "spec_i": {"de": "Stromspektrum der Last Iₕ [A]", "en": "Load current spectrum Iₕ [A]"},
    "limit": {"de": "Grenzwert EN 50160", "en": "EN 50160 limit"},
    "m_thdi": {"de": "THDi Last", "en": "THDi load"},
    "m_in": {"de": "Neutralleiterstrom", "en": "Neutral current"},
    "m_lambda": {"de": "Leistungsfaktor λ", "en": "Power factor λ"},
    "m_cos": {"de": "Verschiebungsfaktor cos φ₁", "en": "Displacement factor cos φ₁"},
    "expl_harm": {
        "de": "Die nichtlineare Last wirkt als **Oberschwingungs-Stromquelle**. Die Spannungsverzerrung "
            "entsteht am Netz: Uₕ = Iₕ · Zₕ mit Zₕ ≈ R + j·h·X. Je höher die "
            "Kurzschlussleistung (kleines Z), desto geringer THDu – bei gleichem Strom. "
            "Die 3., 9., 15. … Harmonische sind Nullsystem: Sie addieren sich im Neutralleiter (Iₙ = 3·I₃) "
            "und fließen nicht ins MS-Netz (Dreieckwicklung). λ = P/S ist wegen der Verzerrung kleiner als cos φ₁.",
        "en": "The non-linear load acts as a **harmonic current source**. Voltage distortion arises at the grid "
            "impedance: Uₕ = Iₕ · Zₕ with Zₕ ≈ R + j·h·X. The higher the short-circuit power "
            "(small Z), the lower THDu – for the same current. The 3rd, 9th, 15th … harmonics are zero sequence: "
            "they add up in the neutral (Iₙ = 3·I₃) and do not flow into the MV grid (delta winding). "
            "λ = P/S is smaller than cos φ₁ because of the distortion."},
    # ---------------------------------------------------------------- PFC tab
    "scan_title": {"de": "Netzimpedanz an der Sammelschiene über der Frequenz",
                   "en": "Grid impedance at busbar vs. frequency"},
    "with_pfc": {"de": "mit Kompensation", "en": "with PF correction"},
    "without_pfc": {"de": "ohne Kompensation", "en": "without PF correction"},
    "load_harmonics": {"de": "Harmonische der Last", "en": "Load harmonics"},
    "m_hres": {"de": "Parallelresonanz (Näherung)", "en": "Parallel resonance (estimate)"},
    "m_hpeak": {"de": "Impedanzmaximum", "en": "Impedance peak"},
    "m_hseries": {"de": "Reihenresonanz Drossel–C", "en": "Series resonance reactor–C"},
    "m_icap": {"de": "Kondensatorstrom Iᵣₘₛ/I₁", "en": "Capacitor current Iᵣₘₛ/I₁"},
    "no_pfc_info": {"de": "Keine Kompensation aktiv. Wähle links eine Kompensationsleistung Qc.",
                    "en": "No PF correction active. Select a capacitor bank Qc on the left."},
    "expl_pfc": {
        "de": "Kondensatoren an der Sammelschiene bilden mit der Netz- und Trafoinduktivität einen "
            "**Parallelschwingkreis**: hᵣ ≈ √(Sₖ/Qc). Liegt hᵣ nahe einer Harmonischen der "
            "Last (5, 7, 11 …), werden diese Ströme verstärkt und THDu steigt stark an. Eine **Verdrosselung** "
            "(Reihendrossel, p = Xₗ/Xc) verschiebt die Reihenresonanz auf h = 1/√p (z. B. 7 % → 189 Hz) "
            "unter die 5. Harmonische: Oberhalb davon wirkt der Zweig induktiv, die Resonanz verschwindet.",
        "en": "Capacitors at the busbar form a **parallel resonant circuit** with the grid and transformer "
            "inductance: hᵣ ≈ √(Sₖ/Qc). If hᵣ is close to a load harmonic (5, 7, 11 …), "
            "these currents are amplified and THDu rises sharply. A **detuning reactor** (series reactor, "
            "p = Xₗ/Xc) moves the series resonance to h = 1/√p (e.g. 7 % → 189 Hz), below the 5th "
            "harmonic: above it the branch is inductive and the resonance disappears."},
    # ---------------------------------------------------------------- theory tab
    "th_imp": {"de": "1 · Impedanzen (bezogen auf 400 V)", "en": "1 · Impedances (referred to 400 V)"},
    "th_sk": {"de": "2 · Kurzschlussleistung (IEC 60909, c = 1,1)", "en": "2 · Short-circuit power (IEC 60909, c = 1.1)"},
    "th_du": {"de": "3 · Spannungsfall", "en": "3 · Voltage drop"},
    "th_pq": {"de": "4 · Leistung", "en": "4 · Power"},
    "th_harm": {"de": "5 · Oberschwingungen", "en": "5 · Harmonics"},
    "th_model": {"de": "Modellannahmen", "en": "Model assumptions"},
    "th_model_text": {
        "de": "- Symmetrisches Drehstromsystem, einphasiges Ersatzschaltbild, 50 Hz, alle Größen auf 400 V bezogen.\n"
              "- R, L, C der Last als konstante Impedanz (bei 400 V), nichtlineare Last als konstante Leistung.\n"
              "- Oberschwingungen: sinusförmige Netzspannung, Last = Stromquelle, jede Ordnung h separat gerechnet.\n"
              "- Skin-Effekt vereinfacht: Leitung Rₕ = R·(1 + 0,646h²/(192 + 0,518h²)), Trafo/Netz Rₕ = R·√h.\n"
              "- Nullsystem (3., 9. …): nur Trafo (Dyn) + Leitung mit R₀ = 4R, X₀ ≈ 3…3,5X.\n"
              "- Typische Daten – keine Herstellerangaben. Leitungsdaten bei 20 °C.",
        "en": "- Balanced three-phase system, single-phase equivalent, 50 Hz, all values referred to 400 V.\n"
              "- R, L, C of the load as constant impedance (at 400 V), non-linear load as constant power.\n"
              "- Harmonics: sinusoidal grid voltage, load = current source, each order h solved separately.\n"
              "- Simplified skin effect: line Rₕ = R·(1 + 0.646h²/(192 + 0.518h²)), transformer/grid Rₕ = R·√h.\n"
              "- Zero sequence (3rd, 9th …): transformer (Dyn) + line with R₀ = 4R, X₀ ≈ 3…3.5X only.\n"
              "- Typical data – not manufacturer data. Line data at 20 °C."},
    "approx": {"de": "Näherung", "en": "Approximation"},
    "exact": {"de": "exakt (Lastfluss)", "en": "exact (load flow)"},
    "footer": {"de": "Lehr-App · Vereinfachtes Modell – nicht für Planung oder Bemessung verwenden.",
               "en": "Teaching app · Simplified model – not for planning or design."},
    # ---------------------------------------------------------------- navigation
    "nav_lv": {"de": "Leistung & Netzqualität (NS)", "en": "Power & power quality (LV)"},
    "nav_pc": {"de": "Petersen-Spule (MS)", "en": "Petersen coil (MV)"},
}

# ---------------------------------------------------------------- Petersen coil page
TEXTS.update({
    "pc_title": {"de": "Resonanzsternpunkterdung mit Petersen-Spule",
                 "en": "Resonant earthing with a Petersen coil"},
    "pc_subtitle": {"de": "Verlagerungsspannung, Abstimmung und Reststrom im MS-Netz – interaktiv",
                    "en": "Displacement voltage, tuning and residual current in an MV network – interactive"},
    "pc_preset": {"de": "Netzbeispiel", "en": "Example network"},
    "pc_pr_cable_urban": {"de": "Städtisches Kabelnetz (sehr symmetrisch)",
                          "en": "Urban cable network (very symmetric)"},
    "pc_pr_ohl_rural": {"de": "Ländliches Freileitungsnetz (unsymmetrisch)",
                        "en": "Rural overhead network (unbalanced)"},
    "pc_pr_mixed": {"de": "Gemischtes Netz", "en": "Mixed network"},
    "pc_pr_fault_high_ohmic": {"de": "Hochohmiger Erdschluss in L1", "en": "High-resistance earth fault in L1"},
    "pc_prd_cable_urban": {
        "de": "Kabel sind fast perfekt symmetrisch. Die Resonanzkurve ist flach und kaum auswertbar – "
              "deshalb speisen Regler hier oft einen Hilfsstrom ein.",
        "en": "Cables are almost perfectly symmetric. The resonance curve is flat and hard to evaluate – "
              "that's why coil controllers often inject an auxiliary current here."},
    "pc_prd_ohl_rural": {
        "de": "Nicht verdrillte Freileitungen haben ungleiche Erdkapazitäten. Schon im Normalbetrieb "
              "entsteht eine deutliche Verlagerungsspannung. Verstelle die Spule und beobachte U₀.",
        "en": "Untransposed overhead lines have unequal earth capacitances. Even in normal operation "
              "there is a clear displacement voltage. Move the coil and watch U₀."},
    "pc_prd_mixed": {
        "de": "Typisches 20-kV-Netz mit 100 A kapazitivem Erdschlussstrom. Halbiere die Dämpfung: "
              "Das Maximum verdoppelt sich und die Kurve wird schmaler.",
        "en": "Typical 20 kV network with 100 A capacitive earth-fault current. Halve the damping: "
              "the peak doubles and the curve gets narrower."},
    "pc_prd_fault_high_ohmic": {
        "de": "Ein Erdschluss über 2 kΩ (z. B. Baum in der Leitung). U₀ steigt nur auf einen Teil von U_LE. "
              "Je besser die Abstimmung, desto grösser U₀ – darum erkennt man hochohmige Fehler im "
              "gelöschten Netz gut.",
        "en": "An earth fault through 2 kΩ (e.g. a tree in the line). U₀ rises only to part of U_LE. "
              "The better the tuning, the higher U₀ – that's why high-resistance faults are easy to "
              "detect in a resonant-earthed network."},
    "pc_sec_net": {"de": "Netz", "en": "Network"},
    "pc_sec_coil": {"de": "Petersen-Spule", "en": "Petersen coil"},
    "pc_sec_fault": {"de": "Erdschluss", "en": "Earth fault"},
    "pc_sec_line": {"de": "Leitung", "en": "Line"},
    "pc_rl": {"de": "Leitungswiderstand R_L [Ω]", "en": "Line resistance R_L [Ω]"},
    "pc_xl": {"de": "Leitungsreaktanz X_L [Ω]", "en": "Line reactance X_L [Ω]"},
    "pc_zl_help": {"de": "Pro Leiter, konzentriert vor den Erdkapazitäten (alle Kapazität und der Fehler am "
                         "Leitungsende). Faustwert 20 kV: Kabel ≈ 0,1 + j0,1 Ω/km, Freileitung ≈ 0,3 + j0,35 Ω/km.",
                   "en": "Per conductor, lumped in front of the earth capacitances (all capacitance and the fault at "
                         "the line end). Rule of thumb at 20 kV: cable ≈ 0.1 + j0.1 Ω/km, overhead line ≈ 0.3 + j0.35 Ω/km."},
    "pc_sld": {"de": "Ersatzschaltbild des Modells", "en": "Equivalent circuit of the model"},
    "pc_sld_off": {"de": "offen (Normalbetrieb)", "en": "open (healthy)"},
    "pc_un": {"de": "Nennspannung Uₙ [kV]", "en": "Nominal voltage Uₙ [kV]"},
    "pc_ic": {"de": "Kapazitiver Erdschlussstrom I_C [A]", "en": "Capacitive earth-fault current I_C [A]"},
    "pc_ic_help": {"de": "I_C = 3·ω·C·U_LE. Faustwert 20 kV: Kabel ≈ 2–4 A/km, Freileitung ≈ 0,05 A/km.",
                   "en": "I_C = 3·ω·C·U_LE. Rule of thumb at 20 kV: cable ≈ 2–4 A/km, overhead line ≈ 0.05 A/km."},
    "pc_dc": {"de": "Abweichung C{i} [%]", "en": "Deviation C{i} [%]"},
    "pc_dc_help": {"de": "Unsymmetrie der Erdkapazitäten gegenüber dem Mittelwert.",
                   "en": "Unbalance of the earth capacitances relative to their mean."},
    "pc_dline": {"de": "Ableitung des Netzes [% von I_C]", "en": "Network leakage [% of I_C]"},
    "pc_dline_help": {"de": "Wirkstrom über Isolation, Verschmutzung, Ableitungen.",
                      "en": "Active current through insulation, pollution, leakage."},
    "pc_il": {"de": "Spulenstellung I_L [A]", "en": "Coil setting I_L [A]"},
    "pc_il_help": {"de": "Strom der Spule bei voller Verlagerungsspannung U_LE. 0 A = isoliertes Netz.",
                   "en": "Coil current at full displacement voltage U_LE. 0 A = isolated network."},
    "pc_dcoil": {"de": "Spulenverluste [% von I_L]", "en": "Coil losses [% of I_L]"},
    "pc_tune": {"de": "Auf Resonanz abstimmen", "en": "Tune to resonance"},
    "pc_fault_phase": {"de": "Erdschluss in", "en": "Earth fault in"},
    "pc_healthy": {"de": "kein (Normalbetrieb)", "en": "none (healthy)"},
    "pc_rf": {"de": "Fehlerwiderstand R_F [Ω]", "en": "Fault resistance R_F [Ω]"},
    "pc_rf_help": {"de": "0 Ω = satter Erdschluss.", "en": "0 Ω = bolted earth fault."},
    "pc_k_u0": {"de": "Verlagerungsspannung U₀", "en": "Displacement voltage U₀"},
    "pc_k_v": {"de": "Verstimmung v", "en": "Detuning v"},
    "pc_k_d": {"de": "Dämpfung d", "en": "Damping d"},
    "pc_k_k": {"de": "Unsymmetrie k", "en": "Unbalance k"},
    "pc_k_l": {"de": "Spule L / X_L", "en": "Coil L / X_L"},
    "pc_k_if": {"de": "Strom an der Fehlerstelle", "en": "Current at fault"},
    "pc_k_ires": {"de": "Reststrom (satter ES)", "en": "Residual current (bolted)"},
    "pc_over": {"de": "überkomp.", "en": "over-comp."},
    "pc_under": {"de": "unterkomp.", "en": "under-comp."},
    "pc_ch_res": {"de": "Resonanzkurve im Normalbetrieb", "en": "Resonance curve (healthy network)"},
    "pc_ch_ires": {"de": "Reststrom bei sattem Erdschluss in L{ph}", "en": "Residual current, bolted fault in L{ph}"},
    "pc_ch_ph": {"de": "Zeigerbild (Erde E im Ursprung)", "en": "Phasor diagram (earth E at origin)"},
    "pc_exact": {"de": "exakt (Knotengleichung)", "en": "exact (node equation)"},
    "pc_approx": {"de": "Näherung k/√(d²+v²)", "en": "approximation k/√(d²+v²)"},
    "pc_setting": {"de": "Spulenstellung", "en": "coil setting"},
    "pc_ires_approx": {"de": "Näherung I_C·√(d²+v²)", "en": "approximation I_C·√(d²+v²)"},
    "pc_src": {"de": "Quelle ab N", "en": "source from N"},
    "pc_le": {"de": "Leiter–Erde", "en": "line-to-earth"},
    "pc_w_fault": {"de": "Erdschluss in L{ph}: Leiter–Erde-Spannungen der gesunden Leiter "
                         "{u2:.2f} / {u3:.2f} · U_LE.",
                   "en": "Earth fault in L{ph}: line-to-earth voltages of the healthy conductors "
                         "{u2:.2f} / {u3:.2f} · U_LE."},
    "pc_tab_expl": {"de": "Erklärung", "en": "Explanation"},
    "pc_tab_form": {"de": "Formeln", "en": "Formulas"},
    "pc_expl": {
        "de": "**Was ist U₀?** Die Spannung zwischen Sternpunkt N und Erde. Sie verschiebt alle drei "
              "Leiter-Erde-Spannungen um denselben Zeiger. Das Dreieck der Aussenleiterspannungen bleibt "
              "unverändert – es wird nur gegenüber Erde verschoben (Gleichtakt- bzw. Nullsystemspannung).\n\n"
              "**Woher kommt sie im Normalbetrieb?** Die Erdkapazitäten C₁, C₂, C₃ sind nie exakt gleich. "
              "Diese kleine Unsymmetrie k treibt einen Strom durch den Schwingkreis aus Spule und "
              "Erdkapazität. Bei Resonanz heben sich die Blindleitwerte auf, nur die Verluste begrenzen: "
              "U₀ wird um den Faktor 1/d grösser als im isolierten Netz.\n\n"
              "**Und beim Erdschluss?** Die Spule liefert einen induktiven Strom, der den kapazitiven "
              "Erdschlussstrom an der Fehlerstelle aufhebt. Übrig bleibt der Reststrom ≈ I_C·√(d²+v²) – "
              "klein genug, dass ein Lichtbogen von selbst erlischt.\n\n"
              "**Leitungsimpedanz:** Z_L liegt im Nullsystem als Z_L/3 in Reihe mit den Erdkapazitäten. "
              "X_L verschiebt die Resonanz leicht zu höheren I_L, R_L erhöht die Dämpfung d – das Maximum "
              "von U₀ sinkt etwas.\n\n"
              "**Ausprobieren:** Setze alle Abweichungen auf 0 % → U₀ verschwindet. Setze I_L = 0 → "
              "isoliertes Netz. Wähle einen Erdschluss und verändere R_F.",
        "en": "**What is U₀?** The voltage between the neutral N and earth. It shifts all three "
              "line-to-earth voltages by the same phasor. The triangle of line-to-line voltages stays "
              "unchanged – it is only shifted against earth (common-mode or zero-sequence voltage).\n\n"
              "**Where does it come from in normal operation?** The earth capacitances C₁, C₂, C₃ are never "
              "exactly equal. This small unbalance k drives a current through the resonant circuit formed by "
              "the coil and the earth capacitance. At resonance the susceptances cancel and only the losses "
              "limit it: U₀ becomes 1/d times larger than in the isolated network.\n\n"
              "**And during an earth fault?** The coil supplies an inductive current that cancels the "
              "capacitive earth-fault current at the fault. What remains is the residual current "
              "≈ I_C·√(d²+v²) – small enough for an arc to extinguish by itself.\n\n"
              "**Line impedance:** in the zero sequence, Z_L appears as Z_L/3 in series with the earth "
              "capacitances. X_L shifts the resonance slightly to higher I_L, R_L adds to the damping d – the "
              "peak of U₀ drops a little.\n\n"
              "**Try it:** Set all deviations to 0 % → U₀ disappears. Set I_L = 0 → isolated network. "
              "Choose an earth fault and vary R_F."},
    "pc_model": {
        "de": "Modellannahmen: ideale symmetrische Quelle, 50 Hz, stationär (keine Ausgleichsvorgänge, kein "
              "Lichtbogen), konzentrierte Erdkapazitäten je Leiter, Ableitung gleichmässig verteilt, "
              "Spulenverluste proportional zu I_L, Leitungsimpedanz konzentriert vor den Erdkapazitäten, "
              "Lasten und Trafo-Längsimpedanz vernachlässigt.",
        "en": "Model assumptions: ideal symmetric source, 50 Hz, steady state (no transients, no arc), "
              "lumped earth capacitance per conductor, leakage evenly distributed, coil losses proportional "
              "to I_L, line impedance lumped in front of the earth capacitances, loads and series impedance of the "
              "transformer neglected."},
})


def tr(key: str, lang: str, **fmt) -> str:
    s = TEXTS.get(key, {}).get(lang) or TEXTS.get(key, {}).get("en") or key
    return s.format(**fmt) if fmt else s
