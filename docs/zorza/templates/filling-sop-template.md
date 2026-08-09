# SOP tankowania N2O — szablon (KOREKTA względem wzorca RocketSimulations)

Wzorzec formatu: Orzel7_Filling_Procedure.md. **Trzy korekty merytoryczne
z audytu 2026-08-08 (§3, wiersz „Tankowanie") — NIENEGOCJOWALNE:**

1. **Kryterium załadunku = MASA, nie ciśnienie.** Waga pod zbiornikiem
   OBOWIĄZKOWA. Limit: **2,45 kg** w 4,35 l (10% poduszki przy 35 °C);
   operacyjnie 2,4 kg (D-003). Ciśnienie nasycenia NIE niesie informacji
   o masie załadunku — ich kryterium „57–58 bar + biała mgła" ODRZUCONE.
2. **Gęstość załadunku < 452,9 kg/m³ NIE dotyczy nas** — nasz załadunek
   552 kg/m³ PRZEKRACZA gęstość krytyczną, dlatego obowiązuje twardy limit
   temperatury stanowiska **30 °C** (zbiornik hydraulicznie pełny ~35,8 °C,
   MEOP izochorycznie ~41–42 °C). ZAKAZ grzania zbiornika (ich koc grzewczy
   „do 30 °C jako cel" — u nas 30 °C to LIMIT przerwania operacji).
3. **Relief < MEOP obowiązkowy** (BOM 3310, nastawa 78 bar) + zawór zrzutu
   sterowany zdalnie.

## Struktura procedury (wypełnić przy pierwszej kampanii)

1. Warunki wejścia (pogoda, temperatura, strefa, role, łączność)
2. Konfiguracja (schemat linii napełniania, waga, DAQ)
3. Kroki 1–N z kryteriami przejścia i NO-GO
4. Kryteria przerwania (temperatura > 30 °C, wzrost p poza obwiednię,
   nieszczelność, utrata łączności) i procedura zrzutu
5. Bezpieczeństwo N2O: czystość tlenowa, zero smarów węglowodorowych,
   powolne otwieranie zaworów (sprężanie adiabatyczne 1→50 bar = 421 °C),
   pułapka hydrauliczna uwięzionej cieczy (~4 bar/K), PPE
6. Log: masa końcowa, temperatura, czasy, odstępstwa → `static-test/`
