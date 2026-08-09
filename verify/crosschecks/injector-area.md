# Crosscheck: pole wtryskiwacza

**Wielkość krytyczna:** pole otworów shower-head (za małe → dławienie i spadek
ciągu; za duże → mały spadek na wtryskiwaczu → sprzężenie zasilania z komorą).

**Tor podstawowy:** `feed/injector.py::design_point` — budżet ciśnień
zbiornik→linia→wtrysk→komora, SPI + korekta pola Dyera (+15%).

**Drugi tor (rachunek ręczny, sesja 2026-08-08):**

```
p0      = p_sat(20 °C)            = 50.53 bar
dp_linii ≈ 0.79 bar (port 0.20 + rura 0.14 + filtr 0.08 + zawór 0.32 + rez.)
p_wtrysk = 49.7 bar;  Pc = 35 bar  ⇒  dp_inj = 14.7 bar  (42% Pc ≥ 15% OK)
G_SPI(Cd=0.65) = 0.65 · √(2·785.1·14.7e5) = 31 225 kg/(m²·s)
A_SPI  = 0.28 / 31 225 = 8.97 mm²      (Cd 0.60: 9.71 mm²)
A_Dyer = 1.15 · A_SPI  = 10.31 mm²     (Cd 0.60: 11.17 mm²)
Wybrane: 7 × ⌀1.40 mm = 10.78 mm²  ∈ [A_SPI(0.65), A_Dyer(0.60)]  ✓
```

**Kierunek korekty Dyera (zapis audytu planu, poz. 1):** Dyer OBNIŻA przepływ
względem SPI (mdot_Dyer ≈ 0.87·mdot_SPI), więc +15% dotyczy POLA.

**Rozstrzygnięcie ostateczne:** kalibracja zimnym przepływem (A-CD) — wkładki
wymienne ⌀3.5–4.1 mm (jednootworowa) i płytki 7×⌀1.40 z zapasem płytek
o polach ±10%.
