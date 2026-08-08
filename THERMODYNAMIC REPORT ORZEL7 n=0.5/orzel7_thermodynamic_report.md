# ORZEŁ 7 — Analiza Termodynamiczna Silnika Hybrydowego

**KN ZORZA · ZEUS Engineering Platform**
**Data analizy:** 2026-04-16

---

## 1. Dane Wejściowe (Preset ORZEŁ 7)

| Parametr | Wartość |
|---|---|
| Paliwo | Parafina SP-1a (ρ = 900 kg/m³) |
| Wykładnik regresji n | **0.5** |
| Pręt — średnica zew. | 54.5 mm |
| Pręt — średnica wew. (port) | 10.0 mm |
| Pręt — długość | 250 mm |
| Masa paliwa | **507.2 g** |
| Utleniacz | N₂O |
| Pre-chamber | L=50 mm, ø54.5 mm |
| Post-chamber | L=50 mm, ø54.5 mm |
| Dysza — ø wlot | 25 mm |
| Dysza — ø gardziel | **13 mm** |
| Dysza — ø wylot | 32 mm |
| Dysza — stożek zbieżny | H=12 mm |
| Dysza — stożek rozbieżny | H=41 mm |

---

## 2. Wyniki Spalania

| Parametr | Wartość |
|---|---|
| **Czas spalania** | **10.78 s** |
| Spalone paliwo | 507.2 g (100%) |
| Zużyty utleniacz | 1571.5 g |
| **Średni O/F** | **3.08** |
| **Średnie Pc** | **19.1 bar** |
| Średnie Tc | 2071 K |
| **Średni ciąg** | **338.6 N** |
| Średni Isp | 175.6 s |
| **Impuls całkowity** | **3649 N·s** |

> [!NOTE]
> Przy wykładniku n = 0.5 i stałym wydatku utleniacza, wydatek masowy parafiny jest **stały w czasie** — to unikalna właściwość tej konfiguracji. O/F nie zmienia się podczas spalania.

> [!IMPORTANT]
> O/F = 3.08 oznacza pracę silnika w reżimie **silnie paliwowo-bogatym** (stoichiometryczny O/F dla parafina/N₂O ≈ 9.5). Typowe dla małych portów z grubym webem paliwowym. Temperatura spalania jest niższa (~2050 K) ale bezpieczniejsza dla materiałów komory.

---

## 3. Kąty Charakterystyczne Dyszy

| Parametr | Wartość |
|---|---|
| **Kąt połówkowy zbieżny α** | **26.57°** |
| **Kąt połówkowy rozbieżny β** | **13.05°** |
| Stopień ekspansji ε | 6.06 |
| Stopień kontrakcji CR | 3.70 |
| Współczynnik strat dywergencji λ | 0.9871 (1.3% straty) |
| Pole gardzieli At | 132.73 mm² |
| **Mach na wylocie** | **2.91** |

> [!TIP]
> α = 26.6° mieści się w optymalnym zakresie 20-45° dla stożka zbieżnego. β = 13.1° to prawie idealny kąt dla dyszy stożkowej (optimum 12-15°). Straty dywergencji to jedynie 1.3%.

---

## 4. Wykresy

### 4.1 Wydatek Masowy Utleniacza i Parafiny

![Wydatek masowy — N₂O (stały ~150 g/s) i parafina (stały ~47 g/s, bo n=0.5). O/F ≈ 3.08 = const.](C:\Users\Krzysztof\.gemini\antigravity\brain\4b200a84-dc73-4781-a301-e1ba00103e4c\artifacts\orzel7_mass_flow_rates.png)

### 4.2 Rozkład Temperatury (Pre-Chamber / Chamber / Post-Chamber)

![Temperatura: Pre-chamber ~900 K (strefa mieszania), Chamber ~2050 K (spalanie), Post-chamber ~1990 K (dopełnienie reakcji).](C:\Users\Krzysztof\.gemini\antigravity\brain\4b200a84-dc73-4781-a301-e1ba00103e4c\artifacts\orzel7_temperatures.png)

### 4.3 Ciśnienie (Pre-Chamber / Chamber / Post-Chamber)

![Ciśnienie: Pre-chamber ~19.3 bar, Chamber Pc ~19.1 bar, Post-chamber ~18.8 bar. Płaski profil dzięki n=0.5.](C:\Users\Krzysztof\.gemini\antigravity\brain\4b200a84-dc73-4781-a301-e1ba00103e4c\artifacts\orzel7_pressures.png)

### 4.4 Analiza Dyszy i Podsumowanie

![Przekrój dyszy z kątami α=26.6° (zbieżny) i β=13.1° (rozbieżny). Tabela wyników.](C:\Users\Krzysztof\.gemini\antigravity\brain\4b200a84-dc73-4781-a301-e1ba00103e4c\artifacts\orzel7_nozzle_analysis.png)

### 4.5 Regresja Pręta Paliwowego i Profil Ciągu

![Promień portu rośnie od 5mm do 27.25mm (sqrt(t)). Ciąg ~340 N = const. Isp ~176 s.](C:\Users\Krzysztof\.gemini\antigravity\brain\4b200a84-dc73-4781-a301-e1ba00103e4c\artifacts\orzel7_regression_thrust.png)

---

## 5. Pliki Wyjściowe

| Plik | Opis |
|---|---|
| [orzel7_thermodynamics.py](file:///c:/Users/Krzysztof/.gemini/antigravity/scratch/RocketSimulations/reports/orzel7_thermodynamics.py) | Skrypt analizy (Python) |
| [orzel7_preset.json](file:///c:/Users/Krzysztof/.gemini/antigravity/scratch/RocketSimulations/reports/orzel7_preset.json) | Preset parametrów silnika |
| `orzel7_mass_flow_rates.png` | Wykres wydatków masowych |
| `orzel7_temperatures.png` | Wykres temperatur |
| `orzel7_pressures.png` | Wykres ciśnień |
| `orzel7_nozzle_analysis.png` | Analiza dyszy |
| `orzel7_regression_thrust.png` | Regresja + ciąg |

---

## 6. Założenia i Ograniczenia

- **Wydatek utleniacza**: stały ṁ_ox = 150 g/s (model regulowanego zasilania lub faza ciekła N₂O)
- **Współczynnik regresji**: a = 0.155×10⁻³ m/s (literatura dla parafiny/N₂O)
- **Termochemia**: interpolowane dane CEA-equivalent dla parafina/N₂O przy ~20 bar
- **Model pre-chamber**: przybliżenie termiczne (recyrkulacja 35% Tc, τ = 1.0 s)
- **Dysza**: model izoentropowy, stożek z korekcją strat dywergencji

> [!WARNING]  
> Ten model jest przybliżeniem 0D/quasi-1D przeznaczonym do projektowania wstępnego. Dla dokładnych analiz pre-/post-chamber wymagane jest CFD. Dane termochemiczne wymagają weryfikacji z pełnym kodem CEA.
