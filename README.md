# RocketSimulations — ZORZA (rakieta hybrydowa parafina/N2O)

**Stan aktualny: 2026-08-09.** To repo pełni dwie role:

1. **Samodzielny symulator ZORZA-MK1** (katalogi `sim/`, `params/`, `verify/`,
   `bom/`, `cad/`, `procurement/`, `static-test/`, `docs/zorza/`) — lustro rdzenia
   obliczeniowego z repo głównego `PadraigShiverse/ZORZA`, do ściągnięcia
   i uruchomienia lokalnie bez frontendu.
2. **Archiwum poprzedniej iteracji** (`core/`, `design/`, `mechanics/`, `api/`,
   `frontend/`, dossiery Orzeł 7 / Aurora20K / ZeusOlympus; dawny opis:
   `README_ARCHIWALNE.md`) — patrz sekcja „Materiały archiwalne" niżej.

## Szybki start (symulator)

```bash
make venv              # python3 -m venv .venv && pip install -e ./sim[dev]
make test              # 136 testów: sim/ + tor bezpieczeństwa verify/ + cad/
make feed-report       # raport układu zasilania (XLSX + MD) do release/out/
make port-sensitivity  # raport wrażliwości średnicy portu (D-009)
make engine            # silnik jako lokalne API na 127.0.0.1:8765
make cad               # komplet rysunków (STEP + STL + DXF + manifest SHA-256)
```

## Aplikacja desktopowa — dla inżynierów, którzy nie chcą instalować Pythona

System symulacyjny ma teraz **program do ściągnięcia** (decyzja D-010): Windows
`.exe` i macOS `.dmg`, z całym silnikiem w środku — CoolProp, NASA CEA i CadQuery
są w paczce, nic nie trzeba instalować.

Co można w nim zrobić: **wpisywać wartości zmiennych niezamrożonych** (63 z 80
wielkości projektu), **nadawać statusy** i **wyeksportować komplet rysunków do
CAD** jednym przyciskiem. Wielkości zamrożone (dysza ⌀13 mm, rura komory
ID57/OD60, płatowiec OD64) i pochodne są zablokowane **w silniku**, nie tylko
w interfejsie — próba zmiany kończy się odmową z podaniem powodu.

Paczki: **[Releases w `PadraigShiverse/ZORZA`](https://github.com/PadraigShiverse/ZORZA/releases)**.
Kod aplikacji (`desktop/`, `src/`) żyje tam, bo jest wspólny z landingiem koła;
tutaj jest lustro **silnika**, czyli tego, co liczy.

Wymagania: Python ≥ 3.12 (CoolProp, cea, CadQuery, pint, pydantic, PyYAML,
openpyxl — instaluje `make venv`).

## Co liczy dziś (Fazy 0–2 zamknięte, Faza 3 w toku)

Jedno źródło prawdy parametrów: `params/zorza-mk1.yaml` (każda wielkość
z jednostką, wymuszane programowo).

**Faza 0+1 — zasilanie.** Właściwości N2O (CoolProp Lemmon–Span + robocza
tabela lepkości), zbiornik samoprężny (stan statyczny, strażnicy tankowania:
limit 2,45 kg / 30 °C), linia utleniacza (spadki + jawny margines do
odparowania), wtryskiwacz (SPI + Dyer jako korekta pola). Zweryfikowany punkt
pracy: p_sat(20 °C) 50,53 bar → 49,75 bar przed wtryskiwaczem → Pc 35 bar →
okno ciągu 600–800 N; pole 7×⌀1,40 mm (10,78 mm²) w paśmie SPI–Dyer.
**1500 N jest nieosiągalne z dyszą ⌀13 mm i zasilaniem samoprężnym** — dowód
zakodowany w `verify/tests/test_nozzle_crosscheck.py`.

**Faza 2 — balistyka wewnętrzna.** Termochemia NASA CEA (parafina C50H102 +
N2O; błąd c* **0,17%** wobec tabeli literaturowej), blowdown równowagowy,
wtrysk HEM/NHNE, prawo regresji z pasmem literaturowym, budżet propelantów
i sprzężony węzeł ODE ze strażnikiem D-004. Wynik nominalny: F₀ 635 N,
6,65 s, 3801 N·s. Walidacja literaturowa z proweniencją danych:
`verify/validation-data/` + `verify/validity.md` §8. Raport wrażliwości
portu (decyzja D-009: port zostaje 27 mm):
`docs/zorza/Engineering-Reports/PORT_SENSITIVITY.md`.

⚠️ **Strażnik D-004 jest w stanie ALARM przy tankowaniu nominalnym 2,4 kg**:
po wypaleniu paliwa w zbiorniku zostaje 0,37 kg ciekłego N2O, a gorący N2O
w komorze aluminiowej oznacza przepalenie. Trójwybór (ograniczenie masy do
1,54 kg / grubszy web + komora ID 66 mm / zawór zamykany w 5,5 s) czeka na
decyzję właściciela — `docs/zorza/decisions.md`, D-004.

**Faza 3 (w toku) — struktura, termika, CAD, BOM.** Wytrzymałość komory
z knockdownem temperaturowym, termika ścianki i ablatora, pierwsze modele
CadQuery (`cad/` — komora, płyta wtryskiwacza, dysza FROZEN + eksport STEP),
komplet kategorii BOM 1000–6000 z `bom/assembly.yaml`.

Katalog `verify/` to niezależny tor bezpieczeństwa (nie importuje kodu
symulacji): cross-checki Wagnera (p_sat bez CoolProp), dyszy izentropowej
i Barrowmana, rejestr założeń (`assumptions.yaml`) i granic ważności
(`validity.md`).

## Dokumentacja techniczna (`docs/zorza/`)

| Dokument | Treść |
|---|---|
| `PLAN_ZORZA_SYSTEM_SYMULACYJNY_2026-08-08.md` | Plan całości (wersja H — desktop-first, po 2 audytach + stan implementacji) |
| `DANE_WALIDACYJNE_FAZA2_2026-08-09.md` | Dane walidacyjne Fazy 2 z proweniencją (CEA vs UKZN, NHNE vs Waxman, blowdown vs ZK Test 1, pasmo regresji, flooding) |
| `Engineering-Reports/PORT_SENSITIVITY.md` | Raport wrażliwości średnicy portu → decyzja D-009 |
| `ANALIZA_ZORZA_NAPED_N2O_2026-08-08.md` | Analiza napędu, zasilania N2O, zawodów, odzysku i ziarna (12 agentów + 2 weryfikatorów + odpowiedź SpaceForest) |
| `AUDYT_ROCKETSIMULATIONS_2026-08-08.md` | Audyt krzyżowy TEGO repo — co przeżyło weryfikację, co obalone |
| `RAPORT_IMPLEMENTACYJNY_ZORZA_2026-08-08.md` | Stan kodu na main (PR #1–#2, testy, cross-checki) |
| `EKSTRAKCJA_CLICKUP_2026-08-08.md` | Warstwa koordynacji zespołu (git = źródło prawdy) |
| `decisions.md` / `risks.yaml` / `templates/` | Rejestr decyzji D-001–D-012, ryzyka R1–R9, szablony operacyjne (build manual, SOP tankowania, raport) |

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
synchronizacjach. Ostatnia synchronizacja: **2026-08-09** (stan po PR #14 — aplikacja
desktopowa, rejestr statusów parametrów, eksport CAD; 136 testów zielonych).
