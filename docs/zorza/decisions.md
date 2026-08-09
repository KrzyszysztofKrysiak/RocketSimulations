# Rejestr decyzji projektu ZORZA

Format: data · decyzja · kontekst · odnośnik. Rejestr trwały — decyzje się
uchyla nowym wpisem, nie kasuje (ekstrakcja ClickUp 2026-08-08).

| ID | Data | Decyzja | Kontekst / uzasadnienie | Odnośnik |
|----|------|---------|--------------------------|----------|
| D-001 | 2026-08-08 | Punkt projektowy O/F = 4,0–4,5 (port ID 30–32 mm do przeliczenia w Fazie 2); deklarowane O/F 6,0 „stechiometryczne" odrzucone | Stechiometria parafina/N2O ≈ 9,4; optimum Isp 6,3–8,5; geometria portu ID 27 daje naturalnie 3,4–4,0; SpaceForest zaleca 4–5 (erozja dyszy, obciążenia cieplne) | `~/ANALIZA_ZORZA_NAPED_N2O_2026-08-08.md` §1,3 |
| D-002 | 2026-08-08 | Cel ciągu = okno 600–800 N (blowdown, profil malejący); 1500 N uznane za fizycznie nieosiągalne z dyszą Dt=13 mm | F=1500 N wymaga Pc>71 bar > punkt krytyczny N2O; SpaceForest szacuje ~490 N | analiza §1 pkt 2 |
| D-003 | 2026-08-08 | Limit tankowania 2,45 kg (operacyjnie 2,4 kg) + twardy limit temperatury stanowiska 30 °C + relief obowiązkowy | 2,4 kg/4,35 l = 552 kg/m³ > ρ_kryt; hydrauliczne zapełnienie ~35,8 °C; MEOP izochorycznie ~41–42 °C; rada SF „2,7–2,8 kg" odrzucona dla lata | analiza §2,6; `verify/crosschecks/psat.md` |
| D-004 | 2026-08-08 | Utleniacz NIE MOŻE przeżyć paliwa: zawór główny aktywnie zamykalny w locie z dowodem aktuacji; masę tankowania wyznacza budżet propelantów (trójwybór w Fazie 2) | Al + gorący N2O po wypaleniu webu = przepalenie; nominał NIE przechodzi asercji (paliwo 5,9–7,4 s vs podawanie 8,6–9,3 s) | plan §5.2; analiza §1 pkt 3 |
| D-005 | 2026-08-08 | Z PROMPTERA nie przenosimy nic teraz; zostają wyłącznie kształty plików `events.jsonl` i `bom.json`; wkład PROMPTERA wyzwalany potrzebą | Otwarte klocki domykają drogę do próby statycznej; godziny na integrację = godziny stracone na ścieżce krytycznej | rozmowa 2026-08-08; plan §6 |
| D-006 | 2026-08-08 | System symulacyjny implementowany w repo ZORZA (nie w nowym repo); `RocketSimulations` = repo kontekstowe do audytu krzyżowego | Decyzja właściciela | rozmowa 2026-08-08 |
| D-007 | 2026-08-08 | CAD-as-code: CadQuery jako droga podstawowa; decyzja CadQuery vs build123d w Fazie 3; PartMode tylko rysunki (AGPL poza repo); viewer 3D reimplementowany wg wzorca QuiverModelViewer (repo bez licencji — zero kopiowania) | plan §4.1, §6.3 | plan wersja E |
| D-008 | 2026-08-08 | Próba statyczna = POMIAR współczynników a, n (i Cd, c*, erozji), nie demonstracja — plan pomiarowy podporządkowany kalibracji modelu | Port idei whitepapera z RocketSimulations (jedyne poprawne stanowisko ich dokumentacji wobec regresji); audyt krzyżowy 2026-08-08 potwierdził, że oba ich „confirmed" a są sprzeczne (A-REG-ROZJAZD) | `~/AUDYT_ROCKETSIMULATIONS_2026-08-08.md`; `static-test/ENG-A/guide.md` |
| D-009 | 2026-08-09 | Port ziarna ZOSTAJE 27 mm; hipoteza "port 30-32 mm podniesie O/F" OBALONA pelnym modelem (przy n~0,5 O/F niewrazliwe na port: mdot_f proporcjonalne do r^(1-2n)); dzwignia O/F = dlugosc ziarna / strumien utleniacza | Raport wrazliwosci: 12 przebiegow ODE (port x prawo x tankowanie); wiekszy port tylko sciena web i pogarsza D-004 (resztka 0,37 do 0,72 kg); Gox0 489 = 75% granicy zalewania | `docs/Engineering-Reports/PORT_SENSITIVITY.md` |
| D-OPEN-R1 | otwarta | Wariant zbiornika: (a) COPV u wykonawcy / (b) Al typ 1 / (c) Al zbiornik-korpus OD64×2,0 (rekomendacja analizy) | Decyzja na danych po Fazie 4; system liczy wszystkie trzy z przełącznika | plan §8 R1 |
| D-OPEN-R4 | otwarta | Źródło parafiny (gatunek, dostawca) | przed odlaniem ziarna | plan §8 R4; `procurement/orders.yaml` Z-003 |
| D-OPEN-R7 | otwarta | Licencja repo (rekomendacja: kod Apache-2.0 + dokumentacja CC-BY-SA + pliki sprzętowe CERN-OHL-S-2.0) | przed upublicznieniem | plan §8 R7 |
| D-OPEN-DOL | otwarta | Doładowanie He/N2 do 65 bar vs świadomy blowdown (vapak) | analiza rekomenduje doładowanie (TWR, 30 m/s z szyny, „ciecz do kryzy"); koszt i masa butli doładowania do policzenia | analiza §1,4 |
