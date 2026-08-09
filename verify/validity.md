# Granice ważności modeli (plan sekcja 5.4)

Stan: Faza 1 (2026-08-08). Każdy wpis mówi, CZEGO model nie łapie — żeby nikt
nie użył wyniku poza jego zakresem.

1. **Właściwości N2O (`props/n2o.py`)** — ważne 0–36 °C, na linii nasycenia,
   faza ciekła obecna. Poza zakresem jawny wyjątek. Lepkość: tabela robocza
   (A-VISC), CoolProp nie ma modelu transportowego dla N2O.
2. **Zbiornik (`feed/tank.py`)** — tylko stan statyczny i równowagowy podział
   faz. Dynamiczny blowdown (spadek T i p w czasie opróżniania) wchodzi
   w Fazie 2 z walidacją Whitmore–Chandler; bez niego krzywa ciągu w czasie
   NIE istnieje.
3. **Linia (`feed/line.py`)** — model jednofazowy Darcy–Weisbach + Kv.
   Dla cieczy nasyconej (vapak) optymistyczny: margines do odparowania jest
   ujemny z definicji i raportowany jawnie. Nie modeluje kolan (zalecenie:
   promienie ≥ 3×OD zamiast kolanek), ani przechłodzenia cieczy.
4. **Wtryskiwacz (`feed/injector.py`)** — SPI + Dyer jako mnożnik pola (+15%).
   Pełny NHNE z HEM (entalpie dwufazowe, reprodukcja krzywych Dyer AIAA
   2007-5702 w tolerancji artykułu) w Fazie 2. Kierunek fizyki:
   mdot_HEM < mdot_Dyer < mdot_SPI.
5. **Ciśnienie komory** — w Fazie 1 Pc jest PARAMETREM (35 bar), nie wynikiem.
   Sprzężenie zbiornik↔linia↔wtrysk↔komora zamyka węzeł ODE
   `engine_transient` w Fazie 2; do tego czasu punkt pracy jest chwilowy
   (start palenia, zbiornik 20 °C).
6. **Sprzężenie obciążenia otwarcia spadochronu ze strukturą** — poza zakresem
   wstępnym (plan sekcja 1); do domknięcia przed lotem.

## 7. Audyt krzyżowy RocketSimulations (2026-08-08)

Pełny raport: `~/AUDYT_ROCKETSIMULATIONS_2026-08-08.md`. Zapis tutaj, żeby
przyszłe sesje nie audytowały tego samego drugi raz.

**Potwierdzone niezależnie (trzy tory zgodne):** fit Wagnera p_sat
(`crosschecks/wagner_psat.py`, ≤0,07%); pasmo ciągu 640–700 N przy Pc 35 bar
na zamrożonej dyszy (ich kod: 677–682 N); nieosiągalność 1500 N z vapak
(`tests/test_nozzle_crosscheck.py`); Gox₀ ≈ 489 kg/(m²·s); niedomknięty bilans
nominalu (ich model na danych mk1 zostawia ~1,2 kg N2O po wypaleniu paliwa).

**Obalone (nie wracać):** ich bilans energii blowdown (chłodzi 7,2× za szybko
— `core/blowdown.py:181-187`); gęstości N2O (+31%/−28% w oknie tankowania);
ścieżka CEA (martwa od urodzenia); Barrowman `design/` (CN 5,26× za mały,
ODWRÓCONY werdykt stabilności — utrwalone testem negatywnym
`tests/test_barrowman_crosscheck.py`); raporty osiągów Orzeł 7 „final"
(zadany mdot 0,44 kg/s = Gox 9,5× flooding, ΔP≈0); czas palenia „4,5 s"
(z ich stałych wychodzi 10,6 s); procedura tankowania po ciśnieniu zamiast
masy (ich dossier 3,0 kg / 5,8 l = 517 kg/m³ > ρ_kryt — ta sama pułapka,
którą nasz limit D-003 jawnie zamyka).
