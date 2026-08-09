# Crosscheck: ciśnienie nasycenia i gęstości N2O

**Wielkość krytyczna:** p_sat(T), rho_l(T) — fundament całego budżetu ciśnień.

**Tor podstawowy:** CoolProp 7.x, EOS Lemmon–Span 2006 (`props/n2o.py`).

**Drugi tor (wartości wpisane ręcznie, do niezależnego potwierdzenia w NIST
WebBook — status: DO POTWIERDZENIA, patrz A-VISC dla lepkości):**

| T [°C] | p_sat [bar] | rho_l [kg/m³] | rho_v [kg/m³] |
|-------:|------------:|--------------:|--------------:|
| 0      | 31.22       | 907.1         | 85.2          |
| 10     | 40.01       | 852.2         | 114.9         |
| 20     | 50.53       | 785.1         | 158.0         |
| 30     | 63.08       | 688.1         | 232.7         |
| 35     | 70.31       | 589.5         | 320.7         |

Punkt krytyczny: 36.37 °C / 72.45 bar / 452.9 kg/m³.

**Test:** `sim/tests/test_n2o_props.py` (±2% p_sat, ±1.5% rho_l) oraz
`verify/tests/test_crosscheck.py` (niezależnie od zorza_sim).

**Wniosek dla tankowania:** 2.4 kg / 4.35 l = 551.7 kg/m³ > 452.9 kg/m³
(gęstość krytyczna) ⇒ podgrzany zamknięty zbiornik przechodzi przez
hydrauliczne zapełnienie (~35.8 °C) i dalej ciśnienie rośnie stromo po
izochorze cieczy. Stąd twardy limit `max_pad_temperature: 30 degC` +
obowiązkowy relief (BOM 3310).
