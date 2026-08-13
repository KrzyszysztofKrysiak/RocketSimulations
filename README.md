# RocketSimulations — ZORZA (rakieta hybrydowa parafina/N2O)

**Stan aktualny: 2026-08-08.** To repo pełni dwie role:

1. **Samodzielny symulator ZORZA-MK1** (katalogi `sim/`, `params/`, `verify/`,
   `bom/`, `procurement/`, `static-test/`, `docs/zorza/`) — lustro rdzenia
   obliczeniowego z repo głównego `PadraigShiverse/ZORZA`, do ściągnięcia
   i uruchomienia lokalnie bez frontendu.
2. **Archiwum poprzedniej iteracji** (`core/`, `design/`, `mechanics/`, `api/`,
   `frontend/`, dossiery Orzeł 7 / Aurora20K / ZeusOlympus; dawny opis:
   `README_ARCHIWALNE.md`) — patrz sekcja „Materiały archiwalne" niżej.

## Szybki start (symulator)

```bash
make venv          # python3 -m venv .venv && pip install -e ./sim[dev]
make test          # 43 testy: sim/ + niezależny tor bezpieczeństwa verify/
make feed-report   # raport układu zasilania (XLSX + MD) do release/out/
```

Wymagania: Python ≥ 3.12 (CoolProp, pint, pydantic, PyYAML, openpyxl —
instaluje `make venv`).

## Co liczy dziś (Faza 0+1 planu)

Jedno źródło prawdy parametrów: `params/zorza-mk1.yaml` (każda wielkość
z jednostką, wymuszane programowo). Moduły: właściwości N2O (CoolProp
Lemmon–Span + robocza tabela lepkości), zbiornik samoprężny (stan statyczny,
strażnicy tankowania: limit 2,45 kg / 30 °C), linia utleniacza (spadki +
jawny margines do odparowania), wtryskiwacz (SPI + Dyer jako korekta pola).
Zweryfikowany punkt pracy: p_sat(20 °C) 50,53 bar → 49,75 bar przed
wtryskiwaczem → Pc 35 bar → okno ciągu 600–800 N; pole 7×⌀1,40 mm
(10,78 mm²) w paśmie SPI–Dyer. **1500 N jest nieosiągalne z dyszą ⌀13 mm
i zasilaniem samoprężnym** — dowód zakodowany w
`verify/tests/test_nozzle_crosscheck.py`.

Katalog `verify/` to niezależny tor bezpieczeństwa (nie importuje kodu
symulacji): cross-checki Wagnera (p_sat bez CoolProp), dyszy izentropowej
i Barrowmana, rejestr założeń (`assumptions.yaml`) i granic ważności
(`validity.md`).

## Dokumentacja techniczna (`docs/zorza/`)

| Dokument | Treść |
|---|---|
| `PLAN_ZORZA_SYSTEM_SYMULACYJNY_2026-08-08.md` | Plan całości (wersja F, po 2 audytach + stan implementacji) |
| `ANALIZA_ZORZA_NAPED_N2O_2026-08-08.md` | Analiza napędu, zasilania N2O, zawodów, odzysku i ziarna (12 agentów + 2 weryfikatorów + odpowiedź SpaceForest) |
| `AUDYT_ROCKETSIMULATIONS_2026-08-08.md` | Audyt krzyżowy TEGO repo — co przeżyło weryfikację, co obalone |
| `RAPORT_IMPLEMENTACYJNY_ZORZA_2026-08-08.md` | Stan kodu na main (PR #1–#2, testy, cross-checki) |
| `EKSTRAKCJA_CLICKUP_2026-08-08.md` | Warstwa koordynacji zespołu (git = źródło prawdy) |
| `decisions.md` / `risks.yaml` / `templates/` | Rejestr decyzji D-001–D-008, ryzyka R1–R9, szablony operacyjne (build manual, SOP tankowania, raport) |

## Materiały archiwalne — UWAGA

Katalogi `core/`, `design/`, `mechanics/`, `api/`, `frontend/`, `config/`,
`tests/` oraz dossiery `Orzel7/`, `Aurora20K/`, `ZeusOlympus30K/` pochodzą
z iteracji sprzed audytu krzyżowego z 2026-08-08 i **nie służą do decyzji
inżynierskich**. Audyt (`docs/zorza/AUDYT_ROCKETSIMULATIONS_2026-08-08.md`)
potwierdził w nich m.in.: bilans energii blowdownu chłodzący 7,2× za szybko,
gęstości N2O z błędem do +31% w oknie decyzji tankowania, martwą ścieżkę CEA,
odwrócony werdykt stabilności w `design/` i **niebezpieczną procedurę
tankowania** (kryterium ciśnieniowe zamiast masowego; poprawiona wersja:
`docs/zorza/templates/filling-sop-template.md`). Fragmenty, które przeżyły
weryfikację (fit Wagnera, gazodynamika dyszy, format dokumentów TASK/QA),
zostały przeniesione do `verify/` i `docs/zorza/templates/` z adnotacją
pochodzenia.

## Relacja z repo głównym

Źródłem prawdy rozwoju jest `PadraigShiverse/ZORZA` (monorepo z landingiem
i zakładką SIMULATION). To repo jest synchronizowanym lustrem rdzenia —
zmiany inżynierskie robi się TAM, a tu trafiają przy kolejnych
synchronizacjach. Ostatnia synchronizacja: **2026-08-08** (stan po PR #3).

## Aplikacja ZORZA (system symulacyjny)

Gotowa aplikacja desktopowa (Windows/macOS) z pełnym silnikiem obliczeniowym
(CoolProp, CEA, CadQuery — bez instalowania Pythona) mieszka w prywatnym repo
wydań: <https://github.com/PadraigShiverse/ZORZA-releases> (dostęp na
zaproszenie). Zainstalowana raz, **aktualizuje się odtąd sama** przy każdym
nowym wydaniu. Instrukcja pierwszej instalacji: README repo wydań.
