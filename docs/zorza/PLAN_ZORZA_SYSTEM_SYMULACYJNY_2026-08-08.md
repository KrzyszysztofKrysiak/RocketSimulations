# PLAN WSTĘPNEJ IMPLEMENTACJI SYSTEMU SYMULACYJNEGO ZORZA

Wersja: **2026-08-09-H — PRZEKIEROWANIE NA APLIKACJĘ DESKTOPOWĄ** (G + decyzja **D-010**: podstawową powierzchnią dostawy systemu symulacyjnego jest aplikacja desktopowa dla inżynierów, a nie zakładka na stronie WWW; nowa sekcja 10 opisuje aplikację, tabela faz w sekcji 7 przepisana pod tę powierzchnię, sekcja 9 zawężona do toru WWW jako **osobnego** produktu). Wcześniej: G — konsolidacja torów; F — po audycie inżynierskim i audycie wykonalności (poprawki naniesione, patrz „Zapis audytu" na końcu). Dokument definiuje architekturę obliczeniową, tor bezpieczeństwa, mechanizm generowania pakietów inżynierskich, aplikację desktopową oraz fazy wdrożenia. Wszystkie liczby pochodzą z ustaleń sesji 2026-08-08/09 dla rakiety hybrydowej ZORZA (parafina/N2O, Politechnika Rzeszowska).

> **Co zmienia rewizja H w jednym zdaniu.** System przestaje być „biblioteką Pythona z zakładką na landingu", a staje się **programem, który inżynier ściąga i uruchamia** — z wpisywaniem wartości niezamrożonych zmiennych, nadawaniem statusów i eksportem kompletu rysunków do CAD; landing zostaje osobnym torem marketingowym i **nie wchodzi do paczki aplikacji**.

---

## 0. Stan implementacji (2026-08-08, wieczór)

| Element planu | Stan | Dowód |
|---|---|---|
| Faza 0 — szkielet repo, params, jednostki, CI | ✅ zrobione | PR #1 zmergowany do `PadraigShiverse/ZORZA` (decyzja **D-006**: system żyje w repo ZORZA jako monorepo z landingiem, nie w nowym repo) |
| Faza 1 — właściwości N2O, zbiornik statyczny, linia, wtryskiwacz SPI+Dyer, raport XLSX, CLI | ✅ zrobione | 32 testy; CLI odtwarza punkt pracy sesji: p_sat 50,53 bar → 49,75 bar przed wtryskiem → dp/Pc 0,42 → pole 10,78 mm² w paśmie SPI–Dyer |
| Cross-checki z audytu RocketSimulations (Wagner p_sat, dysza izentropowa, Barrowman) + szablony operacyjne + D-008 | ✅ zrobione | PR #2 zmergowany; **41 testów łącznie**, tor `verify/` liczy bez importu `zorza_sim` |
| Pliki koordynacyjne (decyzje, ryzyka, zakupy, BOM ze statusami, kampania prób) | ✅ zrobione | `docs/decisions.md` D-001–D-008 + 4 otwarte · `docs/risks.yaml` R1–R9 · `procurement/orders.yaml` Z-001–Z-006 · `bom/3000` z dyszą FROZEN · `static-test/ENG-A/` |
| Zakładka `/simulation` na landingu (konsola: przekrój rakiety ze statusami BOM, budżet ciśnień, fazy, rejestry) + generator `landing_json.py` | ✅ zrobione | PR #3; dane WYŁĄCZNIE z `public/data/sim/dashboard.json` (`make landing-data`); techniczne szaro-czarne tło (decyzja usera) |
| Tor WWW — sesja Grok (SEO, lazy routes, strony prawne, CTA) + kontynuacja (glassmorphism Technology, RODO w formularzu, porządki) | ✅ zrobione | PR #4; audyt i handoff w `docs/` repo; szczegóły sekcja 9 |
| Lustro `RocketSimulations` (symulator standalone + dokumentacja) | ✅ zmergowane | PR #1 zmergowany przez właściciela; **2026-08-09 przyznany dostęp `write`** → PR #2 (stan po PR #9) pushowany bezpośrednio, bez forka |
| Faza 2 — balistyka wewnętrzna | ✅ zrobione | PR #6–#9: CEA (błąd c\* 0,17% vs UKZN), blowdown równowagowy, HEM/NHNE, regresja z pasmem, budżet propelantów, węzeł ODE ze strażnikiem D-004; walidacja literaturowa z proweniencją (`verify/validation-data/`) |
| Faza 3 — struktura, termika, CAD, BOM | 🔄 w toku | PR #9: wytrzymałość komory z knockdownem, termika ścianki/ablatora, CadQuery (komora/płyta/dysza + STEP), BOM 1000–6000 + `assembly.yaml` |
| **Aplikacja desktopowa (D-010)** | 🔄 **rdzeń działa** | Silnik jako lokalne API (`zorza_sim serve`), rejestr statusów 80 parametrów, edycja niezamrożonych, eksport CAD jednym przyciskiem, powłoka Electron z osobnym buildem `dist-desktop`; **128 testów zielonych** |
| Fazy 4–7 | 🔜 następne | wg przepisanej tabeli faz (sekcja 7) — dostarczane **do aplikacji**, nie na landing |

Audyt repo kontekstowego `KrzyszysztofKrysiak/RocketSimulations`: `~/AUDYT_ROCKETSIMULATIONS_2026-08-08.md` — werdykt „**nie scalać, kanibalizować punktowo**"; ustalenia utrwalone w `verify/validity.md` §7, żeby przyszłe sesje nie audytowały tego samego drugi raz. Landing działa lokalnie (`npm run dev`, :5173). Szczegóły: `~/RAPORT_IMPLEMENTACYJNY_ZORZA_2026-08-08.md`.

---

## 1. Cel i zakres

**Co system liczy.** Sprzężony model wirtualny całej rakiety: jedna zmiana parametru w jednym pliku przelicza cały łańcuch — właściwości N2O, opróżnianie zbiornika samoprężnego, hydraulikę linii zasilania, wtrysk, balistykę wewnętrzną (regresja ziarna, przesuw O/F, Pc(t), krzywa ciągu), termikę i wytrzymałość komory, budżet mas i propelantów, trajektorię 6DoF, stateczność i aeroelastykę (odpowiedź na ostrzeżenie SpaceForest o L/D 42,5), odzysk.

**Co system generuje.** Na żądanie („przycisk" po każdym etapie inżynieryjnym): pakiet zawierający STEP AP214 i DXF otwieralne wprost w SolidWorks / AutoCAD / CATIA, PDF rysunków kontrolnych, arkusz XLSX wszystkich funkcji obliczeniowych, BOM w JSON zgodny ze schematem BuildGuideProfile PROMPTER-a, kartę danych etapu, `rocket-model.json` zasilający interaktywny schemat 3D rakiety (sekcja 6.3) oraz manifest z sumami SHA-256. Natywnych SLDPRT/CATPart nie da się generować bez licencji tych programów — STEP AP214 jest poprawnym formatem wymiany i to on jest kontraktem. „Przycisk" ma dwie ścieżki: **pakiety napędowe** (feed-system, injector, chamber, grain) dostępne po Fazie 3 i **pakiety lotne** (airframe, recovery, full-vehicle) po Fazie 4 — żeby kampania prób statycznych nie czekała na moduły lotu (sekcja 7).

**Dla kogo — i CZYM to dostajemy (rewizja H).**
1. **Inżynierowie koła — aplikacja desktopowa** (ścieżka podstawowa, decyzja D-010): ściągają jeden plik dla Windows albo macOS, uruchamiają i pracują. Nie instalują Pythona, nie klonują repo, nie uczą się `make`. W aplikacji: wpisywanie wartości zmiennych **niezamrożonych**, nadawanie statusów, przeliczanie modelu i eksport kompletu rysunków do CAD. Szczegóły: **sekcja 10**.
2. Programujący członkowie koła — repo bez zmian: `pip install -e sim/ && make test`; aplikacja jest nakładką na ten sam silnik, nie drugą implementacją.
3. Inżynierowie wykonawczy (warsztat): rysunki, BOM z polem `spec` („to, czego warsztat potrzebuje do wyceny"), procedury, pakiety release — generowane przyciskiem w aplikacji albo `make release`.
4. PROMPTER (fazy późniejsze): czysty szew integracyjny — pliki zdarzeń biegu, artefakty, BOM JSON — bez żadnej zależności kodu symulacyjnego od aplikacji.

**Podział produktów (decyzja właściciela, 2026-08-09).** Z jednego repozytorium wychodzą **dwa osobne produkty**:

| Produkt | Co zawiera | Build |
|---|---|---|
| **Landing** `zorza.space` | wyłącznie strona koła: Home, Mission, Team, Projects, Technology, rejestracja, strony prawne | `vite.config.js` → `dist/` |
| **Aplikacja desktopowa ZORZA** | **Symulacje** (przeniesione), a po domknięciu systemu symulacyjnego również **Observatory** i **Academy** | `vite.desktop.config.js` → `dist-desktop/` |

**Kolejność jest twarda:** Observatory i Academy przenosimy do aplikacji **dopiero po zakończeniu całego systemu symulacyjnego i planu wdrożeniowego** (fazy 3–7) — nie „przy okazji". Do tego czasu żyją na stronie bez zmian.

Dowód, że rozdział jest realny, a nie deklaratywny: build aplikacji to 47 modułów / 258 kB, sam landing 1 172 kB plus three.js — aplikacja nie niesie ani jednego komponentu strony.

**Poza zakresem wstępnej implementacji:** CFD komory, MES kompozytów, sterowanie aktywne. Granice ważności modeli są jawnie rejestrowane (sekcja 5). Sprzężenie obciążenia otwarcia spadochronu z wytrzymałością grodzi/punktów kotwiczenia jest poza zakresem wstępnym — jawna notka w `verify/validity.md`, do domknięcia przed lotem.

**Rama czasowa.** Okno zawodów wynosi 13 miesięcy; filozofia ProtoFlightModel; kolejność: próba statyczna przed lotem, odzysk obowiązkowy, cel apogeum >5 km. Ścieżka krytyczna to wtryskiwacz → zimny przepływ → próba statyczna; sekwencja faz (sekcja 7) jest podporządkowana tej kolejności.

---

## 2. Architektura obliczeniowa

### 2.1 Jeden plik parametrów jako źródło prawdy

Plik `params/zorza-mk1.yaml` jest jedynym miejscem, w którym istnieją wartości projektowe. Każda wielkość ma jednostkę parsowaną przez `pint`; loader (`sim/zorza_sim/params.py`, walidacja przez `pydantic` + JSON Schema w `params/schema/`) odrzuca wartość bez jednostki lub spoza zakresu. Wartości typu `2.4 kg` czy `[6 s, 11 s]` parsują się z YAML jako łańcuchy — schema deklaruje je jako `quantity string` (wzorzec + jednostka wymagana), żeby walidacja nie przepuszczała gołych liczb wbrew konwencji twardej nr 3. Wielkości POCHODNE (np. ciśnienie równowagowe od temperatury) nie są wejściami — trzymamy je wyłącznie jako wartości odniesienia w testach. Przykładowy plik z realnymi wartościami z ustaleń sesji:

```yaml
meta:
  vehicle: ZORZA-MK1
  revision: 2026-08-08-B
  status_notes:
    - "Dysza ZAMROZONA (wykonana)"
    - "Wspolczynniki regresji r=a*Gox^n DO WERYFIKACJI zrodlami i proba statyczna"

environment:
  ambient_temperature: 20 degC
  ambient_pressure: 101.325 kPa
  launch_site_elevation: 200 m          # TBD wg miejsca startu
  rail_length: 12 m                     # dluga wyrzutnia wg zalecenia SpaceForest, TBD

oxidizer_tank:
  fluid: N2O
  type: self_pressurizing               # zbiornik samoprezny, bez nadprezu zewnetrznego
  od: 60 mm
  length_max: 1900 mm
  volume: 4.35 L
  fill_mass_initial: 2.4 kg             # WSTEPNE; ostateczna masa z mass/propellant_budget.py
                                        # (asercja: utleniacz NIE MOZE przezyc paliwa, sekcja 5.2;
                                        # przy O/F 4-5 i ziarnie 0.415 kg nominal 2.4 kg LAMIE asercje)
  temperature_initial: 20 degC          # ZRODLO PRAWDY; cisnienie rownowagowe jest pochodna
  pressure_reference: 50.6 bar          # POCHODNA p_sat(T0), wartosc odniesienia testowa (NIST ~50.6,
                                        # CoolProp 50.53); NIE wejscie modelu
  pressure_nominal: 65 bar
  meop: 85 bar
  burst_design: 170 bar                 # SF 2.0 wzgledem MEOP
  max_pad_temperature: 30 degC          # TWARDY limit tankowania/oczekiwania; izochora 552 kg/m3
                                        # daje MEOP ~42 degC — patrz crosscheck 'izochora' w verify/
  relief_device:
    type: TBD                           # zawor bezpieczenstwa LUB plytka bezpieczenstwa (burst disc)
    set_pressure: "< MEOP"              # pozycja OBOWIAZKOWA w BOM (3000/6000)
  ports: SAE-6                          # dwustronny; port = lokalne przewezenie, akceptowalne

feed_line:
  tube:
    od: 12.7 mm                         # 1/2 cala
    wall: 1.245 mm                      # 0.049 cala
    id: 10.2 mm
    alternative: "metryczna 12x1 (ID 10.0 mm)"
  main_valve:
    kv_min: 2.0                         # MUSI byc aktywnie zamykalny w locie
    in_flight_closable_evidence: "static-test/…/valve-actuation-XXX.md"
                                        # SCIEZKA DO DOWODU (log testu aktuacji pod cisnieniem);
                                        # flaga bez pliku nie przechodzi asercji 5.2
  filter_rating: 100 um

injector:
  type: showerhead
  holes: { count: 7, diameter: 1.40 mm }   # pole 10.78 mm2; przedzial proj. 10.5-11.4 mm2
  cd_spi: [0.60, 0.65]
  dyer_area_correction: 1.15               # mnoznik POLA (+15%): kompensacja SPADKU przeplywu
                                           # dwufazowego — Dyer OBNIZA mdot wzgledem SPI
  mdot_ox_design: 0.28 kg/s
  inserts_replaceable: true
  cold_flow_calibration_required: true     # OBOWIAZKOWA przed proba goraca
  plate_material: "stal (gatunek TBD)"

grain:
  fuel: paraffin
  density: 900 kg/m^3
  od: 55 mm
  id_initial: 27 mm
  length: 250 mm
  mass: 0.415 kg
  web: 14 mm
  regression:
    law: "r = a * Gox^n"
    a: null                              # DO WERYFIKACJI; przedzial literaturowy w verify/
    n: null                              # UWAGA: jednostka a zalezy od n — konwencja: a w mm/s
                                         # przy Gox znormalizowanym do 1 kg/(m2*s), udokumentowana
                                         # jako jawny wyjatek od pint w units.py
    burn_time_envelope: [6 s, 11 s]      # niepewnosc wspolczynnikow
    gox_initial: 489 kg/(m^2*s)          # POCHODNA (0.28 kg/s / pole portu ID27); gorna granica
                                         # zakresow zrodlowych a,n — patrz R3 i assumptions.yaml

chamber:
  case: { material: "Al 6061-T6 (atest stopu WYMAGANY)", id: 57 mm, od: 60 mm, wall: 1.5 mm }
  pc_design: 35 bar
  sf_cold_at_pc: 4.0
  wall_temp_limit: 200 degC              # kryterium projektowe scianki
  bare_wall_survival: "< 0.7 s"          # gola scianka umiera; ablator obowiazkowy
  ablator: { thickness: [3 mm, 4 mm], sections: [pre_combustion, post_combustion], material: TBD }
  hydro_test: 68 bar

nozzle:                                  # ZAMROZONA, WYKONANA
  frozen: true
  material: TBD                          # DO USTALENIA u wykonawcy — potrzebne do modelu erozji
  inlet_diameter: 25 mm
  throat_diameter: 13 mm
  exit_diameter: 32 mm
  expansion_ratio: 6.05
  throat_erosion_rate: null              # dDt/dt; zalozenie otwarte, kalibrowane pomiarem Dt
                                         # przed/po kazdej probie (sekcja 5.5)

performance:                             # OCZEKIWANIA, nie wejscia modelu — trafiaja do testow
                                         # akceptacyjnych i raportu wrazliwosci, nie do DAG
  of_target: [4.0, 5.0]                  # wg zalecenia SpaceForest; 6.0 odrzucone
  thrust_expectation: 670 N              # tor wlasny; SpaceForest ~490 N — rozbieznosc do wyjasnienia
  thrust_goal_range: [600 N, 1500 N]     # 1500 N NIEOSIAGALNE z ta dysza
  ox_supply_time_at_2p4kg: [8.6 s, 9.3 s]  # UWAGA: spojne z O/F~6, ktore odrzucono; realny czas
                                           # podawania wyznacza propellant_budget

airframe:
  od: 64 mm
  id: 60 mm
  length: 2720 mm
  ld_ratio: 42.5                         # ostrzezenie SpaceForest: gietnosc, precesja
  skin: { material: CFRP, thickness: 2 mm, layers: 8 }
  fins:
    count: 4
    planform: trapezoidal
    material: TBD                        # wymagane do flutteru (modul scinania G) przed Faza 4
    thickness: TBD                       # jw. — NACA TN 4197 wymaga grubosci
  static_margin_launch_target: [1.8, 2.1]  # kalibry — cel przy ZEJSCIU Z SZYNY (nie caly lot)
  static_margin_powered_floor: 1.5         # podloga przez lot napedzany
  static_margin_powered_ceiling: 3.5       # sufit przeciw weathercockingowi/precesji
  boattail: { d_from: 64 mm, d_to: 60 mm }

recovery:
  mandatory: true
  scheme: dual_event                     # prawdopodobnie dwustopniowy: drogue + main
  main_deploy_altitude: TBD
  descent_rate_main: TBD

mission:
  apogee_goal: "> 5 km"
```

### 2.2 Moduły obliczeniowe i DAG

Każdy moduł jest czystą funkcją: wejście = obiekt parametrów + wyniki modułów upstream, wyjście = typowany dataclass. Graf zależności (`sim/zorza_sim/dag.py`) wykonuje moduły topologicznie i cache'uje wyniki po hashu parametrów wejściowych.

**Sprzężenie zwrotne zbiornik↔komora jest jawnie zamknięte w jednym węźle.** Fizyka jest cykliczna: blowdown zbiornika wymaga mdot(t), mdot z wtryskiwacza wymaga ciśnienia przed wtryskiem ORAZ Pc(t), a Pc zależy od mdot. Czysto topologiczny łańcuch tank→line→injector→ballistics ze sztywnym Pc=35 bar dałby fałszywie zbieżną krzywą ciągu (punkt pracy 35 bar jest chwilowy — Pc opada wraz z p_zb). Dlatego węzeł `ballistics/engine_transient.py` integruje ODE zbiornik+linia+wtrysk+komora z punktem stałym per krok czasowy; `props/n2o.py` i `combustion.py` pozostają czystymi funkcjami-zależnościami tego węzła, a jego wyjściem są p_zb(t), mdot(t), Pc(t), O/F(t), F(t).

```
props_n2o ──────────────┐
combustion (cea) ───────┤
mass/propellant_budget ─┤   (dopuszczalna masa tankowania z celu O/F i obwiedni a,n)
                        ▼
        engine_transient (ODE: zbiornik + linia + wtrysk + komora)
                        │   → p_zb(t), mdot(t), Pc(t), O/F(t), F(t)
                        ▼
              thermal_structural
                        ▼
cad + bom ─→ mass_budget ─→ trajectory_6dof ─→ stability_aeroelastic ─→ recovery ─→ reports
                  ▲
   engine_transient (krzywa ciagu, ubytek mas) ─┘
```

| Moduł (plik) | Wejścia | Wyjścia | Biblioteka | Źródło walidacji (test jednostkowy) |
|---|---|---|---|---|
| `props/n2o.py` | T, p | p_sat(T), gęstości cieczy/pary, entalpie, prędkość dźwięku — z CoolProp (EOS Lemmon–Span); **lepkość i przewodność cieplna — WŁASNA korelacja/tabela interpolowana** (CoolProp NIE MA modelu transportowego dla N2O — wywołanie lepkości rzuca wyjątek) | CoolProp (tylko EOS) + własna korelacja z ESDU 91022 / RocketProps | Tablice nasycenia NIST WebBook i ESDU 91022; test: p_sat(20°C)=50,6 bar ±2% (z udokumentowaniem, z którego równania stanu pochodzi wartość odniesienia), gęstości przy 0/10/20/30°C ±1%; lepkość vs 2–3 ręcznie wpisane punkty tabelaryczne ESDU |
| `feed/tank.py` (blowdown zbiornika samoprężnego) | masa napełnienia z `propellant_budget`, V=4,35 l, T0=20°C, mdot(t) | p_zb(t), T_zb(t), jakość x na wylocie, moment przejścia ciecz→para | CoolProp + własny model równowagowy | Whitmore i Chandler, „Engineering Model for Self-Pressurizing Saturated-N2O-Propellant Feed Systems" (JPP 2011) — odtworzenie opublikowanej krzywej p(t) opróżniania ±5%; alternatywnie Zilliac i Karabeyoglu AIAA 2005-3549 |
| `feed/line.py` | geometria linii (ID 10,2 mm), Kv zaworu ≥2, filtr 100 µm, przewężenie SAE-6, mdot | Δp per element, p przed wtryskiwaczem, prędkości, liczba kawitacji, **margines do flashowania: p_statyczne w każdym punkcie linii − p_sat(T_zb)** (ciecz jest NA nasyceniu — model jednofazowy jest optymistyczny, wpis w validity.md) | własny (Darcy–Weisbach + Colebrook + Kv wg IEC 60534; lepkość z `props/n2o.py`) | Przykłady liczbowe Crane TP-410; test: bilans Δp dla 0,28 kg/s cieczy N2O w ID 10,2 mm zgodny z obliczeniem ręcznym z sesji |
| `feed/injector.py` | p przed wtryskiem (PO stratach linii), p_komory, geometria otworów, Cd | mdot_ox modelami SPI, HEM i Dyer (NHNE), pole wymagane dla mdot zadanego. **Kierunek fizyki: dla cieczy nasyconej mdot_HEM < mdot_Dyer < mdot_SPI; korekta +15% dotyczy POLA (Dyer obniża przepływ, więc pole rośnie z ~8,7–9,5 mm² SPI do 10,5–11,4 mm²)** | własny; wzory SPI/HEM/Dyer | Dyer et al., AIAA 2007-5702; dane przepływowe z pracy doktorskiej Waxmana (Stanford 2014); test: dla mdot=0,28 kg/s, Cd 0,60–0,65, ciśnienia przed wtryskiem po stratach linii i korekty pola +15% wychodzi 10,5–11,4 mm², rekomendacja 7×1,40 mm (10,78 mm²); test kierunku: mdot_HEM < mdot_Dyer < mdot_SPI |
| `ballistics/combustion.py` | O/F, Pc, skład parafiny | c*, T_spalania, gamma, mas. cząsteczkowa, Cf teoretyczne, Isp | **wymienny backend: najpierw ewaluacja oficjalnego pakietu NASA `cea` (PyPI, gotowe wheels Linux/macOS/Windows), rocketcea jako fallback** (rocketcea na CI wymaga gfortran + f2py — krok `apt-get install gfortran` w sim.yml, wersje w constraints.txt); Cantera jako drugi tor | Opublikowane przebiegi NASA CEA dla parafina/N2O (tablice w Karabeyoglu et al. 2004); test: c* i Tc przy O/F=4,5 i Pc=35 bar ±2% wobec CEA online; potwierdzenie stechiometrii ~9,4 i maksimum Isp przy O/F ~7–8 |
| `mass/propellant_budget.py` **(NOWY — węzeł przed asercjami bezpieczeństwa)** | cel O/F, geometria ziarna, obwiednia a,n, margines bezpieczeństwa | dopuszczalna masa tankowania (lub wymagana długość/grubość ziarna) taka, by `t_supply_ox ≤ t_burn_fuel_min − margines` w najgorszym rogu obwiedni; macierz wariantów: mniejsze tankowanie (~1,7–1,9 kg przy O/F 4,5) / dłuższe ziarno / zamknięcie zaworu na sygnał wypalenia (z detekcją, nie flagą) | własny (bilans całkowy mas) | Rachunek ręczny bilansu mas w `verify/`; twarda asercja 5.2 |
| `ballistics/engine_transient.py` (balistyka wewnętrzna, węzeł ODE) | geometria ziarna OD55/ID27/L250, prawo r=a·Gox^n, stan zbiornika, linia, wtrysk, dysza Dt=13 mm, opcjonalny dDt/dt (erozja) | Pc(t), O/F(t) (przesuw), r(t), web(t), czas wypalenia, krzywa ciągu F(t), impuls całkowity, p_zb(t), mdot(t) | własny (0D/quasi-1D, integracja ODE z punktem stałym per krok) + backend CEA | Współczynniki a, n z literatury: Karabeyoglu et al., „Scale-up Tests of High Regression Rate Paraffin-Based Hybrid Rocket Fuels" (**Journal of Propulsion and Power, vol. 20, 2004**) + min. 1 niezależne źródło; **warunek: zakres Gox publikacji musi obejmować zakres misji (~150–490 kg/(m²·s) od zapłonu do wypalenia)**; test regresyjny: dla przedziału literaturowego a, n czas wypalenia mieści się w 6–11 s; twarda asercja porównania z czasem podawania N2O (sekcja 5 — utleniacz nie może przeżyć paliwa) |
| `thermal/` (`bartz.py`, `wall.py`, `ablator.py`) | Pc(t), T_spalania, geometria komory ID57/ścianka 1,5 mm, grubość ablatora 3–4 mm | strumień ciepła (Bartz), T_ścianki(t), czas do 200°C, margines ablatora | własny (Bartz + 1D przewodzenie niestacjonarne) | Przykład liczbowy Bartza z Huzel i Huang; nagrzewanie ścianki vs rozwiązanie analityczne półprzestrzeni; test: goła ścianka Al przekracza 200°C w <0,7 s (odtworzenie ustalenia sesji) |
| `structures/case.py` | Pc=35 bar, geometria, materiał 6061-T6 | naprężenie obwodowe, SF na zimno, ciśnienie próby hydro | własny (cienkościenne + Roark) | Wzory Roark's Formulas; test: SF=4,0 na zimno przy 35 bar dla ID57/ścianka 1,5 mm/6061-T6; próba hydro 68 bar poniżej granicy plastyczności |
| `mass/budget.py` | `bom/*.yaml` (pola mass_g, cg_offset per pozycja) + właściwości masowe z CAD | masa startowa, CG(t), momenty bezwładności; **dla zbiornika ~1,9 m ubytek N2O modelowany poziomem cieczy (położenie CG cieczy i pary), nie skalarem — istotne dla SM(t)** | własny; wzorzec sprzężenia BOM↔CAD z Quiver (`src/tests/test_bom.py`) | Kontrola krzyżowa: masa/CG z CadQuery vs PartMode `cad_query geometry.health` (ten sam kernel OCCT, niezależna ścieżka); **ważenie fizycznych części jako WYMÓG bramki release full-vehicle** (nie „docelowo") |
| `flight/trajectory.py` | krzywa ciągu, budżet mas, geometria płatowca, atmosfera, wiatr, wyrzutnia | trajektoria 6DoF, apogeum, max-Q, prędkość zejścia z szyny, kąt natarcia(t) | RocketPy (jeśli wewnętrzny model zbiornika HybridMotor pogryzie się z własnym blowdown — fallback GenericMotor z krzywą ciągu CSV + krzywą masy z własnego modułu; zapisane w validity.md) | Reprodukcja opublikowanego lotu walidacyjnego RocketPy (Ceotto et al. 2021, lot Valetudo) w ramach tolerancji autorów; kontrola krzyżowa apogeum z OpenRocket (±10%) |
| `flight/stability.py` + `structures/fin_flutter.py`, `structures/body_bending.py` | geometria płatowca L=2720 mm, L/D=42,5, stateczniki (materiał i grubość z params — wymagane dla G), CFRP 2 mm, profil prędkości z trajektorii | CP (Barrowman), SM(t), prędkość krytyczna flutteru, pierwsza częstość giętna kadłuba, odpowiedź na podmuch (precesja, obwiednia kąta natarcia) | własny + RocketPy (CP); odpowiedź na ostrzeżenie SpaceForest | CP Barrowmana vs OpenRocket; flutter wg NACA TN 4197 (Martin) z kontrolą krzyżową FinSim; częstość giętna vs Euler–Bernoulli; kryteria: SM 1,8–2,1 kalibra przy zejściu z szyny, podłoga/sufit SM w locie napędzanym (sekcja 5.2), flutter > 1,5 × max prędkość lotu, separacja częstości giętnej od precesji |
| `flight/recovery.py` | apogeum, masa po wypaleniu, schemat dwustopniowy | dobór powierzchni drogue/main, obciążenie otwarcia, prędkości opadania, dryf (obciążenie otwarcia → sprawdzenie grodzi/kotwiczeń: poza zakresem wstępnym, jawna notka w validity.md) | własny (metoda Pflanza) | Przykłady z Knacke, „Parachute Recovery Systems Design Manual"; test: obciążenie otwarcia zgodne z przykładem podręcznikowym ±5% |
| `report/` (`xlsx.py`, `datasheet.py`, `landing_json.py`, `prompter_events.py`, `rocket_model.py`) | wyniki wszystkich modułów | XLSX (arkusz per moduł + parametry + formuły), karta danych MD/PDF, JSON-y integracyjne, `events.jsonl` | openpyxl/XlsxWriter | Test determinizmu: dwa uruchomienia dają identyczne treściowo pliki; **dla XLSX porównanie po ponownym odczycie (openpyxl) albo stała data w metadanych zip — kontener xlsx ma znaczniki czasu i naiwne porównanie bajtów byłoby flaky** (wzorzec `render --check` z Quiver `src/quiver/bom/render.py`) |

**Zasada rozstrzygania rozbieżności ciągu (670 N vs ~490 N SpaceForest):** moduł balistyki ma test „reprodukcja punktu pracy" (Pc=35 bar przy zbiorniku ~50,6 bar) i osobny raport wrażliwości (Cd wtryskiwacza, sprawność c*, straty dwufazowe), który jawnie pokazuje, przy jakich założeniach wychodzi 490 N, a przy jakich 670 N. Rozstrzyga próba statyczna.

---

## 3. Struktura repozytorium i konwencje

Wzorzec: Arrow-air/project-quiver (BOM YAML jako źródło prawdy, generator z bramką `--check`, testy bazowe złożenia, trójka `template.md`+`guide.md`+numerowane logi), dostosowany do rakiety. Nazwy katalogów zgodne z wymaganiem: `sim/`, `cad/`, `bom/`, `docs/`, `static-test/`, `release/`.

```
<repo> = PadraigShiverse/ZORZA   # decyzja D-006: monorepo (landing Vite w korzeniu obok katalogow systemu)
├── README.md                    # opis, tabela zasobow, jak uruchomic bez PROMPTER-a
├── LICENSE                      # decyzja przed pierwszym commitem (sekcja 8)
├── Makefile + .make/*.mk        # cienki agregat; lint w Dockerze (wzor Quiver, obrazy publiczne)
├── .github/workflows/
│   ├── sanity.yml               # cspell + markdown-link-check + editorconfig
│   ├── sim.yml                  # pytest sim/ + testy walidacyjne + bramka determinizmu raportow
│   │                            # (+ apt-get install gfortran, gdy backend rocketcea)
│   ├── verify.yml               # NIEZALEZNY tor bezpieczenstwa: pytest, ktory NIE importuje
│   │                            # zorza_sim (sekcja 5) — porownuje z artefaktami JSON symulacji
│   ├── cad.yml                  # pytest cad/ + smoke-eksport zlozenia STEP + spojnosc CAD<->BOM<->SIM
│   └── release.yml              # budowa pakietu etapu na tag release/*; rysunki PartMode sa
│                                # commitowanymi WEJSCIAMI (sekcja 4.2), nie krokiem CI
├── params/
│   ├── zorza-mk1.yaml           # JEDYNE zrodlo prawdy parametrow (sekcja 2.1)
│   └── schema/params.schema.json  # wielkosci jako 'quantity string' (jednostka wymagana)
├── sim/
│   ├── pyproject.toml + constraints.txt   # przypiete wersje (wzor Quiver src/constraints.txt)
│   ├── zorza_sim/
│   │   ├── units.py  params.py  dag.py
│   │   ├── props/n2o.py                   # CoolProp EOS + wlasna korelacja lepkosci (ESDU)
│   │   ├── feed/{tank.py, line.py, injector.py}
│   │   ├── ballistics/{combustion.py, regression.py, engine_transient.py}
│   │   ├── thermal/{bartz.py, wall.py, ablator.py}
│   │   ├── structures/{case.py, fin_flutter.py, body_bending.py}
│   │   ├── mass/{budget.py, propellant_budget.py}
│   │   ├── flight/{trajectory.py, stability.py, recovery.py}
│   │   └── report/{xlsx.py, datasheet.py, landing_json.py, prompter_events.py, rocket_model.py}
│   └── tests/                   # testy walidacyjne wg tabeli w sekcji 2.2
├── cad/
│   ├── zorza_cad/               # pakiet CadQuery; podkatalogi = kategorie BOM
│   │   ├── propulsion/{nozzle.py, chamber_case.py, injector_plate.py, bulkhead.py}
│   │   ├── airframe/{tube.py, fins.py, boattail.py, rings.py}
│   │   ├── recovery/…  gse/…
│   │   ├── assembly.py          # pelne zlozenie; eksport STEP z CLI
│   │   └── export.py            # STEP AP214 (OCCT Interface_Static 'write.step.schema'),
│   │                            # DXF (ezdxf; przekroje 2D budowane jawnie dla czesci plaskich)
│   ├── drawings/                # ZATWIERDZONE rysunki kontrolne z PartMode (PDF/SVG, commitowane)
│   │                            # + para hashy: SHA-256 STEP uzytego do rysunku ↔ SHA-256 PDF
│   ├── steps/ + steps/vendor/   # {XXXX}_nazwa.step; vendor przez tools/simplify_step.py
│   └── tests/                   # bbox, liczba bryl, masa/CG per czesc vs mass/budget.py
├── bom/
│   ├── meta.yaml                # config, date, cost_as_of
│   ├── 1000-airframe.yaml  2000-recovery.yaml  3000-propulsion.yaml   # w 3000: relief device
│   ├── 4000-avionics.yaml  5000-harness.yaml   6000-gse.yaml   fasteners.yaml
│   ├── assembly.yaml            # ZRODLO krokow montazu: kroki z odwolaniami do 4-cyfrowych ID,
│   │                            # narzedzia, momenty dokrecania — wejscie generatora bom.json
│   │                            # (pole assembly[] BuildGuideProfile) i docs/Manufacturing/
│   └── README.md                # schemat pozycji (port z Quiver) + pola mass_g, cg_offset_mm
├── procurement/orders.yaml      # tablica zakupow (dostawca, nr zamowienia, koszt, ETA, needed-by)
│                                # — jedyne zrodlo prawdy zakupow; warstwa koordynacji tylko ja czyta
│                                # (ekstrakcja ClickUp 2026-08-08)
├── verify/                      # TOR BEZPIECZENSTWA (sekcja 5) — WYKONYWALNY, osobny workflow
│   ├── assumptions.yaml
│   ├── validity.md
│   ├── crosschecks/
│   └── tests/                   # pytest bez importu zorza_sim: liczy z params + stalych zrodlowych
├── docs/
│   ├── decisions.md             # rejestr decyzji: data, decyzja, kontekst, git_ref (ekstrakcja ClickUp)
│   ├── risks.yaml               # rejestr ryzyk: id, opis, wplyw, wlasciciel, status (ekstrakcja ClickUp)
│   ├── Manufacturing/           # BOM.md i bom.csv GENEROWANE (z bom/*.yaml + assembly.yaml)
│   ├── Operations/              # procedury tankowania (z TWARDYM limitem T zbiornika na stanowisku),
│   │                            # checklisty stanowiska
│   ├── Engineering-Reports/     # raport per etap/prototyp
│   └── Archive/
├── static-test/                 # odpowiednik flight-test/ Quivera
│   ├── ENG-A/{template.md, guide.md, 001.md…, daq-config/}
│   └── test-plans/              # plan kampanii + tabela kanal DAQ -> metryka -> wzor
├── tools/simplify_step.py       # odchudzanie vendorowych STEP (wzorzec: Quiver
│                                # src/tools/simplify_step.py) PRZED pierwszym commitem
└── release/                     # definicje pakietow etapow (sekcja 4); GOTOWE pakiety publikowane
                                 # jako assety GitHub Releases (limit git-lfs na darmowym GitHubie:
                                 # 1 GB magazynu / 1 GB transferu); git-lfs tylko cad/steps/vendor/
```

**Konwencje twarde:**
1. Jedna numeracja spina wszystko (wzorzec Quiver): 4-cyfrowe ID BOM = prefiks pliku STEP (`3110_nozzle.step`) = etykieta w drzewie CAD = identyfikator części w wynikach symulacji („zawór 3210 nie otworzył się w t+2,1 s").
2. Test trójstronnej spójności (rozszerzenie `test_bom.py` z Quiver): każda część istnieje w CAD, BOM i modelu masowym symulacji, albo ma jawną notkę wyjaśniającą.
3. Wszystkie wielkości fizyczne w kodzie przechodzą przez `pint`; goła liczba float na granicy modułów nie przechodzi review. Udokumentowany wyjątek: współczynnik `a` prawa regresji (jednostka zależna od `n`) — konwencja w `units.py`: a w mm/s przy Gox znormalizowanym do 1 kg/(m²·s).
4. Artefakty generowane (BOM.md, CSV, JSON-y) są commitowane, a CI odrzuca PR ze stale'ym wyjściem (`--check`).
5. Binaria STEP/PNG: dyscyplina od pierwszego commita — `simplify_step.py` przed dodaniem, git-lfs dla `cad/steps/vendor/`; pakiety release jako assety GitHub Releases, nie w historii repo (lekcja z Quivera: 313 MB repo przez binaria w historii).
6. Dysza jest zamrożona: `cad/zorza_cad/propulsion/nozzle.py` odtwarza geometrię wykonanej części (25/13/32 mm, eps=6,05) i jest oznaczona `FROZEN`; zmiana wymaga jawnej decyzji właściciela.

---

## 4. CAD-as-code i „przycisk" release

### 4.1 Decyzja: CadQuery jako droga podstawowa, PartMode przez MCP jako usługa uzupełniająca

Zgodnie z analizą czytelnika PartMode (AGPL-3.0 — kodu nie wolno wkleić do repo; headless eksportuje wyłącznie STEP; rysunki wymagają sesji przeglądarkowej z zatwierdzeniem człowieka) oraz analizą Quivera (build123d/CadQuery + OCCT działa w CI bez sieci):

| Część | Narzędzie | Uzasadnienie |
|---|---|---|
| Komora (rura ID57/OD60), denka/grodzie | CadQuery | Osiowosymetryczne revolve/extrude; parametry z `params/zorza-mk1.yaml` wprost; regeneracja w CI bez sieci |
| Płyta wtryskiwacza (7×1,40 mm, wkładki wymienne) | CadQuery | Wzory otworów polarne to najsilniejsza strona code-CAD; liczba i średnica otworów współdzielone z `feed/injector.py` — jedna zmiana przelicza i CAD, i mdot |
| Dysza — model | CadQuery (FROZEN) | Odtworzenie wykonanej geometrii do złożenia i budżetu mas |
| Dysza, płyta wtryskiwacza — **rysunki kontrolne** z wymiarami, tolerancjami i GD&T | PartMode przez MCP, sesja przeglądarkowa — **poza CI, jako zatwierdzone wejścia release** (sekcja 4.2) | Jedyna z dwóch dróg z prawdziwymi rysunkami (rzuty OCCT HLR, wymiary asocjacyjne, GD&T — `docs/drawing-gdt.md` PartMode); zatwierdzenie człowieka w pętli preview→commit jest dla rysunku kontrolnego zaletą; kontur importowany ze STEP wygenerowanego przez CadQuery |
| Stateczniki, wręgi, boattail | CadQuery | Płaskie profile → DXF (ezdxf) do cięcia laser/waterjet; parametry wspólne z modułem stateczności |
| Sekcja odzysku — złożenie | Hybryda | Części w CadQuery; złożenie z mate'ami i widokiem rozstrzelonym (dokumentacja montażu) w PartMode; niezależny audyt masy/CG przez `cad_query geometry.health` |
| Zbiornik | CadQuery (obwiednia) | Do czasu decyzji o wykonawcy (sekcja 8) tylko obwiednia OD60×L1900 z portami SAE-6 do złożenia i budżetu mas |

**Uzupełnienie — `text-to-cad` (github.com/earthtojake/text-to-cad, MIT; raport `~/RAPORT_WDROZENIOWY_TRELLIS2_TEXT_TO_CAD_2026-08-08.md`).** Harness skilli dla Claude Code/Codex, w którym agent pisze parametryczny CAD w build123d (OpenCascade — ta sama rodzina co CadQuery) z lokalnym viewerem; licencja MIT pozwala adaptować kod i skille wprost do naszego repo. Zastosowania u nas: (1) agentowe autorstwo części w `cad/zorza_cad/` — agent pisze kod modelu, ale artefakty przechodzą przez nasz niezmieniony kontrakt (PR w git, eksport STEP AP214, test spójności CAD↔BOM↔SIM); (2) skill `step.parts` jako źródło gotowych STEP części katalogowych (śruby, łożyska, złączki) do `cad/steps/vendor/` przez `simplify_step.py`; (3) skill DXF pod cięcie stateczników i wręg; (4) tor G-code WYŁĄCZNIE dla oprzyrządowania drukowanego (formy ablatora, uchwyty stanowiska, prowadnice) z obowiązkową recenzją przed drukiem — zero automatycznego startu maszyn. Decyzja na Fazę 3: CadQuery vs build123d jako biblioteka bazowa (obie na OCCT, identyczny eksport STEP; build123d daje zgodność ze skillami text-to-cad) — rozstrzygamy przy pierwszym CAD, kontraktów nie zmienia.

Zasady licencyjne: kod PartMode nigdy nie trafia do repo (granica = API sieciowe MCP); wyniki (STEP/DXF/SVG) są danymi użytkownika wolnymi od copyleft. Przy szerszym użyciu headless — self-host (`npm ci && npm run build && npm start`, port 4401), żeby dokumenty nie leżały na koncie partmode.com.

Kontrola krzyżowa CAD: dla części krytycznych (komora, płyta, dysza) właściwości masowe liczone dwiema ścieżkami — CadQuery i PartMode `geometry.health` — muszą się zgadzać w 1% masy i 1 mm położenia CG (uwaga: obie ścieżki dzielą kernel OCCT, więc trzecim, rozstrzygającym torem dla masy/CG jest ważenie fizycznych części — wymóg bramki release full-vehicle); hash SHA-256 STEP z `partmode_headless_export_step` trafia do manifestu pakietu jako dowód niezmienności geometrii.

### 4.2 „Przycisk" release

Komenda: `make release STAGE=<etap> VERSION=<x.y.z>` (implementacja: `python -m zorza_sim release --stage <etap>`). Etapy odpowiadają etapom inżynieryjnym i dzielą się na dwie ścieżki:

- **Ścieżka napędowa (5a):** `feed-system`, `injector`, `chamber`, `grain` — buduje się po Fazie 3 (DAG do termiki/struktury + CAD części napędu); to ona zasila kampanię prób statycznych.
- **Ścieżka lotna (5b):** `airframe`, `recovery`, `full-vehicle` — buduje się po Fazie 4.

Sekwencja:

1. Pełny przebieg DAG symulacji na `params/zorza-mk1.yaml`. **Asercje bezpieczeństwa są ZAKRESOWANE per etap:** release etapu blokują twardo tylko asercje dotyczące jego zakresu (injector: pole/mdot/kalibracja zimnym przepływem; chamber: termika/SF; grain i full-vehicle: obwiednia czasu palenia i budżet propelantów). Asercje spoza zakresu etapu, które nie przechodzą, trafiają do manifestu jako `open_risks` z wymaganym potwierdzeniem właściciela — release etapu `grain` i `full-vehicle` pozostaje twardo zablokowany do weryfikacji a, n.
2. Regeneracja CAD części etapu; eksport **STEP AP214** (OCCT przez CadQuery, schemat AP214 ustawiony jawnie w `cad/zorza_cad/export.py`) i **DXF** (ezdxf) dla części płaskich.
3. **PDF rysunków kontrolnych:** rysunki z PartMode są zatwierdzonymi WEJŚCIAMI, nie wyjściami release (sesji przeglądarkowej z człowiekiem nie da się wykonać w `release.yml` na tagu). Zatwierdzone PDF/SVG leżą commitowane w `cad/drawings/` wraz z parą hashy (SHA-256 STEP użytego do rysunku ↔ SHA-256 PDF). Release je tylko pakuje i **FAILUJE, gdy hash bieżącego STEP części rozjechał się z hashem przypiętym do zatwierdzonego rysunku**. Fallback: rzuty generowane z CadQuery bez GD&T, oznaczone „nie do produkcji".
4. **XLSX arkusza wszystkich funkcji**: arkusz „Parametry" (kopia wejść z jednostkami), arkusz per moduł (wejścia, formuła słownie + odwołanie do pliku źródłowego, wynik), arkusz „Krzywa ciągu" z danymi F(t), Pc(t), O/F(t).
5. **BOM**: `bom.csv` (zakupowy, 15 kolumn wg wzorca Quiver) + `bom.json` zgodny ze schematem BuildGuideProfile PROMPTER-a: `{cadRefs: [ścieżki STEP + SHA-256], bom: [pozycje z ID/qty/spec/suppliers], assembly: [kroki z bom/assembly.yaml z odwołaniami do ID], printSettings: {…dla części drukowanych}}`.
6. **Karta danych etapu** (MD+PDF): punkt pracy, wielkości krytyczne z odwołaniem do weryfikacji krzyżowej w `verify/crosschecks/`, granice ważności.
7. `manifest.json`: lista plików z SHA-256, hash commita, wersja parametrów (`meta.revision`), wyniki asercji bezpieczeństwa (w tym `open_risks` z potwierdzeniami). Tag gita `release/<stage>-v<x.y.z>`; pakiet publikowany jako asset GitHub Releases.

**Nazewnictwo pakietu:** `ZORZA-MK1_<etap>_v<x.y.z>` — np. `ZORZA-MK1_injector_v0.2.0`. Wersjonowanie SemVer: MAJOR = zmiana geometrii/punktu pracy części zamrożonej lub zwalidowanej, MINOR = nowe wyniki/dokumenty, PATCH = poprawki dokumentacyjne. Wykonawcy budują wyłącznie wobec tagowanych pakietów, nigdy wobec żywego repo (polityka z `bom/README.md` Quivera — z tą różnicą, że u nas tagi mają istnieć naprawdę od pierwszego release).

### 4.3 Tor wizualny generatywny (TRELLIS.2) — poza inżynierią

**TRELLIS.2 (github.com/microsoft/TRELLIS.2, MIT)** — generatywny model obraz→3D (mesh GLB z pełnym PBR). **Twarda granica: mesh generatywny nigdy nie jest źródłem geometrii inżynierskiej** — nie wchodzi do BOM, CAD ani produkcji (raport źródłowy podkreśla to samo: „AI 3D demo ≠ CAD"). Zastosowanie wyłącznie wizualne: hero-assety na landing (sekcja Misja), materiały promocyjne koła, ewentualnie sceneria w RocketExplorer — nigdy części rakiety, bo te idą z dokładnego potoku STEP→GLB poziomu 2. Wykonanie: HF Space (bez instalacji) albo zdalne GPU ≥24 GB (na Macu brak oficjalnego wsparcia). Priorytet niski, poza fazami 0–7 — nie blokuje niczego i nic na nim nie wisi.

---

## 5. Tor bezpieczeństwa

Katalog `verify/` jest osobny od `sim/`, podlega osobnemu review i jest **wykonywalny i niezależny**: workflow `.github/workflows/verify.yml` uruchamia pytest z `verify/tests/`, który **NIE importuje `zorza_sim`** — liczy z `params/` i ręcznie wpisanych stałych źródłowych (bilans całkowy mas, izochora tankowania, SPI ręczny, naprężenie obwodowe) i porównuje z artefaktami wynikowymi symulacji po JSON. Błąd w module symulacji nie może przejść przez własną asercję niezauważony.

**5.1 Weryfikacje krzyżowe (`verify/crosschecks/`).** Każda wielkość krytyczna ma plik z drugim, niezależnym torem obliczeń i źródłem:

| Wielkość | Tor podstawowy | Drugi tor | Źródło niezależne |
|---|---|---|---|
| p_sat N2O(20°C) ≈ 50,6 bar | CoolProp | tablica NIST wpisana ręcznie | NIST WebBook / ESDU 91022 (udokumentowane, z którego EOS pochodzi wartość odniesienia) |
| Lepkość N2O (ciecz nasycona) | własna korelacja w `props/n2o.py` | punkty tabelaryczne wpisane ręcznie | ESDU 91022 / IHS Property Data |
| Pole wtryskiwacza 10,5–11,4 mm² | `feed/injector.py` (Dyer) | ręczny SPI w arkuszu w `verify/` (~8,7–9,5 mm² przed korektą pola) | Dyer AIAA 2007-5702 + **kalibracja zimnym przepływem (obowiązkowa)** |
| **Izochora tankowania T→p do MEOP** | `feed/tank.py` | izochora ręcznie z tablic (2,4 kg / 4,35 l = 552 kg/m³ > gęstość krytyczna 453 kg/m³; ciecz wypełnia zbiornik ~35,8°C, 80 bar @ 40°C, 91 bar @ 45°C — **MEOP 85 bar osiągalny w słońcu na wyrzutni**) | NIST WebBook; limit `max_pad_temperature` + relief device w BOM + procedura w docs/Operations/ |
| SF komory 4,0 przy 35 bar | `structures/case.py` | wzór obwodowy ręcznie + karta materiałowa | atest stopu 6061-T6 (wymagany) + próba hydro 68 bar |
| Czas do 200°C ścianki | `thermal/wall.py` | rozwiązanie analityczne półprzestrzeni | Huzel i Huang; potwierdzenie w próbie statycznej termoparami |
| Czas wypalenia vs czas podawania | `ballistics/engine_transient.py` + `mass/propellant_budget.py` | bilans całkowy mas ręcznie | min. 2 niezależne publikacje a, n, **których zakres Gox obejmuje zakres misji (~150–490 kg/(m²·s))** + próba statyczna |
| Ciąg ~670 N | pełny DAG | rachunek Cf·Pc·At ręcznie | rozbieżność z ~490 N SpaceForest jawnie w raporcie wrażliwości |
| CG i masa startowa | `mass/budget.py` z BOM | PartMode `geometry.health` (uwaga: wspólny kernel OCCT z CadQuery) | **ważenie fizycznych części — WYMÓG bramki release full-vehicle** |
| Prędkość flutteru, częstość giętna | `structures/*` | FinSim / wzór analityczny | NACA TN 4197; ostrzeżenie SpaceForest jako wymaganie wejściowe |

**5.2 Asercje bezpieczeństwa wykonywane przy każdym przebiegu DAG.** Asercje są zakresowane per etap release (sekcja 4.2, pkt 1); poniżej pełna lista:

- `t_burn_fuel >= t_supply_ox + margines` — **utleniacz nie może przeżyć paliwa** (Al + gorący N2O = przepalenie). Masę tankowania wyznacza `mass/propellant_budget.py`; dopóki a, n niezweryfikowane, asercja liczy najgorszy przypadek obwiedni 6–11 s. **Uwaga: konfiguracja nominalna (ziarno 0,415 kg, O/F 4–5, tankowanie 2,4 kg) NIE przechodzi tej asercji już w nominale — paliwo wypala się w 5,9–7,4 s przy podawaniu 8,6–9,3 s.** Rozstrzygnięcie (decyzja projektowa w Fazie 2, trójwybór): (a) mniejsze tankowanie ~1,7–1,9 kg przy O/F 4,5, (b) dłuższe/grubsze ziarno, jeśli komora pozwala, (c) zamknięcie zaworu głównego na sygnał wypalenia — z realną detekcją (spadek Pc), nie samą flagą;
- zawór główny: zamiast flagi YAML asercja waliduje **ścieżkę do dowodu** — log testu aktuacji zaworu pod ciśnieniem w `static-test/` musi istnieć (mitygacja proceduralna tego samego ryzyka);
- T_ścianki < 200°C przez cały czas palenia z ablatorem 3–4 mm (luz 1 mm jest jawnie oznaczony jako niewystarczający);
- **stateczność (przedefiniowana — twardy korytarz 1,8–2,1 przez cały lot jest fizycznie niewykonalny, bo po wypaleniu CG idzie do przodu i SM rośnie):** SM 1,8–2,1 kalibra **przy zejściu z szyny** (cel projektowy), podłoga SM ≥ 1,5 kalibra przez cały lot napędzany, sufit SM ≤ 3,5 kalibra w fazie napędowej (przeciw weathercockingowi/precesji — nadstateczność pogarsza kąty natarcia w wietrze, krytyczne przy L/D 42,5); po wypaleniu monitoring bez twardej bramki; prędkość zejścia z szyny powyżej minimum stateczności;
- **stabilność sprzężenia zasilania:** `Δp_wtrysk / Pc ≥ 0,15–0,20` przez cały czas palenia, liczona na przebiegu blowdown (p_zb spada z ~50,6 bar, więc stosunek maleje pod koniec palenia);
- **linia zasilania:** p_statyczne w każdym punkcie linii > p_sat(T_zb) + margines (ciecz na nasyceniu — flashowanie przed wtryskiwaczem psuje założenia obu modeli wtrysku); margines jawnie raportowany;
- **zbiornik na stanowisku:** `p_izochora(max_pad_temperature) < MEOP` oraz obecność pozycji relief (zawór bezpieczeństwa lub burst disc nastawiony poniżej MEOP) w BOM; MEOP 85 bar ≥ maksymalne p w misji z marginesem; burst 170 bar (SF 2,0).

**5.3 Rejestr założeń (`verify/assumptions.yaml`).** Każde założenie: identyfikator, treść, wpływ, status (otwarte/zweryfikowane/zamknięte próbą), właściciel. Startowa zawartość: współczynniki regresji parafiny (w tym **pokrycie zakresu Gox misji przez zakres źródłowy publikacji**), **limit zalewania (flooding limit) przy Gox₀ ≈ 490 kg/(m²·s)** — status „do zamknięcia próbą statyczną", **erozja gardzieli dyszy** (materiał dyszy TBD, dDt/dt nieznane), Cd wtryskiwacza przed zimnym przepływem, sprawność c*, model równowagowy zbiornika (bez stratyfikacji), własności ablatora, sztywność CFRP 2 mm z 8 warstw, osprzęt SAE-6 vs BSP (uwaga SpaceForest).

**5.4 Granice ważności (`verify/validity.md`).** M.in.: model blowdown ważny tylko dla fazy ciekłej i T 0–30°C (powyżej 30°C większa poduszka — uwaga SpaceForest); Dyer ważny dla N2O nasyconego; właściwości transportowe N2O spoza CoolProp (własna korelacja, źródło i zakres T udokumentowane); model linii jednofazowy — optymistyczny dla cieczy nasyconej; Bartz to korelacja ±25%; RocketPy nie modeluje aeroelastyki — dlatego moduł zginania/flutteru jest osobny i sprzężony jednostronnie; fallback RocketPy GenericMotor (krzywa ciągu CSV + krzywa masy własna), jeśli HybridMotor pogryzie się z własnym blowdown; sprzężenie obciążenia otwarcia spadochronu ze strukturą — poza zakresem wstępnym.

**5.5 Próba statyczna jako kalibracja.** Format logów: `static-test/ENG-A/` wg wzorca Quiver (template + guide + numerowane logi + snapshot konfiguracji DAQ). Plan pomiarów i mapowanie na parametry modelu:

| Pomiar | Czujnik (minimum) | Kalibruje |
|---|---|---|
| Pc(t) | przetwornik 0–100 bar na komorze | sprawność c*, model balistyki |
| Ciąg F(t) | tensometr ~2 kN na stanowisku | sprawność dyszy (Cf_rzecz/Cf_teor), potwierdzenie 490–670 N |
| Masa N2O(t) | zbiornik na belce tensometrycznej (lub przepływomierz) | Cd efektywne wtryskiwacza, model blowdown p_zb(t) |
| p przed wtryskiwaczem | przetwornik na linii | rozdział Δp linia/wtrysk, Kv rzeczywiste, margines do flashowania |
| Temperatury ścianki | termopary K na zewnętrznej ściance sekcji przed- i dopalania + w ablatorze | model Bartz+1D, dobór grubości ablatora 3 vs 4 mm |
| Masa ziarna przed/po | waga | współczynniki a, n (z czasem palenia i geometrią końcową) |
| **Średnica gardzieli przed/po** | suwmiarka / trzpień kontrolny | **erozja gardzieli dDt/dt** (dysza zamrożona i wykonana — erozja zmienia At, Pc(t) i ciąg, może być nieodwracalna między próbami) |
| Aktuacja zaworu głównego pod ciśnieniem | log procedury (przed kampanią gorącą) | dowód `in_flight_closable` dla asercji 5.2 |

Po każdej próbie skrypt `sim/zorza_sim/report/` porównuje przewidzianą krzywą ciągu z pomiarem (kanał DAQ → metryka → wzór, wzorzec `performance-metrics-flight-plan.md` Quivera), a skalibrowane współczynniki wracają do `params/` osobnym commitem z odwołaniem do logu próby.

---

## 6. Integracje (późniejsze fazy — wyłącznie szwy, zero zależności teraz)

**Wymóg nadrzędny:** system jest samodzielny (czysty Python, uruchamialny przez członka koła bez PROMPTER-a). Integracje to cienkie adaptery w `sim/zorza_sim/report/`, wyłączone domyślnie.

**6.1 PROMPTER — Faza 0 mapy.** Transport zdarzeń jest plikowy, bo `emitRunEvent` to funkcja po stronie TypeScript/serwera PROMPTER-a i czysty moduł Pythona nie ma jak jej wywołać: `report/prompter_events.py` **pisze `events.jsonl` zgodny ze SCHEMATEM zdarzeń kontraktu `praxis_runs`** (JSON Schema w repo, walidowany w CI), a cienki adapter po stronie PROMPTER-a (poza tym repo) czyta plik i woła `emitRunEvent`. Zdarzenia: start/koniec przebiegu DAG, wynik per moduł, wyniki asercji bezpieczeństwa; wyniki liczbowe do arkusza Office/XLSX — bez zmian silnika PROMPTER-a. Później: rig `simulation_run` (długie przebiegi Monte Carlo trajektorii), `run_metrics` (szeregi F(t), Pc(t)), `run_artifacts` (pakiety release), kanały monitorów wg raportu PartMode+Quiver: `ch.evidence` (weryfikacje krzyżowe), `ch.preview-deck` (karta danych), `ch.artifacts` (STEP/PDF), `ch.bom` (U-MON.21, `bom.json`), `ch.assembly` (U-MON.22), `ch.field` (U-MON.25, telemetria prób statycznych z DAQ). `bom.json` jest od Fazy 3 zgodny z BuildGuideProfile `{cadRefs, bom, assembly, printSettings}`, więc szew BOM nie wymaga późniejszej migracji.

**6.2 Landing ZORZA (PadraigShiverse/ZORZA).** `report/landing_json.py` produkuje przy release pliki pod `public/data/missions/` repo landingu — to **nowy katalog** (konwencja Vite `public/`; dziś w repo landingu nie istnieje): `index.json` (status kampanii, przewidywane apogeum, data ostatniej próby), `thrust-curve.json` (F(t) z próby vs model), `trajectory.json` (tablica [t, x, y, z] pod wzorzec replayu z istniejącego `src/components/ArtemisTracker.jsx`). Publikacja commitem do repo landingu (deploy przez git push → Vercel, jak w `deploy.sh`); sekcja Misja jako nowa zakładka `?tab=missions` w istniejącym `src/pages/AcademyPage.jsx` wg analizy czytelnika (4 dotknięcia, zero zmian w routerze). Landing wyłącznie konsumuje dane — arcade'owy `RocketPhysics` w repo landingu nigdy nie jest źródłem prawdy.

**6.3 Interaktywny schemat 3D rakiety („canvas budowy").** Cyfrowy następca whiteboardu „Szkic Rakiety" (ClickUp): rozkładalna makieta 3D całej rakiety, w której każda część jest klikalna i otwiera panel informacyjno-techniczny zasilany wyłącznie danymi wygenerowanymi przez system — żadna wartość nie jest wpisywana ręcznie w widoku.

Weryfikacja dostępności w otwartych repozytoriach (2026-08-08, KOREKTA po drugim przeszukaniu): **interaktywny viewer ISTNIEJE w otwartym repo Arrow — tylko nie w repo sprzętowym.** Komponent `Arrow-air/website/src/components/QuiverModelViewer/Viewer.tsx` (224 linie; ten z filmu w poście) to dokładny wzorzec naszego RocketExplorera na IDENTYCZNYM stosie co landing ZORZA: React + `@react-three/fiber` + drei (`useGLTF` z dekoderem Draco), manifest JSON `{categories: [{label, bom, models: [{label, bom, file, bytes}]}]}` z numerami BOM (pliki typu `3112_propeller_1` — konwencja per-ID jak nasza), hover-to-identify przez podmianę materiału na emissive, przełączniki widoczności grup, suwak rozstrzelenia. **Zastrzeżenie licencyjne: repo `Arrow-air/website` NIE MA pliku licencji** — kod traktujemy jako zastrzeżony: nie kopiujemy ani linii, reimplementujemy wzorzec samodzielnie (to standardowe idiomy R3F), opcjonalnie prosimy Arrow o udzielenie licencji. Repo sprzętowe `project-quiver` trzyma STEP/STL per-ID i statyczne PNG rozstrzeleń; PartMode pozostaje pełnym studiem CAD (AGPL — self-host/deep-link, bez vendoringu). Wniosek: potok „GLB per BOM-ID + manifest + viewer R3F" jest sprawdzony produkcyjnie przez Arrow, więc poziom 2 (bryły GLB ze STEP) przestaje być eksperymentem i staje się ścieżką referencyjną; dekoder Draco hostujemy lokalnie (u Arrow z CDN — u nas polityka samowystarczalności).

Podział ról (zgodnie z zasadą „landing wyłącznie konsumuje"):
- **sim:** `report/rocket_model.py` generuje przy release `rocket-model.json` (JSON Schema w repo, walidacja w CI): lista części w osi stosu — dla każdej 4-cyfrowe ID BOM, nazwa, status, geometria proceduralna poziomu 1 (`{kind: tube|cone|ogive|disk, d, l, …}` liczona z `params/`), dane techniczne (materiał, masa z `mass/budget.py`, wymiary kluczowe, wartości źródłowe — np. dla shower head: 7×1,40 mm, pole 10,78 mm², Cd), linki (STEP, DXF, rysunek, kotwica w karcie danych, wpisy `verify/assumptions.yaml` dotyczące części) oraz `assembly_order` z `bom/assembly.yaml`.
- **landing:** komponent `RocketExplorer` (nowa zakładka obok Misji; R3F już w zależnościach repo). Poziom 1 renderuje bryły proceduralne wprost z JSON — zero konwersji plików, geometria zawsze zsynchronizowana z parametrami. Poziom 2 (opcjonalny, po Fazie 5b) podmienia bryły na GLB konwertowane ze STEP (OCCT/trimesh → glTF; pliki per-ID wzorem Quivera) przy niezmienionym kontrakcie ID.

Inwentarz części (mapowanie whiteboard → kategorie BOM): Nose Cone, kadłub, boattail, stateczniki, wręgi → 1xxx; Spadochron (drogue + główny), ładunki wyrzutowe spadochronu → 2xxx; Utleniacz N2O (zbiornik), Przewody utleniacza [JTW], Shower Head (płyta wtryskiwacza), ignitery, Parafina (ziarno), komora, ablator, dysza → 3xxx; Zasilanie, Awionika → 4xxx. Jedna numeracja spina whiteboard, BOM, STEP, drzewo CAD i wyniki symulacji.

Statusy części — przeniesione z legendy whiteboardu i rozszerzone; źródłem prawdy jest pole `status` w `bom/*.yaml`, kolor obrysu części w canvasie wyłącznie je koduje:
- `FROZEN` — wymiary i materiały w pełni doprecyzowane, nie podlegają dalszym zmianom (dziś: dysza);
- `DESIGN` — w obliczeniach; `SPEC` — parametry ustalone, czeka na wykonawcę/zakup; `ORDERED` / `BUILT` / `TESTED` — cykl wykonawczy.

Interakcje poziomu 1: klik części → panel boczny (ID i nazwa, status, wymiary kluczowe, materiał, masa, wartości źródłowe z parametrów, linki do STEP/DXF/rysunku/karty danych, otwarte założenia z rejestru); suwak rozstrzelenia wzdłuż osi; tryb „budowa" odtwarzający `assembly_order` krok po kroku — to jest „budowalność" schematu; płaszczyzna przekroju do zajrzenia w komorę i zbiornik; `prefers-reduced-motion` respektowane. PROMPTER dostaje wyłącznie deep-link (kanały `ch.cad`/`ch.artifacts` pokazują link i miniaturę — bez osadzania pełnego canvasa w CRT, zgodnie z raportem monitorów).

DoD poziomu 1 (wchodzi do Fazy 7): każda część ze „Szkicu Rakiety" jest klikalna i otwiera panel z danymi pochodzącymi wyłącznie z `rocket-model.json`/`bom.json`; status FROZEN dyszy renderuje się z `bom/3000-propulsion.yaml`, nie z kodu widoku; rozstrzelenie odtwarza kolejność z `bom/assembly.yaml`; `rocket-model.json` waliduje się schematem w CI obu repozytoriów (generator w sim, konsument w landingu).

---

## 7. Fazy wdrożenia

Sekwencja jest podporządkowana ścieżce krytycznej „wtryskiwacz → zimny przepływ → próba statyczna": pakiety napędowe (5a) i kampania prób (6) NIE czekają na moduły lotu (4).

**Reguła dostawy po rewizji H (D-010).** Każda faza kończy się czymś, co inżynier **widzi i klika w aplikacji desktopowej**, a nie tylko funkcją w bibliotece. Do DoD każdej fazy dochodzi jeden warunek: *„wynik fazy jest dostępny w aplikacji — jako panel, przycisk albo pozycja w eksporcie — i działa na parametrach wpisanych przez użytkownika, nie tylko na wartościach domyślnych z pliku"*. Konsekwencja praktyczna: nowa wielkość wchodząca do `params/` ma od razu wpis w `params/status.yaml` (bez tego test-zapadka jest czerwony), a nowy wynik ma miejsce w interfejsie aplikacji. Zakładka `/simulation` na landingu zostaje jako **witryna publiczna** — czyta wygenerowany JSON i niczego nie edytuje.

| Faza | Zakres | Zależy od | DoD |
|---|---|---|---|
| 0 | Szkielet repo, `params/zorza-mk1.yaml` + schema (quantity strings), `units.py`, `params.py`, `dag.py`, CI (sanity + pytest + szkielet verify.yml), licencja | — | CI zielone; loader odrzuca parametr bez jednostki; plik parametrów zawiera komplet wartości z sekcji 2.1 |
| **1** | **Hydraulika N2O + wtrysk (rozpisana niżej): SPI + Dyer; HEM i reprodukcja krzywych Dyera przeniesione do Fazy 2; własna korelacja lepkości N2O** | 0 | Moduły `props/n2o.py`, `feed/tank.py` (statyczny), `feed/line.py`, `feed/injector.py` (SPI+Dyer) zwalidowane; odtworzone dzisiejsze liczby |
| 2 | Balistyka wewnętrzna: `combustion.py` (backend `cea` z PyPI, fallback rocketcea), `regression.py`, `engine_transient.py` (ODE zbiornik+linia+wtrysk+komora), blowdown dynamiczny (walidacja Whitmore–Chandler), **HEM + test reprodukcji krzywych Dyera**, **`mass/propellant_budget.py` + decyzja trójwyboru (tankowanie/ziarno/detekcja wypalenia)**; krzywa ciągu; asercja „utleniacz nie przeżywa paliwa"; raport wrażliwości na średnicę portu początkowego (ID 27 vs 30 mm); **wytyczne z audytu RocketSimulations:** `engine_transient` wg wzorca ich `engine_model.py` z 5 obowiązkowymi poprawkami (audyt §2 — na czele strażnik „utleniacz nie przeżywa paliwa", którego ich pętla nie miała), tabele ich `propellant_db` dopiero po walidacji CEA (wpis A-TERMO-RS), fit Wagnera jako drugi tor w testach blowdownu | 1 | Test c* vs CEA ±2%; obwiednia czasu palenia 6–11 s odtworzona; blowdown vs Whitmore–Chandler ±5%; raport wrażliwości 490 N vs 670 N wygenerowany; propellant_budget wyznacza masę tankowania spełniającą asercję; asercje bezpieczeństwa aktywne w CI (sim.yml + verify.yml) |
| 3 | Termika/struktura komory + BOM (w tym `assembly.yaml` i pozycja relief) + budżet mas + pierwsze CAD (komora, płyta, dysza FROZEN) + decyzja biblioteki code-CAD (CadQuery vs build123d, sekcja 4.1) + `bom.json` BuildGuideProfile | 2 | Test „goła ścianka <0,7 s" i „SF 4,0 na zimno" przechodzą; test trójstronnej spójności CAD↔BOM↔SIM zielony; smoke-eksport STEP w CI |
| 4 | Trajektoria 6DoF (RocketPy) + stateczność/aeroelastyka (zginanie, flutter, precesja — odpowiedź na L/D 42,5) + odzysk; **biegnie równolegle z 5a i 6** | 3 | Reprodukcja lotu walidacyjnego RocketPy; SM 1,8–2,1 kalibra przy zejściu z szyny potwierdzone + podłoga/sufit w locie napędzanym; raport aeroelastyczny z kryteriami (flutter >1,5× v_max, separacja częstości) i rekomendacją długości wyrzutni; apogeum liczone z niepewnością |
| **5a** | **„Przycisk" release — ścieżka napędowa** (feed-system, injector, chamber, grain): STEP AP214 + DXF + PDF (rysunki PartMode jako commitowane wejścia z parą hashy) + XLSX + bom.json + karta danych + manifest; asercje zakresowane per etap | **3** | `make release STAGE=injector` produkuje kompletny pakiet; STEP otwiera się w SolidWorks/CATIA (test ręczny udokumentowany); determinizm raportów w CI; release failuje przy rozjeździe hasha STEP↔rysunek |
| 5b | „Przycisk" release — ścieżka lotna (airframe, recovery, full-vehicle); bramka full-vehicle wymaga ważenia fizycznych części (CG/masa) | 4 | `make release STAGE=airframe` produkuje kompletny pakiet; pakiety publikowane jako assety GitHub Releases |
| 6 | Kampania prób: `static-test/` (template+guide+plan pomiarów, w tym pomiar gardzieli i test aktuacji zaworu), parser logów DAQ, pętla kalibracji a, n, Cd, c*, erozji | **3 + 5a** (nie czeka na 4) | Po pierwszej próbie zimnego przepływu Cd skalibrowane i wpisane do `params/` z odwołaniem do logu; procedura porównania model-pomiar działa na danych syntetycznych |
| 7 | **RocketExplorer W APLIKACJI** — interaktywny schemat 3D z `rocket-model.json` (sekcja 6.3), każda część klikalna, z niej wprost przycisk „otwórz rysunki w CAD"; szwy integracyjne: `events.jsonl` (kontrakt praxis_runs) + adapter po stronie PROMPTER-a; `public/data/missions/*.json` i zakładka Misja **na landingu jako tor osobny** | 5a | Canvas 3D w oknie aplikacji: każda część ze „Szkicu Rakiety" klikalna, panel zasilany wyłącznie wygenerowanymi JSON-ami, FROZEN dyszy z BOM; przebieg symulacji emituje `events.jsonl` walidujący się schematem; system nadal uruchamialny w całości bez PROMPTER-a |

### Faza 1 rozpisana (1 tydzień, kończy się zwalidowanym modułem hydrauliki + wtrysku)

Zakres odchudzony po audycie wykonalności: HEM (solver izentropowy dwufazowy) i reprodukcja krzywych Dyer AIAA 2007-5702 (wymaga digitalizacji danych z artykułu/doktoratu Waxmana) przechodzą do Fazy 2 — rdzeń SPI+Dyer w tydzień jest realny, całość nie była.

**Dzień 1–2 — właściwości N2O.**
- `sim/zorza_sim/props/n2o.py`: p_sat(T), rho_l(T), rho_v(T), h, a_dźwięku przez CoolProp (tylko EOS); **lepkość jako własna korelacja/tabela interpolowana z ESDU 91022** (CoolProp nie ma modelu transportowego dla N2O); wszystkie wyjścia jako `pint.Quantity`.
- `sim/tests/test_n2o_props.py`: p_sat(20°C) = 50,6 bar ±2% (z udokumentowanym źródłem EOS wartości odniesienia); p_sat i rho_l przy 0/10/30°C vs ręcznie wpisane wartości NIST ±1%; lepkość vs 2–3 punkty tabelaryczne ESDU; test zachowania przy T poza zakresem 0–36°C (jawny wyjątek, nie ciche ekstrapolowanie).

**Dzień 2–3 — zbiornik (stan statyczny) i linia.**
- `sim/zorza_sim/feed/tank.py`: stan początkowy zbiornika (V=4,35 l, masa z params, 20°C → p_sat, udziały faz); dynamiczny blowdown zostaje na Fazę 2, ale interfejs (dataclass `TankState`) definiowany teraz.
- `sim/zorza_sim/feed/line.py`: Δp Darcy–Weisbach dla ID 10,2 mm, Kv zaworu ≥2 wg IEC 60534, filtr 100 µm, przewężenie SAE-6 jako opór lokalny; **raport marginesu p_statyczne − p_sat w każdym punkcie linii**.
- `sim/tests/test_line.py`: dla mdot=0,28 kg/s cieczy N2O — prędkość w rurze, Re (lepkość z własnej korelacji), Δp per element zgodne z rachunkiem ręcznym (wartości referencyjne wpisane do testu z arkusza sesji); wariant metryczny 12×1 liczony tą samą funkcją.

**Dzień 3–5 — wtryskiwacz.**
- `sim/zorza_sim/feed/injector.py`: modele SPI i Dyer (NHNE, parametr kappa; interfejs pod HEM zdefiniowany, implementacja HEM w Fazie 2); funkcja odwrotna `area_for_mdot(mdot, p_up, p_down, model, cd)`.
- `sim/tests/test_injector.py`:
  (a) pole 7×1,40 mm = 10,78 mm² z geometrii;
  (b) `area_for_mdot(0,28 kg/s, p_przed_wtryskiem → Pc=35 bar, Dyer, Cd 0,60–0,65)` zwraca 10,5–11,4 mm² — **odtworzenie dzisiejszej rekomendacji**; wejściem jest ciśnienie PRZED wtryskiwaczem (po stratach linii), nie ciśnienie zbiornika — czysty SPI 50,5→35 bar daje ~8,7–9,5 mm², dopiero korekta pola +15% daje przedział projektowy;
  (c) **kierunek fizyki Dyera:** `mdot_Dyer(A stałe) ≈ 0,85–0,88 × mdot_SPI` w punkcie pracy oraz `area_for_mdot(Dyer) ≈ 1,15 × area_for_mdot(SPI)` — Dyer OBNIŻA przepływ względem SPI, korekta +15% dotyczy POLA;
  (d → Faza 2) odtworzenie punktów z krzywych Dyer AIAA 2007-5702 w tolerancji artykułu, z punktem kontrolnym kierunku `mdot_HEM < mdot_Dyer < mdot_SPI`.

**Dzień 5 — raport i spięcie.**
- `sim/zorza_sim/report/xlsx.py` (wersja minimalna): arkusz „Parametry" + arkusz „Feed system" (p_zb, Δp linii, Δp wtrysku, mdot per model, pole otworów, margines do flashowania) + wiersz rekomendacji 7×1,40 mm.
- CLI: `python -m zorza_sim feed-report params/zorza-mk1.yaml` → XLSX + podsumowanie MD.
- Test determinizmu raportu (dwa przebiegi → identyczna treść; porównanie po ponownym odczycie openpyxl albo stała data w metadanych zip).

**DoD Fazy 1:** testy (a)–(c) zielone w GitHub Actions (kod wyjścia czytany wprost, bez pipe do `tail`); moduł odtwarza komplet dzisiejszych liczb: ~50,6 bar → 35 bar, 0,28 kg/s, ID 10,2 mm, pole 10,5–11,4 mm², 7×1,40 mm; `verify/crosschecks/` zawiera pierwsze trzy pliki (p_sat, lepkość, pole wtryskiwacza); `verify/assumptions.yaml` założony z wpisami o Cd przed zimnym przepływem, współczynnikach regresji (z pokryciem zakresu Gox) i erozji gardzieli.

---

## 8. Ryzyka i decyzje otwarte

**R1 — Zbiornik po odmowie SpaceForest (decyzja właściciela, blokuje Fazę 3 dla CAD zbiornika, nie blokuje Faz 1–2).** Warianty:
(a) **kompozyt (COPV) u innego wykonawcy** — najlżejszy, ale najdłuższy termin, wymaga znalezienia wykonawcy z doświadczeniem N2O i dokumentacją prób;
(b) **aluminium typ 1 (monolityczny, toczony/spawany)** — najprostsza certyfikacja (atest stopu + próba hydro jak dla komory), kara masy do policzenia w `mass/budget.py`;
(c) **zbiornik jako element nośny korpusu** (sugestia SpaceForest) — oszczędność masy i krótszy zbiornik, ale sprzęga projekt ciśnieniowy ze strukturalnym i zmienia moduł aeroelastyczny (sztywność odcinka zbiornikowego wchodzi do modelu zginania).
Plan: system liczy wszystkie trzy warianty z jednego przełącznika w `params/` (macierz: masa, ΔCG, sztywność giętna, koszt, termin, wymagana próba); decyzja na danych po Fazie 4. Parametry MEOP 85 bar / burst 170 bar (SF 2,0), porty SAE-6 **oraz obowiązkowy relief device i limit temperatury na stanowisku (sekcja 5.2)** obowiązują dla każdego wariantu; uwaga SpaceForest o trudniejszym osprzęcie SAE-6 vs BSP odnotowana w rejestrze założeń.

**R2 — Wybór O/F 4–5.** Deklarowane 6,0 odrzucone (stechiometria ~9,4, maks. Isp przy ~7–8, ale SpaceForest zaleca 4–5 dla mniejszej erozji dyszy i obciążeń cieplnych — krytyczne przy zamrożonej dyszy Dt=13 mm; stąd też pomiar gardzieli przed/po każdej próbie w sekcji 5.5). Faza 2 wykonuje sweep CEA O/F 3,5–6,5 przy Pc=35 bar i wskazuje punkt w przedziale 4–5 maksymalizujący impuls całkowity przy spełnionych asercjach termicznych. **Konsekwencje masowe wyznacza `mass/propellant_budget.py` — przy O/F 4–5 i obecnym ziarnie kierunek korekty to MNIEJSZE tankowanie albo dłuższe ziarno; zwiększanie napełnienia (2,4→2,6 kg) pogarsza asercję „utleniacz nie przeżywa paliwa" i zostało z planu usunięte.**

**R3 — Współczynniki regresji parafiny (największa niepewność bezpieczeństwa).** Obwiednia czasu palenia 6–11 s wobec podawania N2O przy 2,4 kg (8,6–9,3 s) oznacza, że **utleniacz przeżywa paliwo już w nominale przy O/F 4–5** (paliwo 0,415 kg wypala się w 5,9–7,4 s), nie tylko w złym rogu obwiedni. Mitygacje: `mass/propellant_budget.py` jako węzeł DAG przed asercjami (trójwybór: tankowanie / geometria ziarna / zamknięcie zaworu na detekcję wypalenia), asercja obwiedni najgorszego przypadku (sekcja 5.2), zawór główny aktywnie zamykalny w locie z dowodem aktuacji, weryfikacja a, n z min. 2 publikacji **o zakresie Gox obejmującym zakres misji ~150–490 kg/(m²·s)** przed Fazą 2 (Gox₀ ≈ 489 kg/(m²·s) jest przy górnej granicy zakresów źródłowych Karabeyoglu i blisko limitu zalewania — wpis w assumptions.yaml), raport wrażliwości na średnicę portu początkowego (ID 27 vs 30 mm), rozstrzygnięcie próbą statyczną (Faza 6).

**R4 — Źródło parafiny.** Gatunek (temperatura topnienia, rozkład długości łańcuchów), ewentualne domieszki (sadza przeciw promieniowaniu w głąb ziarna, dodatki mechaniczne) zmieniają gęstość 0,90 g/cm³ i współczynniki regresji. Decyzja zakupowa przed odlaniem ziarna do próby statycznej; pozycja w `bom/3000-propulsion.yaml` z polem `spec` i dostawcą.

**R5 — Rozbieżność prognoz ciągu 670 N vs ~490 N (SpaceForest).** Do rozstrzygnięcia raportem wrażliwości (Faza 2) i próbą statyczną. Komunikat do zespołu: 1500 N jest nieosiągalne z zamrożoną dyszą — cel 600–1500 N realizowany od dołu.

**R6 — L/D 42,5.** Ryzyko giętności i precesji (duże kąty natarcia → złamanie) zaadresowane dedykowanym modułem w Fazie 4; jeśli kryteria nie przejdą, opcje: skrócenie kadłuba, usztywnienie (wariant zbiornik-korpus z R1 pomaga), dłuższa wyrzutnia, ograniczenie okna wiatrowego startu.

**R7 — Licencja nowego repo.** Decyzja przed pierwszym commitem: jeśli portowany będzie kod Quivera (np. `render.py`, `simplify_step.py`) — CERN-OHL-S-2.0 dla całości; jeśli tylko wzorce i schematy (rekomendowane) — dowolność, np. kod Apache-2.0 + dokumentacja CC-BY-SA + pliki sprzętowe CERN-OHL-S-2.0. Kod PartMode w żadnym wariancie nie trafia do repo (AGPL-3.0).

**R8 — Atest stopu komory i CFRP kadłuba.** Bez atestu 6061-T6 wartości SF w `verify/` są warunkowe; laminat 2 mm/8 warstw wymaga potwierdzenia sztywności do modułu aeroelastycznego; materiał i grubość stateczników (wymagane do flutteru) do uzupełnienia w `params/` — wpisy w rejestrze założeń z terminem zamknięcia przed Fazą 4.

---

## 9. Tor WWW (landing) — konsolidacja z sesją Grok (2026-08-08)

Źródła: `docs/AUDIT_LANDING_ZORZA_2026-08-08.md` (audyt Groka, ocena wyjściowa ~3,5/10: main JS 1,45 MB, SEO bliskie zeru, słabe CTA, braki RODO i dostępności) oraz `docs/HANDOFF_LANDING_CLAUDE_2026-08-08.md`. Tor WWW biegnie równolegle do faz inżynierskich i NIE blokuje ścieżki krytycznej wtryskiwacz→zimny przepływ→próba statyczna.

**Zrobione (PR #4, dwa commity: sesja Grok + kontynuacja):** meta/OG/JSON-LD + robots + sitemap; leniwe trasy; strony /privacy i /terms; podwójne CTA i lepki przycisk Dołącz; sekcja Projects; Technology bez twardego `#050a10` z panelem liquid glass wzorem TeamTeaser; Partners bez czarnej belki; TeamTeaser przed Partners; obowiązkowy checkbox RODO w formularzu z linkiem do polityki; sync `html[lang]` z przełącznikiem języka; usunięte martwe `firebase.js`; naprawiony `deploy.sh`; deduplikacja `events` w słownikach; techniczne tło `/simulation`.

**Reguły wizualne (feedback usera, obowiązują):** tło Home = `AuroraBackground` WebGL (nie CSS); zero twardych czarnych cięć między sekcjami; wzorzec dobrego panelu = glass TeamTeaser; `/simulation` = szaro-czarne techniczne tło z siatką.

**Backlog toru WWW (priorytetowo):**
1. Wydajność: three.js poza ścieżką krytyczną landingu (`manualChunks`/dynamiczny import scen 3D), pomiar Core Web Vitals po zmianach (progi „Good" p75 z audytu §2.1).
2. SEO: prerender 4–5 tras marketingowych (audyt §4.3.4); tytuły dynamiczne przez `usePageMeta` na wszystkich stronach.
3. CRO: KPI z audytu §5.3, audio wyłącznie opt-in, przegląd lejka /register.
4. Dostępność: checklist WCAG 2.2 AA z audytu §2.4 (fokus, kontrasty, `prefers-reduced-motion` wszędzie).
5. Sekcja Misja (plan §6.2) — po Fazie 5a toru inżynierskiego. **RocketExplorer (§6.3) przeniesiony do aplikacji desktopowej** (sekcja 10, faza 7); na landingu zostaje ewentualna wersja poglądowa, bez edycji.

**Granica torów (rewizja H).** Landing i aplikacja dzielą JEDEN silnik i JEDEN plik parametrów, ale nic więcej: osobne buildy (`vite.config.js` ↔ `vite.desktop.config.js`), osobne punkty wejścia, osobne cykle wydawnicze. Zmiana w landingu nie może zepsuć aplikacji dla inżynierów i odwrotnie.

---

## 10. Aplikacja desktopowa (decyzja D-010)

### 10.1 Dlaczego program, a nie zakładka

Zakładka `/simulation` pokazuje **wynik**, ale niczego nie pozwala policzyć: przeglądarka nie ma dostępu do CoolProp, CEA ani CadQuery, a plik `dashboard.json` powstaje wcześniej, na czyimś komputerze, poleceniem `make`. Inżynier, który chce sprawdzić „a co, jeśli ziarno będzie o 30 mm dłuższe", musiał zainstalować Pythona, sklonować repo i nauczyć się `make` — czyli w praktyce poprosić kogoś innego. Aplikacja desktopowa usuwa ten próg: **silnik jedzie razem z programem**.

### 10.2 Budowa

```
┌───────────── okno (Electron) ─────────────┐
│  interfejs (React, build dist-desktop)    │   NIC nie liczy
│      │  HTTP na 127.0.0.1                 │
│  ┌───▼──────────────────────────────────┐ │
│  │ silnik (Python, spakowany binarnie)  │ │   liczy WSZYSTKO
│  │ CoolProp · CEA · CadQuery · zorza_sim│ │
│  └──────────────────────────────────────┘ │
└───────────────────────────────────────────┘
```

Powłoka startuje silnik na **wolnym porcie pętli zwrotnej**, czeka na `/api/health` i dopiero wtedy otwiera okno — kolejność jest istotna, bo interfejs pytany o adres silnika przed jego startem uznałby, że silnika nie ma. Adres wędruje przez `additionalArguments` → `preload`, więc jest ustawiony, zanim wykona się pierwszy skrypt strony. Gdy silnik nie wstanie, okno pokazuje **powód i ostatnie 20 linii jego wyjścia**, a nie biały ekran.

Zasada projektu obowiązuje bez zmian: **interfejs niczego nie liczy**. Każda liczba w oknie pochodzi z silnika.

### 10.3 Statusy parametrów — co wolno zmieniać

Każda z 80 wielkości w `params/zorza-mk1.yaml` ma jawny status w `params/status.yaml`:

| Status | Znaczenie | Edycja |
|---|---|---|
| `FROZEN` | sprzęt wykonany lub kupiony (dysza, rura komory, płatowiec) | **nie** |
| `DERIVED` | wielkość pochodna, liczy ją silnik (p_sat od T, masa ziarna od geometrii) | **nie** |
| `CONFIRMED` | potwierdzona decyzją projektową lub obliczeniem | tak |
| `PROPOSED` | propozycja, decyzja otwarta | tak |
| `ASSUMED` | założenie robocze do zastąpienia danymi | tak |
| `TBD` | do ustalenia, wartość jest placeholderem | tak |
| `UNKNOWN` | jawnie nieznana, do zmierzenia (a, n regresji) | tak |
| `INFO` | metadana, nie wielkość inżynierska | tak |

Stan wyjściowy: **63 edytowalne, 17 zablokowanych** (9 `FROZEN` + 8 `DERIVED`).

Reguły, których pilnuje silnik — nie interfejs, bo blokada w interfejsie to wygoda, a nie zabezpieczenie:
- nadpisanie `FROZEN` albo `DERIVED` → odmowa (HTTP 409) z podaniem powodu;
- zmiana wymiaru (np. `1.54 bar` w miejsce masy) → odmowa (400);
- wielkość podana bez jednostki → odmowa (konwencja twarda nr 3 planu);
- **zmiana statusu wymaga uzasadnienia**, a odmrożenie `FROZEN` — dodatkowo jawnej zgody (`unfreeze`), bo dotyczy sprzętu, który fizycznie istnieje; każda zmiana zostawia wpis w `params/status-history.yaml`;
- **nowy parametr bez wpisu statusu = czerwony test** (`test_kazdy_parametr_ma_status`) — zapadka na klasę, nie lista znalezisk.

Wpisane wartości trafiają do `params/overrides.yaml` — warstwy NAD źródłem prawdy, które zostaje nietknięte. Interfejs pokazuje przy zmienionej wielkości również wartość bazową i pozwala cofnąć jednym kliknięciem.

### 10.4 Przycisk „rysunki CAD"

Jedno kliknięcie generuje dla każdej pozycji BOM mającej model CAD-as-code: **STEP AP214** (model do dowolnego CAD), **STL** (podgląd/druk) i **DXF** (przekrój do rysunku warsztatowego), a do tego `manifest.json` z sumą SHA-256 każdego pliku i wartościami parametrów, z których geometria powstała. Po eksporcie aplikacja otwiera katalog w menedżerze plików.

Pozycje BOM **bez modelu są wypisane wprost** („bez modelu: 1100 Nose cone, 1200 Kadłub CFRP, …") — cichy brak pliku wyglądałby jak komplet. Stan na 2026-08-09: 3 części z modelem (płyta wtryskiwacza 3220, rura komory 3510, dysza 3610), 20 pozycji BOM jeszcze bez.

### 10.5 Wydania dla inżynierów

Binarki Windows **nie dają się zbudować na macOS** — PyInstaller pakuje interpreter tego systemu, na którym działa. Dlatego każdy system buduje się na swoim runnerze (`.github/workflows/desktop.yml`), a paczki lądują w GitHub Releases:

- **Windows** — instalator `.exe` (NSIS) oraz wersja przenośna,
- **macOS** — `.dmg` (bez podpisu: pierwsze uruchomienie prawym przyciskiem → Otwórz),
- **Linux** — AppImage.

W potoku jest bramka, która **uruchamia spakowany silnik i pyta go o `/api/health`** przed spakowaniem aplikacji — inaczej „zbudowało się" znaczyłoby tylko tyle, że PyInstaller nie zgłosił błędu.

### 10.6 Co dochodzi w kolejnych fazach

| Faza | Co pojawia się w aplikacji |
|---|---|
| 3 (reszta) | pełny Bartz, budżet mas z BOM, test trójstronnej spójności CAD↔BOM↔SIM, CAD płatowca i odzysku → więcej pozycji z modelem w eksporcie |
| 4 | trajektoria 6DoF i moduł aeroelastyczny: wykres lotu, apogeum z niepewnością, kryteria flutteru i precesji jako panel z werdyktem |
| 5a | „przycisk" release per etap (`injector`, `chamber`, `grain`) — pełny pakiet inżynierski, nie same modele |
| 6 | wczytanie logów z próby statycznej i kalibracja a, n, Cd, c\* wprost z aplikacji |
| 7 | RocketExplorer: klikalny schemat 3D, z części wprost do jej rysunków i pozycji BOM |

### 10.7 Moduły po domknięciu systemu symulacyjnego

Aplikacja desktopowa jest docelowo **całym narzędziem koła**, nie tylko symulatorem. Po zamknięciu faz 3–7 przenosimy do niej kolejne moduły — w tej kolejności i **nie wcześniej**:

1. **Observatory** — dziś `/observatory` na stronie (SpaceViewer, three.js, śledzenie orbitalne). W aplikacji zyskuje to, czego przeglądarka mu nie da: pracę bez sieci, ciężkie sceny bez limitu pamięci karty i wspólny z symulacjami stan projektu.
2. **Academy** — dziś `/academy`. W aplikacji staje się materiałem szkoleniowym powiązanym wprost z modelem: ćwiczenie może otworzyć konkretny parametr, pokazać jego status i konsekwencję zmiany.

Strona pozostaje **wyłącznie landingiem** — wizytówką koła. Przeniesienie modułu oznacza usunięcie jego trasy ze strony, nie utrzymywanie dwóch kopii; jedynym wyjątkiem jest publiczna, tylko-do-odczytu witryna `/simulation`, która pokazuje wygenerowany stan projektu osobom z zewnątrz.

Powód kolejności: dopóki system symulacyjny nie jest domknięty, każdy nowy moduł w aplikacji powiększa powierzchnię, którą trzeba utrzymać w dwóch buildach naraz — a ścieżka krytyczna projektu (wtryskiwacz → zimny przepływ → próba statyczna) nie ma z Observatory ani Academy nic wspólnego.

---

## Zapis audytu

Poprawki naniesione po audycie inżynierskim (AI) i audycie wykonalności (AW), wersja 2026-08-08-A → B:

**Blokujące:**
1. (AI-1) Odwrócona fizyka korekty Dyera: test Fazy 1 (c) przepisany na `mdot_Dyer ≈ 0,85–0,88 × mdot_SPI` i `area(Dyer) ≈ 1,15 × area(SPI)`; parametr przemianowany na `dyer_area_correction` z komentarzem „mnożnik POLA"; punkt kontrolny kierunku `mdot_HEM < mdot_Dyer < mdot_SPI` dodany do testu (d).
2. (AI-2) Nominalna konfiguracja łamała asercję „utleniacz nie przeżywa paliwa": dodany moduł `mass/propellant_budget.py` jako węzeł DAG przed asercjami, jawny trójwybór (mniejsze tankowanie ~1,7–1,9 kg / dłuższe ziarno / zamknięcie zaworu na detekcję wypalenia); z R2 usunięty kierunek korekty 2,4→2,6 kg.
3. (AI-3 = AW-1) CoolProp nie ma lepkości N2O: `props/n2o.py` używa CoolProp tylko do EOS, lepkość z własnej korelacji ESDU 91022/RocketProps z testami tabelarycznymi; wpis w validity.md; ujęte w dniu 1–2 Fazy 1.
4. (AI-4) Próba statyczna czekała na moduły lotu: release rozdzielony na ścieżkę napędową 5a (po Fazie 3) i lotną 5b (po Fazie 4); Faza 6 zależy od 3+5a; Faza 4 biegnie równolegle.
5. (AW-2) Asercja ziarna blokowała każdy release: asercje zakresowane per etap; asercje spoza zakresu → `open_risks` w manifeście z potwierdzeniem właściciela; `grain` i `full-vehicle` twardo zablokowane do weryfikacji a, n.
6. (AW-3) PartMode w CI release'u: rysunki kontrolne są zatwierdzonymi WEJŚCIAMI commitowanymi w `cad/drawings/` z parą hashy STEP↔PDF; release pakuje i failuje przy rozjeździe hasha; fallback rzuty CadQuery „nie do produkcji".

**Ważne:**
7. (AI-i1) Cykl zbiornik↔komora zamknięty w węźle `ballistics/engine_transient.py` (ODE, punkt stały per krok); DAG i opis w 2.2 poprawione.
8. (AI-i2) Nagrzewanie zbiornika na stanowisku: crosscheck izochory (552 kg/m³ > gęstość krytyczna; MEOP ~42°C), obowiązkowy relief device w BOM, twardy `max_pad_temperature` + asercja `p_izochora(T_max_pad) < MEOP`.
9. (AI-i3 = AW-6) Asercja SM przedefiniowana: 1,8–2,1 kalibra przy zejściu z szyny (cel), podłoga 1,5 / sufit 3,5 w locie napędzanym, po wypaleniu monitoring.
10. (AI-i4) Erozja gardzieli: materiał dyszy i `throat_erosion_rate` w params, wpis w assumptions, pomiar Dt przed/po próbie w 5.5, opcjonalne dDt/dt w balistyce.
11. (AI-i5) Niezależność toru bezpieczeństwa: `verify/tests/` + `verify.yml` bez importu `zorza_sim`, porównanie po JSON; flaga zaworu → ścieżka do dowodu aktuacji; ważenie fizyczne CG/masy jako wymóg bramki release full-vehicle.
12. (AI-i6) Linia jednofazowa na cieczy nasyconej: check marginesu p_statyczne−p_sat w `feed/line.py`, wpis w validity.md; asercja stabilności `Δp_inj/Pc ≥ 0,15–0,20` przez cały czas palenia.
13. (AI-i7) Zakres Gox: wymóg pokrycia ~150–490 kg/(m²·s) przez publikacje a, n; wpis „flooding limit" w assumptions; raport wrażliwości na średnicę portu w Fazie 2.
14. (AW-4) Faza 1 odchudzona: HEM i reprodukcja krzywych Dyera przeniesione do Fazy 2; Faza 1 kończy się testami (a)–(c).
15. (AW-5) Backend CEA wymienny: najpierw oficjalny pakiet NASA `cea` (PyPI), rocketcea jako fallback; gfortran w sim.yml, wersje w constraints.txt.
16. (AW-7) Transport zdarzeń PROMPTER: `events.jsonl` walidowany JSON Schema; adapter po stronie PROMPTER-a woła `emitRunEvent` (poza repo).
17. (AW-8) Źródło kroków montażu: `bom/assembly.yaml` jako wejście generatora pola `assembly[]` w bom.json; docs/Manufacturing generowane z niego.

**Drobne (naniesione wybiórczo):** cytat Karabeyoglu 2004 poprawiony na Journal of Propulsion and Power vol. 20; test (b) doprecyzowany — wejściem ciśnienie PRZED wtryskiwaczem po stratach linii; `pressure_initial` zamienione na `pressure_reference` (pochodna od T, wartość odniesienia ~50,6 bar, tolerancja ±2% z udokumentowanym EOS); ścieżka wzorca `src/tools/simplify_step.py` poprawiona; determinizm XLSX przez ponowny odczyt/stałą datę; pakiety release jako assety GitHub Releases zamiast git-lfs; fallback RocketPy GenericMotor w validity.md; uwagi o DXF z przekrojów 2D i schemacie AP214 w export.py; `quantity string` w JSON Schema; materiał/grubość stateczników w params (wymóg flutteru); model poziomu cieczy dla CG(t) w mass/budget; notka o braku krawędzi recovery→structures; `thrust_predicted` przeniesione do sekcji oczekiwań (nie wejście DAG); zapis, że `public/data/` w repo landingu to nowy katalog.