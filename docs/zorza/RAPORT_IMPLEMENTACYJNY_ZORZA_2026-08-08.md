# RAPORT IMPLEMENTACYJNY — system symulacyjny ZORZA

**Data:** 2026-08-08 (jedna sesja: od planu do działającego kodu na `main`)
**Repo:** `PadraigShiverse/ZORZA` (decyzja D-006: monorepo z landingiem)
**Plan bazowy:** `~/PLAN_ZORZA_SYSTEM_SYMULACYJNY_2026-08-08.md` (wersja F)
**Stan testów:** **41/41 zielonych** (`make test`) · dwa przebiegi CI (sim + verify)
**Zmergowane:** PR **#1** (Faza 0+1) · PR **#2** (cross-checki z audytu RocketSimulations)

---

## 1. Co działa na `main` — słownie

Zaimplementowany jest sprzężony fundament układu zasilania N2O: jeden plik
parametrów (`params/zorza-mk1.yaml`) jest jedynym miejscem, w którym istnieją
wartości projektowe, a loader odrzuca każdą wielkość bez jednostki (pint;
wartości bezwymiarowe jak Kv czy Cd muszą być jawnie stringami — zapomniana
jednostka nie przejdzie cicho). Nad parametrami stoją moduły: właściwości N2O
(CoolProp/Lemmon–Span dla równania stanu; lepkość z własnej tabeli roboczej,
bo CoolProp nie ma modelu transportowego dla N2O — wpis A-VISC z szerokim
pasmem testu do czasu przypięcia źródła), zbiornik w stanie statycznym
(równowagowy podział faz, temperatura hydraulicznego zapełnienia liczona
bisekcją, asercja stanowiska „p przy 30 °C < MEOP"), linia utleniacza
(Darcy–Weisbach + zawory po Kv wg IEC 60534 + przewężenie portu SAE-6, z
jawnym raportem marginesu do odparowania — który dla zbiornika samoprężnego
jest ujemny z definicji i kod tego nie ukrywa) oraz wtryskiwacz (SPI + Dyer
jako korekta POLA +15%, z funkcją odwrotną i jawnym `NotImplementedError`
dla HEM do Fazy 2).

Komenda `python -m zorza_sim feed-report` produkuje deterministyczny arkusz
XLSX i podsumowanie MD, odtwarzając punkt pracy sesji co do setnych:

```
p_sat(20 °C) = 50,53 bar  →  p przed wtryskiwaczem (vapak) = 49,75 bar
dp wtryskiwacza = 14,75 bar  (dp/Pc = 0,42 ≥ 0,15 — asercja stabilności OK)
pole wybrane 7×⌀1,40 = 10,78 mm²  — w paśmie SPI(8,96–9,70)…Dyer(10,30–11,16)
```

## 2. Tor bezpieczeństwa — osobny byt, nie deklaracja

Katalog `verify/` ma własny workflow CI, który **nie instaluje i nie importuje
`zorza_sim`**: liczy wielkości krytyczne z parametrów i ręcznie wpisanych
stałych źródłowych (SF komory 4,0 przy 35 barach; pole SPI ręcznym wzorem;
izochora tankowania 552 kg/m³ > gęstości krytycznej z wymuszeniem limitu 30 °C
i obecności reliefu w BOM). Po PR #2 doszły trzy niezależne cross-checki
wyniesione z audytu RocketSimulations:

| Cross-check | Pochodzenie | Co przybija |
|---|---|---|
| `wagner_psat.py` | port z ich `core/blowdown.py:33-56` (jedyny fragment ich fizyki N2O, który przeżył audyt) | p_sat bez CoolProp, błąd ≤0,07%; osobny detektor dryfu Wagner↔CoolProp w `sim/tests/` |
| `nozzle_isentropic.py` | wzorzec ich `core/nozzle_model.py` + poprawka audytu (λ tylko na członie pędu) | 640–700 N przy 35 barach na zamrożonej dyszy (trzy zgodne tory); **dowód nieosiągalności 1500 N**: z minimalnym spadkiem stabilności zbiornik musiałby mieć ≥82,8 bar > 72,45 bar sufitu par N2O |
| `barrowman_sm.py` | ich `core/stability.py` + poprawka (linia środkowa cięciwy) | CN 9,04 / SM +3,17 cal na geometrii testowej; **test negatywny** utrwala błąd ich `design/` (CN 5,26× za mały → SM −1,33, odwrócony werdykt) |

## 3. Rejestry stanu projektu (żywe pliki w repo)

- **Decyzje** (`docs/decisions.md`): D-001 (O/F 4,0–4,5) · D-002 (okno 600–800 N,
  1500 N nieosiągalne) · D-003 (limit 2,45 kg / 30 °C / relief) · D-004
  (utleniacz nie przeżywa paliwa — zawór zamykalny z dowodem) · D-005
  (PROMPTER później) · D-006 (implementacja w repo ZORZA) · D-007 (CadQuery /
  PartMode-rysunki / viewer wg wzorca Quiver) · D-008 (próba statyczna =
  pomiar a,n) + 4 otwarte (zbiornik R1, parafina R4, licencja R7, doładowanie).
- **Założenia** (`verify/assumptions.yaml`): 8 wpisów, w tym A-REG-ROZJAZD
  (dwa sprzeczne „confirmed" a w RocketSimulations) i A-TERMO-RS (ich tabele
  termochemiczne z zakazem użycia przed CEA).
- **Ryzyka** (`docs/risks.yaml`): R1–R9 z właścicielami i mitygacjami.
- **Zakupy** (`procurement/orders.yaml`): Z-001–Z-006 (JTW, Intergases,
  parafina-BRAK ŹRÓDŁA, zbiornik po odmowie SpaceForest, rura komory z atestem,
  ablator).
- **BOM** (`bom/3000-propulsion.yaml`): 10 pozycji; dysza 3610 ze statusem
  **FROZEN** — źródło prawdy statusów części w gicie, nie w żadnym UI.
- **Kampania prób** (`static-test/ENG-A/`): szablon logu + zasady (przewidywanie
  przed próbą, pomiar gardzieli przed/po, kalibracje wracają do params commitem).
- **Szablony operacyjne** (`docs/templates/`): build manual TASK/QA, SOP
  tankowania z trzema nienegocjowalnymi korektami względem wzorca z
  RocketSimulations (masa nie ciśnienie · 30 °C to limit, nie cel · relief),
  raport z obowiązkowym flooding-checkiem.

## 4. Audyt RocketSimulations — skrót werdyktu

Pełny raport: `~/AUDYT_ROCKETSIMULATIONS_2026-08-08.md`; ustalenia utrwalone
w `verify/validity.md` §7. Werdykt: **nie scalać — kanibalizować punktowo.**
Przeżyło: fit Wagnera, gazodynamika dyszy (ich kod sam potwierdza 677–682 N
przy 35 barach i nieosiągalność 1500 N), format dokumentów TASK/QA. Obalone:
bilans energii blowdownu (chłodzi 7,2× za szybko), gęstości N2O (+31%/−28%
w oknie tankowania), martwa ścieżka CEA, Barrowman `design/` z odwróconym
werdyktem stabilności, raporty osiągów przy Gox 9,5× ponad floodingiem,
sfabrykowany czas palenia „4,5 s", procedura tankowania po ciśnieniu zamiast
masy (niebezpieczna — ich załadunek 3,0 kg/5,8 l przekracza gęstość krytyczną).
Klon pozostał nietknięty (READ-ONLY zweryfikowane `git status`).

## 5. Czego świadomie NIE ma (i dlaczego to jest w porządku)

- **Krzywej ciągu w czasie** — Pc jest w Fazie 1 parametrem; sprzężenie
  zbiornik↔komora zamyka węzeł ODE w Fazie 2 (wg wzorca `engine_model.py`
  z 5 poprawkami audytu, blowdown walidowany na Whitmore–Chandler).
- **Rozstrzygnięcia bilansu propelantów** — nominał ŁAMIE asercję „utleniacz
  nie przeżywa paliwa"; trójwybór (mniejsze tankowanie ~1,7–1,9 kg / dłuższe
  ziarno / zamknięcie zaworu na detekcję wypalenia) to decyzja Fazy 2 na
  danych z `mass/propellant_budget.py`.
- **CAD, BOM-owych rysunków, canvasa 3D** (Fazy 3–7) oraz **sekcji Misja
  na landingu** — landing działa lokalnie (:5173), konsumować będzie dopiero
  wyjścia release.
- **Dowodu aktuacji zaworu** — plik wskazany w params celowo NIE istnieje;
  crosscheck raportuje brak zamiast przyjmować atrapę.

## 6. Jak to uruchomić

```bash
cd ~/ZORZA
python3 -m venv .venv-sim && .venv-sim/bin/pip install -e ./sim[dev]
make test          # 41 testów: sim (34) + verify (7)
make feed-report   # XLSX + MD do release/out/
npm install && npm run dev   # landing na :5173
```

## 7. Następny krok — Faza 2 (jedno zdanie zakresu)

Węzeł `engine_transient` (ODE zbiornik+linia+wtrysk+komora) z blowdownem
walidowanym na Whitmore–Chandler, termochemia na prawdziwym CEA, HEM z
reprodukcją krzywych Dyera, `mass/propellant_budget.py` z trójwyborem
i raportem wrażliwości portu ID 27 vs 30–32 mm — kryteria ukończenia w tabeli
faz planu (wersja F), wytyczne szczegółowe w audycie §2 i §6.
