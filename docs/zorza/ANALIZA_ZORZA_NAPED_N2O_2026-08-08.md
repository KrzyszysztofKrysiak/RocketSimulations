# ZORZA — analiza układu napędowego, zasilania N2O i planu projektu (WERSJA OSTATECZNA)

Data: 2026-08-08. Raport scala siedem analiz tematycznych (balistyka wewnętrzna, zbiornik i termofizyka N2O, linia utleniacza, butla i napełnianie, zawody, odzysk, ziarno parafinowe) po dwóch niezależnych przebiegach weryfikacyjnych (fizyka: ~95% liczb krytycznych odtworzone niezależnie w granicach 1–2%; fakty: 13/14 twierdzeń kluczowych potwierdzone źródłowo, cytaty dosłowne z regulaminów) **oraz analizę odpowiedzi SpaceForest z 23.06.2026** (odmowa wykonania zbiornika + sześć uwag technicznych — werdykty wplecione do właściwych sekcji, tablica zbiorcza w sekcji 2a). Twierdzenia obalone przez weryfikatorów zostały w tym raporcie poprawione. Właściwości N2O: równanie stanu Lemmon–Span 2006 (CoolProp 8.0, zgodność z NIST Webbook do 0,01 bar). Skrypty obliczeniowe z pełnymi podstawieniami znajdują się w scratchpadzie (`zorza_balistyka.py`, `zorza_fix.py`, `n2o_calc.py`, `n2o_fill_calc.py`, `verify_adversarial.py`, `zorza_spaceforest.py`).

---

## 1. Streszczenie zarządcze

**Trzy pytania rozstrzygnięte wprost:**

1. **Czy O/F = 6,0 to stechiometria dla maksymalnego Isp? NIE — twierdzenie jest podwójnie błędne.** Stechiometria parafina/N2O to O/F = 9,41–9,47 (dla jednostki CH2: O/F = 3·44,013/14,027 = 9,41). Optimum Isp wg literatury leży przy O/F 6,3–8,5 (PROPEP: maks. Isp przy O/F = 6,34; NASA-CEA: ~8,5 — cytaty dosłowne z arXiv 2302.06725, przy czym paper wskazuje, że CEA jest wiarygodniejsze). Sam punkt O/F = 6 byłby akceptowalny projektowo, ale — co gorsze — **obecna geometria ziarna go nie realizuje**: z praw regresji port ID 27 mm daje rzeczywiste O/F ≈ 3,4–4,0, głęboko po stronie bogatej w paliwo. **SpaceForest niezależnie zaleca O/F 4–5 (erozja dyszy, obciążenia cieplne) — trzy niezależne argumenty zbiegają się w punkcie projektowym O/F 4,0–4,5 przy porcie ID 30–32 mm** (szczegóły w sekcji 3).
2. **Czy cel 1500 N jest realny z tą dyszą i samoprężnym N2O? NIE — fizycznie nieosiągalny.** F = 1500 N wymaga Pc = 71,2–74,9 bar (F = Cf·Pc·At; At = π/4·13² = 132,7 mm²), czyli więcej niż ciśnienie par N2O nawet w punkcie krytycznym (72,45 bar przy 36,37 °C). 1000 N wymaga Pc ≈ 48,7–51 bar ≈ całe ciśnienie zbiornika przy 20 °C (50,5 bar) — zerowy spadek na wtryskiwaczu, niestabilność. **Realne okno z zamrożoną dyszą i vapak: ~600–800 N na starcie, profil malejący (blowdown).** Prognoza SpaceForest „~50 kg ciągu" (490 N) to ta sama klasa silnika przy konserwatywniejszym założeniu zasilania (Pc 25–28 bar) — rozbieżność zrekonsyliowana w sekcji 3; obie prognozy wykluczają 1500 N.
3. **Czy ziarno/zbiornik/dysza są wzajemnie spójne? NIE.** Pancerz ziarna (web = (55−27)/2 = 14 mm) wypala się w 5,8–6,6 s przy 600 N, a 2,5 kg N2O płynie 10,1 s — **0,87–1,06 kg N2O (35–42%) zostaje bez paliwa**. Zapas 2,4–2,6 kg wynika z deklarowanego O/F = 6, którego geometria nie realizuje. Do tego masa ziarna z geometrii to 406 g, nie 415 g (−2,2%).

**Czerwone flagi najwyższej wagi (poza powyższymi):**

- **NOWY FAKT — SpaceForest ODMÓWIŁ wykonania zbiornika (odpowiedź z 23.06.2026).** To zrywa dotychczasową ścieżkę krytyczną projektu (zbiornik blokuje linię, próbę statyczną i zawody). Wszystkie skorygowane wymagania (burst 3×MEOP dla kompozytu, dolny port SAE-8, płytka bezpieczeństwa, proof 127,5 bar z protokołem, tolerancja OD, manifold górny) **kierowane są odtąd do przyszłego wykonawcy i do architektury, nie do SpaceForest**. Ścieżki alternatywne w sekcji 6: rekomendowany **aluminiowy zbiornik-korpus 6061-T6 OD64×2,0** (wykonawca = zakład CNC, zero zależności od jednego dostawcy), równolegle zapytania o custom COPV (Techplast/SAFER, Łukasiewicz-ILOT — szansa oceniana jako niska).
- **BLOKER ZAWODÓW (dotyczy każdego przyszłego wykonawcy kompozytu):** zbiornik kompozytowy typu 3 (COPV) z burst 170 bar (SF 2,0) **nie spełnia** EuRoC ani IREC — oba regulaminy żądają dla kompozytów burst ≥ 3×MEOP = 255 bar (EuRoC-LV-RQT-0620; IREC DTEG 6.17.5.1, potwierdzone dosłownie z PDF). SF 2,0 dotyczy tylko zbiorników w całości metalowych (2×MEOP = 170 bar, IREC 6.17.4.1). **Wariant Al zbiornik-korpus OD64×2,0 daje burst 200 bar (SF 2,35) i kasuje bloker w całości.** Wymóg 255 bar obowiązuje kompozyt niezależnie od funkcji strukturalnej — kompozytowy zbiornik-korpus NIE ucieka od 255 bar.
- **Zero miejsca na odzysk:** zbiornik 1900 mm + silnik 500 mm = 2400 mm = cała sekcja cylindryczna. System odzysku wymaga ~550–700 mm. **Wariant zbiornik-korpus (sugestia SpaceForest, potwierdzona i skwantyfikowana) skraca sekcję zbiornika o 228 mm — kadłub trzeba wydłużyć już tylko o ~350–400 mm (L_tot ≈ 2,9 m, L/D ≈ 45) zamiast ~600 mm (L/D ≈ 52).**
- **Zero luzu montażowego:** zbiornik OD 60 mm w kadłub ID 60 mm nie wejdzie z tolerancjami. **Problem znika całkowicie w wariancie zbiornik-korpus** (zbiornik JEST korpusem).
- **Granice termiczne zbiornika:** przy 2,6 kg zbiornik jest hydraulicznie pełny już przy 34,8 °C, MEOP 85 bar osiąga izochorycznie przy 40,9 °C — nasłonecznienie na wyrzutni wystarczy. Limit napełnienia: 2,45 kg (10% ullage przy 35 °C), rekomendacja operacyjna 2,4 kg + limit temperatury. **Rada SpaceForest „można napełnić 2,7–2,8 kg" ODRZUCONA dla polskiego lata** — bezpieczna wyłącznie przy twardej gwarancji T ≤ 30 °C; rozstrzygnięcie liczbowe w sekcji 6.
- **Sprzężenie roll-pitch przy L/D 42,5 (uwaga SpaceForest POTWIERDZONA):** rezonans rolki z częstością pochylania wypada już przy 32–77 obr/min — rolkę takiej wielkości wywoła niewspółosiowość stateczników 0,1–0,2°. Identyczny mechanizm (inertial roll coupling) złamał Stratos III (TU Delft, 2018) w 20. sekundzie lotu. Pełna analiza liczbowa (sztywność giętna, precesja, flutter) w **nowej sekcji 9**.
- **Budżet masy startowej to warunek celu >5 km:** przy m0 = 10 kg (prognoza SpaceForest, spójna z naszym bilansem po dodaniu odzysku) apogeum wynosi tylko 4,1–4,7 km; dopiero m0 ≈ 9 kg daje 5,1–5,5 km. Wariant zbiornik-korpus (−0,5…−0,9 kg) przestaje być opcją, a staje się warunkiem celu. Do tego blowdown bez doładowania ryzykuje niezaliczenie TWR ≥ 5:1 na IREC (liczonego ze ŚREDNIEGO ciągu: profil 490→350 N daje 4,3 przy 10 kg) i twardego wymogu EuRoC ≥30 m/s z szyny (490 N/10 kg: 28,7 m/s nawet na szynie 12 m) — liczby w sekcji 3.
- **Bezpieczeństwo N2O (nadrzędne):** rozkład egzotermiczny (1,86 MJ/kg; 2,6 kg ≈ 1 kg TNT), sprężanie adiabatyczne pary 1→50 bar daje 421 °C (T2 = 293,15·50^((k−1)/k), k = 1,283), pułapka hydrauliczna uwięzionej cieczy ~4,05 bar/K, ogon utleniaczowy przez rozgrzaną komorę po wypaleniu paliwa może katalizować rozkład. Armatura w czystości tlenowej — obowiązkowo.
- **Koncepcja „czysta ciecz do kryzy" przy zbiorniku samoprężnym jest fizycznie nieosiągalna:** ciecz nasycona (NPSP = 0), spadek 1,07 bar daje już ~7% objętości pary w przewodzie. Rekomendacja: **doładowanie He do 65 bar** (wtedy „65 bar nominalne" ze specyfikacji nabiera sensu, a płaski profil ciągu podnosi średni ciąg — argument TWR) albo świadomy blowdown z wtryskiwaczem liczonym modelem Dyer/NHNE.
- **W oknie 13 miesięcy jedyne pełne zawody lotne to IREC 2027 (USA);** EuRoC 2026 zamknięty (rejestracja upłynęła 20.05.2026), EuRoC 2027 ~5 tygodni za oknem. Ścieżka realna: Race 2 Space 2027 (test statyczny, UK) + LRE Drawsko (lot >5 km, PL) + Meteora (lot niski).

Cel apogeum >5 km jest osiągalny **warunkowo — dźwignią jest masa startowa**: w wariancie realistycznym (obecny, niespójny bilans propelantów, It ≈ 4100 Ns) apogeum ≈ 5,4 km bez marginesu przy masie ~9 kg, ale tylko 4,1–4,7 km przy 10 kg; po naprawie bilansu i przy pełnym wykorzystaniu ~2,9 kg propelantów It = 5570–6150 Ns (klasa M) i apogeum 8–10 km. Sceptycyzm SpaceForest („silnik ma za mały ciąg do tej konstrukcji") jest bliższy prawdy niż optymistyczny wariant wcześniejszych analiz — odpowiedzią jest jednoczesna redukcja masy (zbiornik-korpus) i doładowanie He.

---

## 2. Weryfikacja liczb z maila do SpaceForest

**Kontekst po odpowiedzi z 23.06.2026:** SpaceForest odmówił wykonania zbiornika. Tabela weryfikacyjna pozostaje w mocy jako specyfikacja odniesienia — **adresatem wszystkich skorygowanych wymagań jest przyszły wykonawca (Techplast/SAFER, Łukasiewicz-ILOT, zakład CNC przy wariancie Al) albo własna architektura projektu.**

| Parametr | Wartość z maila | Werdykt | Uzasadnienie |
|---|---|---|---|
| OD 60 mm, L max 1900 mm, V ≈ 4,35 l | jw. | **potwierdzone geometrycznie / NIESPÓJNE z płatowcem** | Objętość spójna z wymiarami; ale zbiornik OD 60 w kadłub ID 60 = zerowy luz montażowy — z tolerancjami i owinięciem nie wejdzie. **Rozwiązanie systemowe: wariant zbiornik-korpus OD64 (sekcja 6.1c) — problem luzu znika.** W każdym innym wariancie doprecyzować OD max z tolerancją u przyszłego wykonawcy. |
| Masa N2O 2,4–2,6 kg | 2,4–2,6 kg | **do korekty** | Przy 2,6 kg zbiornik hydraulicznie pełny przy T_full = 34,8 °C (ρ_l(T_full) = m/V = 2,6/0,00435 = 597,7 kg/m³); dalej ciśnienie rośnie izochorycznie 2,1–2,4 bar/K i osiąga MEOP przy 40,9 °C. Maks. bezpieczna masa: m = 0,9·V·ρ_l(35 °C) + 0,1·V·ρ_v(35 °C) = 0,9·4,35·0,5895 + 0,1·4,35·0,3207 = **2,45 kg** (10% ullage przy 35 °C). Rekomendacja: 2,4 kg. Sugestia SpaceForest 2,7–2,8 kg — rozstrzygnięta odmownie w sekcji 6. |
| Ciśnienie robocze nominalne 65 bar | 65 bar | **niespójne** | 65 bar = prężność par N2O przy **31,4 °C** (odwrócenie krzywej nasycenia Lemmon–Span). W polskim klimacie (10–25 °C) samoprężnie 40,0–56,5 bar. Spec ma sens tylko z doładowaniem gazem obojętnym — decyzja architektoniczna do podjęcia teraz. |
| MEOP 85 bar | 85 bar | **potwierdzone warunkowo** | Prężność par nigdy nie osiągnie 85 bar (krzywa kończy się na 72,45 bar). MEOP 85 bar osiągane izochorycznie przy 40,9–42,2 °C (2,6/2,4 kg) — sensowna obwiednia „gorąca wyrzutnia", ale TYLKO z płytką bezpieczeństwa/reliefem otwierającym się poniżej. |
| Burst 170 bar (SF 2,0) | 170 bar | **NIESPÓJNE dla kompozytu — bloker zawodów** | EuRoC-LV-RQT-0620 i IREC DTEG 6.17.5.1: kompozyt/COPV wymaga burst ≥ 3×MEOP = **255 bar** (deficyt 85 bar) — wymóg obowiązuje każdego przyszłego wykonawcę kompozytu, niezależnie od funkcji strukturalnej zbiornika. SF 2,0 dopuszczalne tylko dla zbiornika w całości metalowego (wtedy 170 bar wystarcza; ścianka Al 6061-T6 OD60: t = P·D/(2·Rm) = 170e5·0,060/(2·310e6) ≈ 1,65→1,7 mm, burst 181 bar, płaszcz ~1,9 kg z dennicami — pełne liczby w sekcji 6.1b). Do tego proof test 1,5×MEOP = **127,5 bar** na egzemplarzu LOTNYM przez ≥2× maks. czas pracy pod ciśnieniem, z protokołem — bez tego status „denied"; przy wariancie Al proof wykonuje zakład CNC lub zespół we własnym zakresie. |
| Porty SAE-6 (9/16-18 UNF ORB) na obu końcach | SAE-6 | **do korekty** | Dolny (wylotowy): przelot realnych złączek −6 to 4,8–7,5 mm; przy 0,3 kg/s cieczy v = 9,9–21,1 m/s, ciśnienie dynamiczne 0,39–1,75 bar — przy cieczy nasyconej (blowdown) oznacza odparowanie przed wtryskiwaczem. Wymagać **SAE-8** na dolnej dennicy od przyszłego wykonawcy. Górny −6 wystarczy, ale musi obsłużyć fill+vent+relief+płytkę+przetwornik — potrzebny blok rozdzielacza (manifold), nieujęty w specyfikacji. Dokładny przelot d3 portu (~7,5 mm wg tabel ISO 11926) — niepotwierdzony niezależnie; **przy zbiorniku toczonym w PL gwint i przelot portu to detal obróbki dobierany pod faktycznie kupowaną armaturę** (BSP vs SAE — rozstrzygnięcie w sekcji 4). |
| Urządzenia bezpieczeństwa | brak w specyfikacji | **do korekty — obowiązkowe** | EuRoC DTEG §4.2.1: płytka bezpieczeństwa na każdym zbiorniku SRAD, otwór ≥6 mm, zerwanie ≤1,25× nominalnego (zalecane 1,15–1,20× → 74,8–78 bar); IREC 6.17.3.1: relief obowiązkowy. Wymaganie wchodzi do specyfikacji dla przyszłego wykonawcy / projektu manifoldu. |

### 2a. Odpowiedź SpaceForest (23.06.2026) — tablica werdyktów

| Uwaga SpaceForest | Werdykt vs raport | Konsekwencja |
|---|---|---|
| (1) Odmowa wykonania zbiornika | NOWY FAKT — zrywa ścieżkę krytyczną z dotychczasowego kroku 1 planu | Ścieżki alternatywne w sekcji 6; rekomendacja: **aluminiowy zbiornik-korpus** |
| (2a) „można napełnić 2,7–2,8 kg" | **PRZECZYMY w polskim lecie** — bezpieczne tylko przy twardej gwarancji T ≤ 30 °C | Zostać przy 2,4–2,45 kg (sekcja 6); po naprawie bilansu propelantów (1,7–1,9 kg) spór bezprzedmiotowy |
| (2b) SAE trudniejsze niż BSP w PL | Częściowo potwierdzamy (rynek PL = hydraulika BSPP/metryczna) | Nie zmieniać standardu „na ślepo" — rozstrzygnięcie w sekcji 4 |
| (2c) zbiornik jako element korpusu | **POTWIERDZAMY i kwantyfikujemy**: −0,5…−0,95 kg, −228 mm, rozwiązuje zerowy luz | Najlepszy wariant: Al OD64×2,0 — usuwa też bloker burst 255 bar (sekcja 6.1c) |
| (2d) L/D 42,5 → precesja/złamanie | **POTWIERDZAMY** — mechanizm to sprzężenie roll-pitch (rezonans już przy 32–77 obr/min), precedens Stratos III | Nowa sekcja 9: skrócenie + kontrola zbieżności stateczników + żyroskop w telemetrii |
| (2e) O/F obniżyć do 4–5 | **ZBIEŻNE** — geometria portu ID 27 i tak daje 3,4–4,0; „deklarowane 6,0" nie istnieje fizycznie | Punkt projektowy O/F 4,0–4,5 przy porcie 30–32 mm godzi wszystko (sekcja 3) |
| (2f) ciąg ~50 kg, masa ~10 kg, długa wyrzutnia | **ZBIEŻNE/ROZSZERZAMY**: 490 N = konserwatywne minimum; przy 10 kg apogeum tylko 4,1–4,7 km i TWR przy granicy | Projektować 600–650 N start (He), redukować masę do ≤9 kg, szyna ≥9–12 m (sekcja 3) |

Źródła: https://euroc.pt/wp-content/uploads/2026/05/PTS_EDU_EuRoC_ST_001928_SRD_v1.1.pdf · https://euroc.pt/wp-content/uploads/2024/04/PTS_EDU_EuRoC_ST_000455_DTEG_v05.pdf · https://www.soundingrocket.org/uploads/9/0/6/4/9064598/2025-irec_dteg_v1.1.6_02-14-25.pdf · https://webbook.nist.gov (N2O, EOS Lemmon–Span 2006)

---

## 3. Punkt pracy silnika (dysza zamrożona Dt = 13 mm, ε = 6,05)

Dysza sama w sobie jest dobra: ε = (32/13)² = 6,06 jest niemal optymalne dla Pc 30–50 bar na poziomie morza (ε_opt 4,8–7,0; straty od nieoptymalnego rozprężenia <1%), brak separacji przepływu nawet przy Pc = 20 bar. Kąt zbieżny 26,6° (górna granica dobrych praktyk), rozbieżny 13,0° (klasyczny). Gardziel zalecana grafitowa. **Uwaga erozyjna (wzmacnia zalecenie SpaceForest):** przy Dt = 13 mm erozja +0,1 mm na promieniu to At +3,1% ((13,2/13)² = 1,031) i proporcjonalny spadek Pc — tak mała gardziel jest wyjątkowo wrażliwa, więc argument SpaceForest za niższym O/F (niższa temperatura komory, mniejszy udział składników utleniających H2O/CO2/OH/O2 przy gardzieli → wolniejsze zgazowanie grafitu) ma u nas podwójną wagę.

Kotwica osiągowa: c*_teor = Isp_teor·g0/Cf0 = 238·9,807/1,489 = 1567 m/s; c*_del = 0,90·1567 = **1411 m/s**; Isp_del(SL) ≈ 195–215 s. Wartości 238 s (teoria) i 303 s (próżnia, ε = 70) są w tej konfiguracji nieosiągalne.

**Rekomendowany punkt pracy:**

| Wielkość | Wartość | Podstawa |
|---|---|---|
| Ciśnienie komory Pc (start) | 30–33 bar | F = Cf·Pc·At: 600 N → Pc = 30,7 bar (Cf = 1,474); z η_Cf = 0,95: ~32 bar |
| Ciąg | **600–650 N start → ~400–450 N koniec** (profil blowdown, spadek ~40%); **490 N (SpaceForest) = dolna obwiednia wymiarująca wyrzutnię i TWR** | budżet ciśnień vapak: Pc_max(20 °C) = (50,6−2)/1,20 = 40,5 bar → F_max ≈ 780 N |
| mdot całkowity / utleniacza | 0,28–0,29 / 0,24–0,25 kg/s | mdot = Pc·At/c*_del = 31e5·132,7e-6/1411 ≈ 0,29 kg/s |
| Port ziarna | **powiększyć do ID 30–32 mm** (Gox₀ ≈ 310–350 kg/m²s) | Gox = mdot_ox/A_port; przy ID 30: 0,247/(π/4·0,03²) ≈ 349 kg/m²s |
| Zapas N2O | **1,7–1,9 kg** (zbilansowany) zamiast 2,4–2,6 kg | całkowanie dD/dt = 2r: web wypala się w ~6–7 s; N2O spalane z paliwem 1,44–1,63 kg |
| Czas palenia | ~6–7,5 s | jw. |
| Impuls całkowity | ~4100–4600 Ns (klasa M) | It = m_prop·Isp_del·g0 ≈ (1,7+0,38)·205·9,807 ≈ 4180 Ns |
| Rzeczywiste O/F | **4,0–4,5 (punkt projektowy)**; z geometrią ID 27 naturalnie 3,5–4,5 (prawie stałe w czasie, bo n ≈ 0,5) | r = a·Gox^n: a = 0,155 mm/s, n = 0,5 (Stanford/McCormick) i a = 1,32e-4, n = 0,555 (Genevieve); strata Isp 5–10% vs optimum — akceptowana świadomie |

**O/F — zbieżność trzech niezależnych argumentów (rekonsyliacja z uwagą SpaceForest):**
1. Raport: prawa regresji dla portu ID 27 dają naturalnie O/F 3,4–4,0 — rakieta i tak nie poleci na 6,0.
2. SpaceForest: z doświadczenia zaleca 4–5 dla ograniczenia erozji dyszy i obciążeń cieplnych.
3. Fizyka erozji przy Dt = 13 mm (wyżej): argument erozyjny ma podwójną wagę.

Różnica interpretacyjna: SpaceForest mówi „zmniejszcie O/F z 6 do 4–5", a nasza analiza pokazuje, że **6,0 nigdy nie istniało** — to artefakt podzielenia pojemności zbiornika przez masę ziarna. Rzeczywista akcja to nie „zmiana O/F", tylko **naprawa bilansu propelantów** (N2O 1,7–1,9 kg zamiast 2,4–2,6) albo świadome obsłużenie ogona utleniaczowego. Koszt Isp pracy przy O/F 4,0–4,5: 5–10% (Isp_del ≈ 185–205 s zamiast 195–215 s) — strata świadomie akceptowana w zamian za margines erozyjny i stabilność. **Punkt projektowy O/F 4,0–4,5 przy porcie ID 30–32 mm spełnia jednocześnie zalecenie SpaceForest i nasz bilans.**

**Rekonsyliacja 490 N (SpaceForest) vs 600–800 N (raport):** rekonstrukcja przez F = Cf·Pc·At: 490 N przy Cf = 1,30/1,40/1,474 → Pc = **28,4 / 26,4 / 25,0 bar**; nasze okno: Pc = 30 bar → 557 N (Cf 1,4), Pc = 33 → 613 N, Pc = 40,5 (maks. blowdown 20 °C) → 753 N. Różnica to wyłącznie **założenie o ciśnieniu zasilania i stratach**: SpaceForest liczy konserwatywnie (samoprężny zbiornik w chłodniejszy dzień + realne straty dwufazowe wtrysku → Pc ~25–28 bar), raport — blowdown w 20 °C lub doładowanie He do 65 bar (Pc 30–40 bar). Obie prognozy leżą w tej samej klasie, rozbieżność mieści się w niepewności modelu NHNE i **obie wykluczają 1500 N**: to silnik klasy ~0,5–0,8 kN. Rekomendacja projektowa: **600–650 N na starcie (doładowanie He do 65 bar), a 490 N traktować jako dolną obwiednię wymiarującą wyrzutnię i TWR.**

**Konsekwencje regulaminowe dolnej obwiedni (policzone):**
- **TWR** (IREC 5.17: liczone ze ŚREDNIEGO ciągu, min. 5:1): profil 600→430 N ma średnią ~515 N → TWR = 515/(10·9,81) = **5,3 — na styk** przy 10 kg; profil „SpaceForest" 490→350 N: średnia ~420 N → TWR = **4,3 — PONIŻEJ wymogu** przy 10 kg. Blowdown bez doładowania ryzykuje niezaliczenie TWR; płaski profil z He podnosi średnią — kolejny argument za doładowaniem.
- **Zejście z szyny** (EuRoC: „rail departure speed higher than 30 m/s" — twarde; IREC: ≥30 zalecane, bezwzględne minimum 15 m/s): v = √(2·a·L_eff), L_eff = szyna − 1,5 m rozstawu prowadnic. Przy 10 kg: 490 N → a = 39,2 m/s²: szyna 6 m daje 18,8 m/s, 12 m → 28,7 m/s (**wciąż < 30**); 600 N → 21,3 / 32,5 m/s; przy 9 kg i 600 N: 12 m → 34,6 m/s. **„Warto mieć długą wyrzutnię" (SpaceForest) potwierdzone ilościowo: potrzeba szyny 9–12 m ORAZ redukcji masy/podniesienia ciągu startowego.**
- **Apogeum** (integracja pionowa, Cd 0,4–0,5, skrypt `zorza_spaceforest.py`): przy m0 = 10 kg (prognoza masy SpaceForest) wychodzi **4,1–4,7 km < cel 5 km**; dopiero m0 ≈ 9 kg daje 5,1–5,5 km. Dźwignią jest masa — wariant zbiornik-korpus (−0,5…−0,9 kg) domyka się tu w spójną całość.

**Korekta względem wcześniejszych analiz (werdykt weryfikatora):** granica „projektowo Gox ≤ 350 kg/m²s" nie ma potwierdzenia źródłowego (błędna atrybucja MDPI). Poprawna reguła literaturowa: silniki amatorskie pracują zwykle <500 kg/m²s, 500–700 to górny zakres projektowy, a niestabilności N2O/parafina udokumentowano powyżej ~650 kg/m²s (dane silnika Peregrine cytowane przez Fraters & Cervone, JPP 2016; własne testy TU Delft na N2O/PMMA nie znalazły zdmuchnięcia do 1370 kg/m²s, ale wykazały niestabilności i spadek η_c* do ~0,80). Zatem: Gox₀ = 431 przy 600 N i ID 27 jest akceptowalne, powiększenie portu do ID 30–32 to poprawa marginesu (szczególnie przy zapłonie) i — niezależnie — naprawa bilansu propelantów; natomiast 686 (1000 N) i 1003 (1500 N) przekraczają udokumentowany próg niestabilności i pozostają wykluczone.

Alternatywy dla właściciela: (a) zaakceptować ogon utleniaczowy z obecną geometrią — wymaga dowodu termicznego komory (1,0 mm izolacji wątpliwe) i sekwencji zamknięcia/dumpu, bo resztka N2O przez rozgrzaną komorę grozi katalizowanym rozkładem; (b) dotłaczanie N2/He i wyższe ciągi — zmiana architektury, MEOP musi objąć sumę ciśnień.

Źródła: https://arxiv.org/abs/2302.06725 · https://doi.org/10.2514/1.B35485 (Fraters & Cervone) · https://scielo.org.za/scielo.php?pid=S2309-89882017000100005&script=sci_arttext (współczynniki a, n za McCormick AIAA 2005) · http://www.aspirespace.org.uk/downloads/The%20physics%20of%20nitrous%20oxide.pdf

---

## 4. Linia utleniacza

**Główna decyzja: samoprężność vs doładowanie. Rekomendacja: doładowanie He do 65 bar.** Uzasadnienie liczbowe: przy zbiorniku samoprężnym ciecz jest nasycona (NPSP = 0 bar) — izentropowy spadek zaledwie 1,07 bar daje x = 1,4% masy pary, czyli ~7% objętości pary w przewodzie (stosunek gęstości 786/158); przy 2 barach strat — ~12,5% objętości. Wtryskiwacz dostaje pianę. Doładowanie do 65 bar daje NPSP = 65 − 50,4 = **14,6 bar** podchłodzenia, dP_inj 28,6 bar zamiast 13,9 bar malejącego do zera, i przewidywalny wydatek. Koszt: butla He + reduktor + zawór zwrotny na górnym porcie. Blowdown pozostaje akceptowalny, jeśli zespół zaakceptuje profil malejący i wtryskiwacz zdławiony dwufazowo (Waxman) — z zastrzeżeniem ryzyk TWR i zejścia z szyny policzonych w sekcji 3. Uwaga na korektę obawy projektanta: „za duża średnica → kawitacja" jest odwrócone — większa średnica = mniejsza prędkość = wyższe ciśnienie statyczne = mniejsze ryzyko odparowania; kary za nadmiar średnicy to masa, objętość martwa i młot cieczy.

**Rekomendowane wymiary i materiały:**

| Element | Rekomendacja | Podstawa |
|---|---|---|
| Przewód główny | **rurka 12×1 mm (ID 10), stal 316/316L bezszwowa, atest 3.1**; nie schodzić poniżej ID 8; L ≤ 0,5 m (cel ≤0,3 m) | v = mdot/(ρA) = 0,30/(786·7,85e-5) = 4,86 m/s; tarcie 0,14 bar/m (Darcy–Weisbach, Haaland, Re = 5,6e5); Barlow: P_dop = 2·137,8·1/(12−0,8) = 246 bar (SF 2,9 vs MEOP 85) |
| Złączki | JIC 37° (SAE J514), metal–metal; adaptery ORB SAE-6→JIC o maks. przelocie; bez NPT z taśmą PTFE w linii lotnej | strzępy taśmy = zanieczyszczenie armatury tlenowej |
| Zawór główny | kulowy pełnoprzelotowy ≥7 mm lub koaksjalny, **Kv ≥ 4–6**, czas otwarcia 0,2–0,5 s | Kv_wym = Q·√(SG/dP) = 1,374·√(0,786/0,2) = 2,7; młot Joukowsky'ego ρ·a·v = 786·400·4,86 = 15,3 bar (ID 10) |
| Filtr | siatkowy 25–40 µm przed zaworem głównym, czyszczony tlenowo | ochrona kryz wtryskiwacza |
| Uszczelnienia | PTFE / PCTFE / Vespel; zakaz silikonu, gumy naturalnej, neoprenu; FKM/EPDM tylko z pisemnym dopuszczeniem do N2O | dekompresja wybuchowa o-ringów |
| Czystość | całość odtłuszczona wg ASTM G93 / CGA G-4.1; smary wyłącznie PFPE (Krytox) | zanieczyszczenia węglowodorowe = główny inicjator wypadków N2O (Karabeyoglu, AIAA 2008-4933) |
| Zasada układu | zero ślepych odnóg; upust (PRD) na każdym odcinku zamykanym z obu stron | pułapka hydrauliczna ~4,05 bar/K przy 25 °C |

**Budżet ciśnień (mdot_ox = 0,30 kg/s, ID 10, L = 0,3 m, Pc = 35 bar):** tarcie rury 0,04 bar + 2× port SAE-6 (~7 mm, K = 1,5) 2×0,58 = 1,16 bar + zawór Kv 4: dP = 0,786·(1,374/4)² = 0,09 bar + filtr ~0,15 bar (założenie katalogowe) = **~1,4 bar łącznie**. Doładowany 65 bar: dP_inj = 65 − 1,4 − 35 = 28,6 bar (82% Pc). Samoprężny 50,4 bar: dP_inj = 13,9 bar (40% Pc) na starcie, malejące do ~0 pod koniec blowdown (spadek ciśnienia zbiornika 30–40%) — ryzyko chuggingu i cofnięcia gorących gazów.

**Wtryskiwacz:** wymiarować modelem **Dyer/NHNE** (z poprawką Solomona), nie SPI — czysty SPI zawyża strumień o 22–26% (G_SPI = 49,0e3 vs G_NHNE = 39,0e3 kg/m²s dla cieczy nasyconej przy Pc = 35 bar); A_inj ≈ 11,8 mm² (nasycony) / 8,3 mm² (doładowany), Cd = 0,65. Reguła stabilności dP_inj ≥ 15–25% Pc liczona przy MINIMALNYM ciśnieniu zbiornika (koniec pracy). Zimne przepływy (woda/CO2) przed próbą ogniową obowiązkowo.

**Armatura BSP vs SAE (rozstrzygnięcie uwagi SpaceForest 2b):** uwaga „SAE trudniejsze do kupienia w PL niż BSP" jest **prawdziwa jako obserwacja rynkowa** dla segmentu hydrauliki siłowej (BSPP/metryczne), ale **nie zmienia architektury** — NIE przechodzić na BSPP z powodu dostępności. Argumenty:
1. Linia i tak jest projektowana w JIC 37° (tabela wyżej) — niezależnie od gwintu w dennicy potrzebny jest dokładnie jeden adapter (ORB→JIC albo G→JIC); różnica kosztu i dostępności = jeden element z katalogu Swagelok/Parker.
2. Po przejściu na zbiornik Al toczony w PL (sekcja 6) **gwint portu to detal obróbki** — narzędzia pod ISO 11926 (UNF ORB) i pod G (BSPP) są tak samo dostępne; port wybiera się pod faktycznie kupowaną armaturę, nie odwrotnie.
3. Bezpieczeństwo materiałowe jest ważniejsze od standardu gwintu: BSPP uszczelnia podkładka bonded (standardowo elastomer **NBR — niedopuszczalny do N2O**), ORB uszczelnia o-ring (standardowo FKM — wymaga dopuszczenia do N2O). W obu przypadkach trzeba wyspecyfikować elastomer; zakaz BSPT/NPT z taśmą pozostaje.
4. Utrzymać ustalenia raportu: dolny port w rozmiarze **-8** (przelot!), górny manifold fill/vent/relief/płytka.

**Dostawcy — korekta po analizie rynku:** JTW Teper (Rzeszów) to profil hydrauliki siłowej (węże, złączki ERMETO/BSPP/metryczne, oleje, NBR) — pozostaje dobrym partnerem na węże/przewody i produkcję na wymiar, ale **bez pisemnego potwierdzenia czystości tlenowej i materiałów do N2O nie może być dostawcą zaworów linii utleniacza**. Armatura krytyczna: **Swagelok Polska** (Central Fluidsystems, Wrocław — ORB SAE J1926, JIC 37°, adaptery, stal 316, opcja czyszczenia do służby tlenowej z certyfikatem) i **Parker Hannifin Polska** (Triple-Lok JIC, Seal-Lok, adaptery ORB/BSPP).

**Pytania do JTW (Rzeszów) — pozostają w mocy z powyższym zastrzeżeniem:** katalogowe Kv i rzeczywiste przeloty [mm] zaworu głównego, zwrotnego i filtra; czas otwarcia zaworu głównego i możliwość spowolnienia; materiały gniazd/uszczelnień z pisemnym dopuszczeniem do N2O; armatura odtłuszczona do służby tlenowej z certyfikatem; PED 2014/68/UE, MAWP ≥ 85 bar, próba 1,5×, atesty 3.1; maks. przelot adapterów ORB SAE-6→JIC; dostępność rurki 12×1 316L; zawór upustowy i płytki 75–80 bar; rzeczywista strata ciśnienia linii przy 0,20–0,30 kg/s (przyjęto 2 bar — potwierdzić pomiarem wodnym); szybkozłącze zrywane i zawory zdalne NC-fill / NO-vent / dump. Brak pozytywnych odpowiedzi w punktach czystości/materiałów = linia utleniacza przechodzi do Swagelok/Parker.

Źródła: https://arc.aiaa.org/doi/10.2514/6.2007-5702 (Dyer) · https://purl.stanford.edu/ng346xh6244 (Waxman) · https://www.mdpi.com/2226-4310/9/12/828 (model dwufazowy N2O) · https://www.swagelok.com/downloads/webcatalogs/en/MS-01-107.PDF · https://www.ibb.ch/publication/N2O/AIAA-2008-4933.pdf · https://poland.swagelok.com/pl · https://ph.parker.com/pl · https://sklep.teper.com.pl/

---

## 5. Butla Intergases i procedura napełniania

**Oferta Intergases (stan 08.2026):** butla 2 kg z napełnieniem 252 zł (~570×108 mm, DIN 477 nr 6 — ale na tej samej stronie sprzecznie „8/16 UNF", potwierdzić telefonicznie); butla 3,75 kg 546 zł (tara 8,5 kg, 200/300 bar); czystość 99,7% E942 (spożywczy) — **w pełni wystarczająca** jako utleniacz. Braki: żadna butla nie ma deklarowanej rurki syfonowej, brak butli >3,75 kg, pojemność wodna niepodana. Faktyczne ciśnienie w butli to prężność par (50,5 bar przy 20 °C), nie „200 bar". Butla bez syfonu musi być odwrócona zaworem w dół w sztywnym stojaku, inaczej poda gaz. Alternatywa: przemysłowa butla 10 l / 7 kg z syfonem (Linde/Messer/Air Products — do potwierdzenia telefonicznie, zwykle konto firmowe i dzierżawa).

**Bilans procesu:** transfer napędza różnica ciśnień butla→zbiornik utrzymywana przez upust par (vapor bleed) z górnego portu — to jednocześnie jedyny mechanizm chłodzenia zbiornika, bo siedzi on w kadłubie bez dostępu do powierzchni. Straty na upust (model rzutu izentalpowego, x = (h_l(20 °C)−h_l(T_t))/h_fg(T_t)): 0,19–0,66 kg dla T_t = 15…0 °C, plus ~0,1 kg na schłodzenie struktury. **Pobór z butli na jedno napełnienie 2,5 kg: 3,0–3,5 kg** — jedna butla 3,75 kg to dokładnie jedno napełnienie bez rezerwy, a przy poborze 3,2 kg wychładza się do ~9,6 °C / 39,6 bar (spadek napędu transferu o ~11 bar). Na kampanię: **2× 3,75 kg albo 7 kg z syfonem** + kąpiel wodna 25–35 °C na butli (nigdy >50 °C, zakaz grzałek kontaktowych i płomienia — EIGA Doc 176). Czas: czysty transfer 1,3–2,1 min (kryza 1,5 mm, 25–41 g/s), realnie 10–25 min z sekwencjami. Kontrola masy: waga pod butlą (ubytek) + waga/tensometr pod rakietą (przyrost); rozjazd >0,15 kg = STOP.

**Checklista operacyjna (role: FO — kieruje, PO — pulpit zdalny, SO — bezpieczeństwo z wetem):**

1. Przygotowanie: armatura oxygen-clean, zero smarów węglowodorowych; próba szczelności azotem ≥1,1× ciśnienia roboczego; butla zważona i zamocowana (odwrócona lub syfon); test ruchu każdego zaworu zdalnego; pogoda: bez burzy, T stanowiska <28 °C.
2. Podłączenie: wąż do portu napełniania, linia upustu do góry i od ludzi; zawór butli otwierać o 1/4 obrotu, powoli (sprężanie adiabatyczne!); przedmuch linii.
3. Ewakuacja strefy ≥30 m; dalej wyłącznie operacje zdalne (wnioski z wypadku Scaled Composites 2007 — 3 ofiary przy zimnym przepływie N2O).
4. Napełnianie seriami 60–120 s: fill otwarty, vent pulsacyjnie; utrzymywać P zbiornika 35–45 bar (5–15 bar poniżej butli); odczyt masy po każdej serii.
5. Dobicie do 2,4 kg ± 0,05 (limit utrzymany mimo sugestii SpaceForest 2,7–2,8 kg — rozstrzygnięcie w sekcji 6), zamknięcie fill; vent zamykać dopiero w sekwencji startowej.
6. Scrub: zdalny dump całości, powrót do rakiety po potwierdzeniu P ≈ 1 bar + 10 min.

**Kryteria NO-GO:** utrata łączności z zaworami; P > 60 bar w trakcie napełniania; T zbiornika/otoczenia >30 °C bez możliwości wentowania; rozjazd wag >0,15 kg; szron/syk na złączach; ktokolwiek w strefie; zawór butli nie działa płynnie. PPE w fazie ręcznej: przyłbica, rękawice (odmrożenia), bawełna, ochrona słuchu.

Źródła: https://intergases.com/pl/produkt/butla-n2o-2kg-intergases-z-napelnieniem/ · https://intergases.com/pl/produkt/butla-n2o-3-75kg-intergases-z-napelnieniem/ · https://www.eiga.eu/uploads/documents/DOC176.pdf · https://www.americaspace.com/2013/02/22/report-lack-of-adequate-safety-precautions-caused-accident-that-killed-three-during-spaceshiptwo-test/ · https://www.linde-gaz.pl/shop/pl/pl-ig/podtlenek-azotu-25-butla

---

## 6. Zbiornik lotny — ścieżki po odmowie SpaceForest, napełnienie, temperatury, bezpieczeństwo, zgodność

### 6.1. Ścieżki alternatywne po odmowie wykonania (23.06.2026)

**6.1a. Inni wykonawcy kompozytowi (PL/UE).** Zastrzeżenie: katalogowe COPV (SCBA/paintball/CNG) nie istnieją w geometrii ~60–64 mm × 1700–1900 mm — potrzebny custom. Kandydaci do zapytań:
- **Techplast Sp. z o.o. / marka SAFER (Andrychów, PL)** — polski producent wysokociśnieniowych butli kompozytowych (liner PET + włókna węglowe/aramidowe): https://safercylinders.net/en/ — zapytać o custom nawijanie na linerze Al, burst ≥ 255 bar.
- **Łukasiewicz – Instytut Lotnictwa (Warszawa)** — Centrum Technologii Kosmicznych, własna rakieta hybrydowa ILR-33 Bursztyn, oferta komercyjna „Rockets": https://ilot.lukasiewicz.gov.pl/en/offer/rockets/ — jedyny podmiot w PL z udokumentowanym doświadczeniem w zbiornikach lotnych rakiet; usługa B+R lub wykonawstwo.
- **Precedens studencki:** DARE (TU Delft) nawinęło zbiornik utleniacza Stratos IV samodzielnie na nawijarce uczelnianej (https://basalt.today/2019/03/21348/) — realna ścieżka „konsorcjum z politechniką" (laboratorium kompozytów z nawijarką).
- **USA (drogi zapasowe, długi lead time, koszt):** Steelhead Composites (https://steelheadcomposites.com/news/combined-propellantpressurant-vessel-cppv-concept), Sierra Space — katalog COPV lotnych (https://www.sierraspace.com/wp-content/uploads/2025/01/698151372-composite-overwrapped-pressure-vessels-copv.pdf). Metodyka projektowania własnego COPV do rakiety hybrydowej: https://www.mdpi.com/2504-477X/8/3/109.

Ocena szczera: szansa na komercyjny custom COPV 64×1700 z burst 255 bar w budżecie amatorskim i w 13-miesięcznym oknie jest **niska**. Dlatego:

**6.1b. Zbiornik aluminiowy typ 1 — liczby.** Dla metalu oba regulaminy żądają tylko burst ≥ 2×MEOP (IREC DTEG 6.17.4.1: „no less than 2 times the maximum expected operating pressure" — cytat z PDF; EuRoC analogicznie), więc 170 bar wystarcza. Wariant B1 (OD 60, wchodzi w rurę — jak w pierwotnym zapytaniu ofertowym), 6061-T6 (Rm = 310 MPa, Rp0,2 = 276 MPa):
- ścianka: t = P·D/(2·Rm) = 170e5·0,060/(2·310e6) = **1,65 mm** → przyjąć 1,7 mm
- burst = 2·310e6·0,0017/0,0583 = **181 bar** (SF 2,13 vs MEOP 85)
- proof 127,5 bar: σ = 127,5e5·0,0583/(2·0,0017) = 219 MPa < Rp 276 MPa — bez odkształceń trwałych
- masa: walec π·0,0583·0,0017·1,75·2700 = 1,47 kg + 2 dennice ~0,4 kg = **~1,9 kg** (vs COPV 1,0–1,8 kg — kara 0,1–0,9 kg, zgodnie z wcześniejszą oceną „kilkaset gramów")
- wykonawstwo: toczenie z rury grubościennej + dennice gwintowane z o-ringami (bez spawania — 6061 traci własności w spoinie); dowolny dobry zakład CNC + atest materiałowy 3.1. **Zero zależności od pojedynczego dostawcy.**

**6.1c. Zbiornik jako korpus — trade study (uwaga SpaceForest 2c, potwierdzona i skwantyfikowana):**

| Wariant | Masa sekcji zbiornika | Długość zbiornika | Luz montażowy | Regulamin | Uwagi |
|---|---|---|---|---|---|
| A: COPV OD60 w rurze 64/60 (pierwotny) | COPV ~1,4 + rura 1,9 m × 0,604 kg/m = 1,15 → **~2,55 kg** | 1900 mm (ID~56: L_wewn = 4,35e-3/(π/4·0,056²) = 1,766 m) | **zerowy — nie wejdzie** | burst 255 bar (kompozyt) — bloker | stan z pierwotnego zapytania |
| B: COPV OD64 = korpus | COPV ~1,4–1,5 + złącza ~0,25 = **~1,65 kg** (−0,9 kg) | ID 60: L_wewn = 4,35e-3/(π/4·0,060²) = 1,538 m → **−228 mm** | problem znika | **burst 3×MEOP = 255 bar DALEJ obowiązuje** (IREC 6.17.5.1 dotyczy zbiornika, nie jego położenia) | wciąż brak wykonawcy |
| C: **Al 6061-T6 OD64×2,0 = korpus (REKOMENDOWANY)** | walec π·0,062·0,002·1,538·2700 = 1,62 + dennice 0,4 = **~2,0 kg** (−0,5 kg netto) | jw. **−228 mm** | problem znika | burst = 2·310e6·0,002/0,062 = **200 bar** (SF 2,35) — metal, spełnia z zapasem | wykonawca = zakład CNC; IREC 8.3.2 zakazuje w płatowcu stali, **aluminium wprost dopuszczone** (8.3.1) |

Nośność wariantu C jako struktury: zginanie M_dop = Rp·I/c = 276e6·1,874e-7/0,032 = **1616 N·m** wobec obciążenia ~250 N·m przy α = 10°, q = 43 kPa (sekcja 9) — zapas >6; osiowo 6800 N daje σ = 6800/(π·0,062·0,002) = 17,5 MPa — pomijalne. Ciśnienie wewnętrzne dodatkowo usztywnia (naprężenie wstępne rozciągające). Bonus termiczny: polerowane/jasne aluminium ma niższą absorpcję słoneczną niż czarny węgiel — pomaga trzymać limity temperatury N2O (sekcja 6.2). Czy rozwiązuje „zero miejsca na odzysk"? **Częściowo:** −228 mm z geometrii + brak potrzeby wyciągania zbiornika z rury; odzysk potrzebuje ~550–700 mm, więc kadłub trzeba wydłużyć już tylko o ~350–400 mm zamiast ~600 mm → L_tot ≈ 2,9 m, L/D ≈ 45. Po naprawie bilansu propelantów (1,7–1,9 kg N2O) zbiornik można wręcz skrócić poniżej 1538 mm.

### 6.2. Stopień napełnienia i granice temperatur

**Stopień napełnienia (poprawny bilans dwufazowy, V_l = (m − ρ_v·V)/(ρ_l − ρ_v); wersja „m/ρ_l" z wcześniejszej analizy balistyki była błędna — para w ullage niesie 0,2–0,3 kg):**

| T [°C] | 2,4 kg | 2,5 kg | 2,6 kg |
|---|---|---|---|
| 20 | 62,8% | 66,5% | 70,1% |
| 30 | 70,1% | 75,1% | 80,1% |
| 35 | 85,9% | 94,5% | pełny od 34,8 °C |

**Granice temperatur:** T_full (hydrauliczne zapełnienie) = 35,8 / 35,4 / **34,8 °C** dla 2,4/2,5/2,6 kg; powyżej — wzrost izochoryczny 2,1–2,4 bar/K (2,4–2,6 kg); MEOP 85 bar przy 40,9 °C (2,6 kg) / 42,2 °C (2,4 kg); burst 170 bar przy ~74 °C. Pasmo 33–36,4 °C to strefa przykrytyczna (gęstość cieczy zmienia się ~20% na 5 K). **Procedura: tankowanie przy T zbiornika ≤30 °C, start ≤32 °C, masa ≤2,4 kg, pomiar P i T zbiornika w telemetrii stanowiska, osłona przeciwsłoneczna/jasny kolor sekcji zbiornika, zrzut przy przekroczeniu limitu.**

**Rozstrzygnięcie sprzeczności: „można napełnić 2,7–2,8 kg" (SpaceForest) vs limit 2,45 kg (raport).** Policzone (CoolProp, ρ_bulk = m/V):
- 2,7 kg → ρ = 620,7 kg/m³ → zbiornik **hydraulicznie pełny przy 33,9 °C**, MEOP 85 bar izochorycznie przy 40,1 °C;
- 2,8 kg → ρ = 643,7 kg/m³ → pełny przy **32,8 °C** (izochora 2,8 bar/K), MEOP przy **39,1 °C**;
- maksymalna masa przy 10% poduszki gazowej: przy 35 °C → **2,45 kg**; przy 30 °C → 2,80 kg; przy 25 °C → 2,99 kg.

Czyli: liczba SpaceForest jest poprawna **wyłącznie przy twardej gwarancji, że zbiornik nie przekroczy ~30 °C** — a nasłoneczniona wyrzutnia w polskim lecie tej gwarancji nie daje. Co istotne, drugie zdanie samego SpaceForest („jeśli spodziewane temperatury >30 °C, lepiej mieć większy zapas poduszki") jest **dokładnie naszym limitem** — ich liczba i ich zastrzeżenie są wzajemnie sprzeczne; obowiązuje zastrzeżenie. **Werdykt: utrzymujemy 2,4 kg operacyjnie / 2,45 kg maksimum**, chyba że pomiar T zbiornika + osłona przeciwsłoneczna wejdą do procedury jako twarde kryterium GO/NO-GO z limitem T ≤ 30 °C. Po naprawie bilansu propelantów (1,7–1,9 kg N2O) spór i tak wygasa — zbiornik będzie miał nadmiar objętości.

### 6.3. Urządzenia bezpieczeństwa i zgodność z zawodami

**Urządzenia bezpieczeństwa (kompletna lista):** (1) płytka bezpieczeństwa na przestrzeni gazowej, otwór ≥6 mm, zerwanie 74,8–78 bar — obowiązkowa (EuRoC §4.2.1; SRAD-owe płytki: ≥5 prób zrywających/szt.); (2) zawór relief 71,5–78 bar (1,10–1,20× nominalnego) — obowiązkowy wg IREC; (3) zdalny vent normalnie otwarty do T-0; (4) zdalny dump całej masy; (5) zawór zwrotny + szybkozłącze na linii tankowania; (6) PRD na każdym odcinku mogącym uwięzić ciecz; (7) przetwornik P + czujnik T na zbiorniku; (8) tankowanie na wadze (masa, nie ciśnienie, jest miarą napełnienia). Wszystkie punkty wchodzą do specyfikacji dla przyszłego wykonawcy / projektu manifoldu górnego.

**Zgodność z zawodami:** burst ≥255 bar dla COPV (każdego, także jako korpus), proof 127,5 bar na egzemplarzu lotnym przez ≥2× czas pod ciśnieniem („dla samoprężnego N2O mogą to być godziny"), protokół z ≥3 podpisami. Drogi wyjścia po odmowie SpaceForest: (a) custom COPV na 255 bar — zapytania do Techplast/SAFER i Łukasiewicz-ILOT (szansa niska, terminowo ryzykowna); (b) **zbiornik w całości metalowy — REKOMENDOWANY, najlepiej jako zbiornik-korpus Al OD64×2,0 (wariant C: burst 200 bar, ~2,0 kg, kasuje luz montażowy i skraca kadłub)**, wykonawca = zakład CNC z atestem 3.1, proof hydrauliczny we własnym zakresie z protokołem; (c) obniżenie MEOP do 56,7 bar — operacyjnie karkołomne (wymaga twardego limitu 25 °C), odradzane.

Źródła: https://euroc.pt/wp-content/uploads/2024/04/PTS_EDU_EuRoC_ST_000455_DTEG_v05.pdf · https://www.soundingrocket.org/uploads/9/0/6/4/9064598/2025-irec_dteg_v1.1.6_02-14-25.pdf · https://webbook.nist.gov · http://www.coolprop.org · https://safercylinders.net/en/ · https://ilot.lukasiewicz.gov.pl/en/offer/rockets/ · https://basalt.today/2019/03/21348/ · https://www.mdpi.com/2504-477X/8/3/109 · https://steelheadcomposites.com/news/combined-propellantpressurant-vessel-cppv-concept · https://www.sierraspace.com/wp-content/uploads/2025/01/698151372-composite-overwrapped-pressure-vessels-copv.pdf

---

## 7. Zawody w oknie 13 miesięcy (do 2027-09-08)

| Zawody | Termin | Hybryda SRAD N2O? | Realny start ZORZY? |
|---|---|---|---|
| EuRoC 2026 (Portugalia) | 15–21.10.2026 | TAK | **NIE** — rejestracja zamknięta 20.05.2026 (25 zespołów z 61 zgłoszeń, selekcja ~41%) |
| **IREC 2027** (Midland, TX) | ~połowa VI 2027 (ekstrapolacja; oficjalnych dat brak na 08.08.2026) | TAK (10k/30k/45k ft) | **TAK — jedyne pełne zawody lotne w oknie**; entry fee wg wzorca 2026 do ~15 XII; koszt 2100 USD opłat (10 osób) + kampania USA 10–15 tys. EUR |
| EuRoC 2027 | ~połowa X 2027 | TAK | **~5 tygodni za oknem**; najbardziej naturalny cel, aplikacje ~V 2027 (okno bywa 2-tygodniowe!) |
| Teknofest (Turcja) | IX 2026/2027 | **NIE** w kategorii międzynarodowej A4 | NIE — silnik dostarcza organizator (Aerotech M1850, pkt 3.2.13/3.3.1.10 wymagań A4) |
| MACH-27 (Szkocja) | ~VI/VII 2027 | NIE (COTS I/L) | NIE |
| **Race 2 Space** (Westcott, UK) | rejestracja ~IX 2026 → hot-fire lato 2027 | **TAK — zawody testów statycznych** | **TAK** — pokrywa się 1:1 z planem próby statycznej; warunki dla zespołu z PL do potwierdzenia |
| Festiwal Meteora (PL) | ~pierwszy weekend IX (2026 i 2027) | do uzgodnienia z PTR; N2O na miejscu | tylko lot niski — pułap 2300 m |
| LRE Drawsko (PL, nie-zawody) | 2×/rok | TAK | **najlepsze polskie miejsce na lot >5 km (pułap 15 km)**; zgłoszenie do PTR |

**Rekomendacja:** ścieżka podstawowa w oknie: **Race 2 Space 2027 (statyczna) + LRE wiosna/jesień 2027 (lot >5 km) + Meteora (lot niskoenergetyczny odzysku/awioniki)**, z **EuRoC 2027 jako celem głównym tuż za oknem** (przesunięcie horyzontu o ~5 tygodni załatwia sprawę). IREC 2027 tylko jeśli budżet USA jest realny — decyzja musi zapaść do XI 2026. Warunek krytyczny dla EuRoC/IREC: udokumentowana próba statyczna całego napędu + test tankowania/roztankowania w konfiguracji startowej PRZED zawodami (protokoły z podpisami; brak = „denied") — kampania statyczna zamknięta do ~IV 2027. Uwaga: status studencki/afiliacja uczelniana jest wymagany na EuRoC/IREC — do wyjaśnienia dla zespołu. **Do zapytań PTR (LRE) i organizatorów dodać dostępność szyny startowej ≥9–12 m** (uwaga SpaceForest „warto mieć długą wyrzutnię" potwierdzona ilościowo w sekcji 3: 490 N/10 kg nie osiąga 30 m/s nawet na 12 m; wymóg TWR na IREC liczony ze średniego ciągu — kolejny argument za doładowaniem He).

Źródła: https://ptspace.pt/euroc-2026-reveals-its-25-selected-teams-and-opens-the-door-to-rookies/ · https://euroc.pt/wp-content/uploads/2026/05/PTS_EDU_EuRoC_ST_001905_CR_v1.1.pdf · https://www.esrarocket.org/irec-fees · https://aiaa.org/events/2026-international-rocket-engineering-competition-irec/ · https://cdn.teknofest.org/media/upload/userFormUpload/TEKNOFEST-2026_Rocket_Competition_A4_International_Category_Requirements_o.pdf · https://race2space.org.uk/ · https://rakiety.org.pl/festiwal-meteora/ · https://ptrr.xaa.pl/lre/

---

## 8. Odzysk — architektura i dobór czasz

**Architektura: dwustopniowy dual-deploy (obowiązkowy w obu regulaminach powyżej ~450 m AGL), wariant „single-bay":** jedna separacja (nosek) przy apogeum, drogue + main w deployment bagu, main uwięziony Tender Descenderem (IREC 6.1.4 dopuszcza wprost, z inicjatorami od niezależnych komputerów) lub DWOMA niezależnymi cable cutterami (IREC 6.1.5); zwolnienie na 450 m (backup 320–350 m). EuRoC dopuszcza „reefed main or similar" (nota do RQT-0340) — potwierdzić case-by-case przed CDR. Koszt długości: ~550–700 mm, av-bay w nosku.

**Dobór czasz (v = √(2mg/(ρ·Cd·A)), ρ = 1,225 kg/m³, masa przy opadaniu 7–10 kg):**
- **Drogue: 15" (0,381 m) elliptical, Cd 1,5** → v = 25,6 / 28,2 / 30,6 m/s dla 7 / 8,5 / 10 kg — mieści się w części wspólnej okien EuRoC∩IREC 23–40 m/s (18" przy 7 kg daje 21,3 m/s — poniżej minimum EuRoC).
- **Main: Fruity Chutes Iris Ultra 60" Compact, Cd 2,2, 193 g, 626 cm³** → v = 5,3 / 5,8 / 6,3 m/s — spełnia z zapasem EuRoC <9 m/s (i IREC 2025 <11 m/s; projektować pod ostrzejsze 9).
- **Upakowanie w ID 57 mm (A = 25,5 cm²):** kolumna maina 24 cm (310 kg/m³ wg danych producenta) do 38 cm (konserwatywnie 200 kg/m³) — objętościowo wchodzi.

**Problem krytyczny (zaktualizowany po odpowiedzi SpaceForest):** bilans długości kadłuba: 1900 (zbiornik) + 500 (silnik) = 2400 mm = cała sekcja cylindryczna — **na odzysk i awionikę zostaje 0 mm**. Opcje po trade study z sekcji 6.1c: **(rekomendowana) wariant zbiornik-korpus Al OD64×2,0 — skraca sekcję zbiornika o 228 mm i likwiduje rurę zewnętrzną, więc kadłub trzeba wydłużyć już tylko o ~350–400 mm → L_tot ≈ 2,9 m, L/D ≈ 45, f1 ≈ 24 Hz (sekcja 9);** alternatywnie wydłużyć kadłub o ~600 mm przy zbiorniku w rurze (L_tot ≈ 3,32 m, L/D ≈ 52 — pogarsza sztywność i sprzężenie roll-pitch, wymagana analiza z sekcji 9) albo skrócić zbiornik (naturalne po naprawie bilansu propelantów do 1,7–1,9 kg N2O). To decyzja systemowa blokująca projekt odzysku.

**Wyzwalanie i elektronika:** proch czarny wystarcza poniżej ~6 km MSL; ładunek W = ΔP·V/(R·T): 0,16–0,36 g na zdarzenie (finalnie WYŁĄCZNIE z testu naziemnego — obowiązek EuRoC RQT-0520); siła na przegrodzie 264 N przy 15 psi → 2× shear pin 2-56. Obciążenie otwarcia main worst-case ≈ 2,3 kN (½·1,225·30,6²·2,2·1,824 m²) — kevlar rurowy ≥15 kN, krętliki obowiązkowe na EuRoC (RQT-0400), czasze kontrastowe. Dwa w pełni niezależne tory: na EuRoC tor 1 = obowiązkowy CATS Vega (RQT-0430, pełni też rolę COTS FC wg Zał. D1), tor 2 = StratoLoggerCF / EasyMini / Raven4; mach-lockout/Kalman obowiązkowo (lot prawdopodobnie transoniczny). Uzbrajanie z zewnątrz PRZED tankowaniem N2O; baterie ≥2 h czuwania (margines ×4). Kotwiczenie uprzęży: dedykowana wręga wklejona nad przednią dennicą zbiornika, testowana na wyrywanie — **nie** przez armaturę SAE-6; w wariancie zbiornik-korpus kotwiczenie projektować do dennicy/kołnierza zbiornika Al (punkt siłowy do ujęcia w projekcie wykonawczym CNC).

**RF i poszukiwanie:** kadłub węglowy ekranuje GPS/telemetrię — nosek (przynajmniej czubek) z włókna szklanego jako okno RF (uwaga: kadłub-zbiornik aluminiowy ekranuje tak samo — okno RF w nosku pozostaje obowiązkowe). Tracker zapasowy w pasmach legalnych w UE (433/868 MHz; Featherweight 900 MHz — nielegalny w UE). Dryf pod czaszami przy wietrze 8 m/s: 1,2–1,9 km. Po lądowaniu zbiornik może zawierać N2O pod ciśnieniem — podejście z boku, z dala od portów, najpierw odczyt/went.

Źródła: https://euroc.pt/wp-content/uploads/2025/03/PTS_EDU_EuRoC_ST_001928_SRD_v01-1.pdf · https://www.soundingrocket.org/uploads/9/0/6/4/9064598/2025-irec_dteg_v1.1.6_02-14-25.pdf · https://shop.fruitychutes.com/products/iris-ultra-60-compact-parachute-19lbs-20fps-12lbs-15fps · https://www.catsystems.io/ · http://www.vernk.com/EjectionChargeSizing.htm · https://www.tinderrocketry.com/co2-ejection

---

## 9. Sztywność i precesja przy L/D 42,5 (NOWA SEKCJA — uwaga SpaceForest 2d, potwierdzona)

SpaceForest ostrzegł, że przy L/D 42,5 rakieta może „precesować lub się złamać". Analiza ilościowa potwierdza ostrzeżenie i wskazuje właściwy mechanizm: **sprzężenie roll-pitch kadłuba, nie flutter stateczników.**

**Pierwsza częstość giętna kadłuba** (belka swobodna, f1 = 4,730²/(2π·L²)·√(EI/μ); I = π/64·(0,064⁴−0,060⁴) = 1,874e-7 m⁴; μ = 10/2,72 = 3,68 kg/m):
- E = 55/60/70 GPa → f1 = **25,5 / 26,6 / 28,7 Hz** (kadłub jednorodny); ze spadkiem EI o 50% na złączach (coupler, przerwy sekcji) → **18–20 Hz** realistycznie;
- wariant wydłużony do 3,32 m: 19,7 Hz; wariant zbiornik-korpus 2,90 m: **24,2 Hz (+23% sztywności modalnej)** — to konkretny, policzalny zysk ze skrócenia; ponadto zbiornik-korpus usuwa najbardziej podatne złącze rura-w-rurze na 70% długości.

**Sprzężenie roll-pitch (właściwy mechanizm ostrzeżenia):** częstość pochylania bryły sztywnej f_pitch = √(q·A_ref·C_Nα·SM·d/I_pitch)/2π (C_Nα = 11/rad, SM = 2 kal., I_pitch ≈ 5,2 kg·m²):
- V = 150 / 300 / 420 m/s → f_pitch = **0,53 / 0,97 / 1,28 Hz**, czyli rezonans z rolką już przy **32 / 58 / 77 obr/min**;
- rolkę tej wielkości wywoła niezauważalna niewspółosiowość stateczników rzędu **0,1–0,2°**. W rezonansie kąt natarcia rośnie lawinowo („inertial roll coupling"), a moment gnący przy α = 10° i q = 43 kPa to już ~250 N·m — dla laminatu ze złączami to obszar awarii (dla zbiornika-korpusu Al zapas >6, sekcja 6.1c);
- **dokładnie ten mechanizm złamał Stratos III (TU Delft, 2018, rozpad w 20. sekundzie lotu)** — DARE po dochodzeniu wdrożyło aktywną kontrolę rolki w Stratos IV. To nie „egzotyka" — to najlepiej udokumentowana awaria smukłej hybrydy studenckiej w Europie.
- Mitigacje (w kolejności kosztu): **skrócenie rakiety (wariant zbiornik-korpus, L/D 45 zamiast 52)**, przyrząd do klejenia stateczników z kontrolą kąta <0,1°, żyroskop w telemetrii z limitem rolki jako kryterium analizy po locie, rozważenie par stateczników o przeciwnym mikroskosie dopiero po pomiarach.

**Flutter stateczników** (wzór POF #291/NACA TN 4197, zweryfikowany dosłownie z PDF: Vf = a·√[G / (1,337·AR³·P·(λ+1) / (2·(AR+2)·(t/c)³))]; S = 2730 mm², AR = 0,99, λ = 0,235, t/c liczone po cięciwie nasady 85 mm, P = 101325 Pa — konserwatywnie poziom morza):
- t = 2,5 mm: Vf = **735 / 1040 / 1274 m/s** dla G = 5/10/15 GPa; t = 3,0 mm: 967–1675 m/s;
- Vmax rakiety (integracja pionowa) to 280–350 m/s → margines **≥ 2,1** nawet w najgorszym zestawieniu; IREC 8.2.2 żąda Vf ≥ 1,5×Vmax („at least 50% higher") — **spełnione z zapasem**. POF #291 zastrzega nieizotropowość laminatów ręcznych — zalecane warstwy ±45° w statecznikach i utrzymanie grubości 2,5–3,0 mm.

**Wniosek:** krępe, grube stateczniki ZORZY flutteru się nie boją; **problemem L/D 42,5 jest kadłub (sprzężenie rolki z pochylaniem), nie stateczniki** — w tym doprecyzowujemy uwagę SpaceForest. Do wymagań konstrukcyjnych wchodzą: wariant zbiornik-korpus (skrócenie), przyrząd montażowy stateczników (<0,1°) i żyroskop w telemetrii.

Źródła: https://www.apogeerockets.com/education/downloads/Newsletter291.pdf (POF #291, wzór flutteru NACA TN 4197 z członem 2(AR+2), c = cięciwa nasady — zweryfikowany dosłownie z PDF) · https://dare.tudelft.nl/roll-control-system-stratos-iv/ (DARE: przyczyna rozpadu Stratos III = inertial roll coupling) · https://dare.tudelft.nl/stratoshistory/ (historia Stratos, rozpad Stratos III 2018) · https://www.soundingrocket.org/uploads/9/0/6/4/9064598/2025-irec_dteg_v1.1.6_02-14-25.pdf (IREC 8.2.2)

---

## 10. Ziarno parafinowe — skład i technologia

**Weryfikacja masy:** V = π/4·(5,5²−2,7²)·25,0 = 450,8 cm³; m = 450,8·0,90 = **405,7 g** — deklarowane 415 g implikuje ρ = 0,9205 g/cm³ (autor liczył prawdopodobnie z ρ ≈ 0,92). Przyjąć jedną spójną wartość w bilansie mas i zważyć rzeczywiste ziarno. Uwaga systemowa: O/F ≈ 6 w projekcie wynika z pojemności zbiornika (2,4–2,6 kg / 0,406 kg = 5,9–6,4), nie z optymalizacji — punkt projektowy po rekonsyliacji z zaleceniem SpaceForest to O/F 4,0–4,5 (sekcja 3).

**Rekomendowany skład: parafina rafinowana (punkt krzepnięcia 56–64 °C, preferowany ~64 °C) + 1,0% mas. sadzy technicznej. Nic więcej w pierwszej iteracji.** Sadza (zakres literaturowy 0,2–1%, patent Karabeyoglu US6684624B2) rozwiązuje przegrzewanie wgłębne półprzezroczystej parafiny przy koszcie zerowym (ρ_mix = 1/(0,99/0,90 + 0,01/1,85) = 0,905 g/cm³ → m = 408 g). EVA/PE (poprawa mechaniki, wydłużenie 17% vs 4%) — dopiero jeśli próba statyczna pokaże pękanie/fragmentację; stearyna — nie (obniża temperaturę mięknięcia); aluminium — nie (depozyty Al₂O₃ na gardzieli 13 mm, straty dwufazowe, pył).

**Zaopatrzenie (PL):** Biomus — parafina granulat 25 kg, gatunek 56/58, ~420 zł (**dostępna** — zweryfikowano); granulaty LTP z TopWosk lub bezpośrednio Polwax (LTP 56 H; docelowo LWK64 ~64 °C). **Korekta po weryfikacji faktów: Kerawax 485 25 kg w Krainie Świec ma status „produkt archiwalny" — nie wpisywać tego linku do planu zakupów**; dostępność u innych dystrybutorów sprawdzić przed zamówieniem. Żądać karty z punktem krzepnięcia, zaolejeniem (<0,5–1%) i gęstością partii.

**Technologia:** topienie w łaźni wodnej/płaszczu do 80–95 °C (nigdy otwarty płomień pod naczyniem, nie przegrzewać >120 °C); sadza wprowadzona jako pasta w 90–100 °C, mieszanie do wylania (sedymentacja). **Odlew statyczny pionowy z trzpieniem Ø27** (zbieżność 0,5–1°, środek rozdzielczy) bezpośrednio w liner (karton fenolowy/laminat szklany), który zostaje w silniku; wirówka odpada w pierwszej iteracji (wymagałaby 1820–2580 obr/min: ω = √(N·g/r) dla N = 50–100 g i r = 0,0135 m, i odwirowuje sadzę). Skurcz 13–19% obj. opanować: chłodzenie kierunkowe od dołu (płyta-radiator, boki izolowane), nadlew 15–20% (masa stopu ~0,47 kg/odlew), dolewki co 10–15 min, wolne chłodzenie, trzpień wyciągać przy ~35–40 °C. Liner: przeszlifować P40–P60, podgrzać do 60–70 °C przed zalaniem; ziarno uwięzione osiowo pierścieniami komory wstępnej i dopalania (adhezja drugorzędna). Wyjaśnić przed wykonaniem formy: czy OD 55 ziarna zawiera liner, skoro luz promieniowy do komory ID 57 wynosi 1,0 mm.

**Kontrola jakości = element bezpieczeństwa:** web 14 mm > gardziel 13 mm — oderwany fragment może zatkać gardziel i wywołać skok ciśnienia. Kryteria: masa ±2%, porowatość = 1 − ρ_zmierzona/ρ_teor > 3% = odrzut, bicie portu <0,5 mm, podświetlenie portu latarką, **pierwsze ziarno z serii przeciąć wzdłuż** (najtańsza walidacja; RTG/CT jeśli dostępne). Plan minimalny: 3 odlewy (ofiarne / próba statyczna / zapas). Przechowywanie <30 °C. BHP: woda w gorącym wosku = erupcja; nie gasić wodą (CO2/proszek); sadza — FFP2/FFP3, praca na mokro, uziemione naczynia (IARC 2B, palna chmura pyłu).

Źródła: https://patents.google.com/patent/US6684624B2/en · https://www.sciencedirect.com/science/article/pii/S2212540X18300452 · https://www.researchgate.net/publication/289355615_Manufacturing_Processes_of_Paraffin_Grains_as_Fuel_for_Hybrid_Rocket_Engines · https://sklep.biomus.eu/pl/266-parafina-granulat · https://www.polwax.pl/oferta/produkty-przeznaczone-do-wyrobow-swiecarskich/parafina-ltp-56-h-/6 · https://aspol.info/produkt/polwax-lwk64/

---

## 11. Otwarte pytania i braki danych

**Braki formalne projektu:**
1. **Odpowiedź SpaceForest JEST (23.06.2026): odmowa wykonania zbiornika + sześć uwag technicznych** — wszystkie przeanalizowane i wplecione (sekcje 2a, 3, 4, 6, 9). Nowe pytania z niej wynikające: czy odmowa obejmuje też konsultacje/proof test; czy rada „2,7–2,8 kg" zakładała limit temperatury zbiornika (jaki?) — prosić o doprecyzowanie na piśmie. Parametry przyszłego zbiornika (masa własna, przeloty portów, tolerancje, punkt siłowy odzysku) przechodzą do specyfikacji dla nowego wykonawcy / projektu wykonawczego Al.
2. **Brak repozytorium projektu** — obliczenia autora (skąd O/F = 6, skąd 65 bar, skąd 415 g) są nieodtwarzalne; raport rekonstruuje je z zewnątrz.
3. **Brak wskazanego źródła parafiny** — jedyne zweryfikowane dostępne dziś źródło 25 kg to Biomus; Kerawax 485 (Kraina Świec) archiwalny.

**Decyzje właściciela (blokujące):** architektura ciśnieniowa (blowdown vs doładowanie He — rozstrzyga sens „65 bar", budżet dP wtryskiwacza, TWR ze średniego ciągu, dobór portów); **architektura zbiornika: aluminiowy zbiornik-korpus OD64×2,0 (rekomendowany — kasuje bloker 255 bar, zerowy luz, −0,5 kg, −228 mm; przenosi odpowiedzialność wykonawczą na zakład CNC + własny proof test) vs custom COPV (Techplast/ILOT, szansa niska)**; redefinicja celu ciągu na 600–650 N start (490 N jako dolna obwiednia); zmiana geometrii ziarna (ID 27→30–32) i zapasu N2O (~1,7–1,9 kg) vs świadomy ogon utleniaczowy; wydłużenie kadłuba ~+350–400 mm (zbiornik-korpus) vs +600 mm (zbiornik w rurze) vs skrócenie zbiornika; **budżet masy startowej ≤9 kg albo rewizja celu >5 km**; twardy cel zawodów (IREC 2027 z decyzją do XI 2026 vs EuRoC 2027 za oknem vs ścieżka krajowa); status studencki zespołu.

**Dane do pozyskania:** Techplast/SAFER (Andrychów) — czy podejmą custom COPV OD64×~1700 mm z burst ≥255 bar i portami pod manifold, koszt, termin, minimalna seria; Łukasiewicz-ILOT — czy Centrum Technologii Kosmicznych świadczy wykonanie/nawinięcie zbiornika lotnego lub proof test 127,5 bar z protokołem dla zespołu cywilnego i na jakich warunkach; 2–3 zakłady CNC — wycena zbiornika 6061-T6 z atestem 3.1 i próbą hydrauliczną 127,5 bar z protokołem (≥3 podpisy wg DTEG); SpaceForest — doprecyzowanie zakresu odmowy i założeń rady 2,7–2,8 kg na piśmie; JTW — pełna lista z sekcji 4 (z zastrzeżeniem czystości tlenowej; fallback Swagelok Polska/Parker PL); Intergases — pojemność wodna, gwint (sprzeczność na stronie), syfon, SDS; Linde/Messer — butla z syfonem dla osoby prywatnej/koła; PTR — warunki hybrydy N2O na LRE **+ dostępna długość szyny (potrzeba 9–12 m)**; Race 2 Space — udział zespołu z PL; ESRA — okno entry 2027.

**Niepewności liczbowe do domknięcia:** współczynniki regresji a, n (rozrzut ±30–50% → czasy ±1–2 s, O/F ±0,5) — własny test regresji przy próbie statycznej; strata linii (przyjęto 2 bar — pomiar wodny); współczynnik napełnienia ADR P200 0,68–0,75 kg/l (z pamięci, niezweryfikowany w oficjalnym tekście ADR); przelot d3 portu SAE-6 (~7,5 mm — niepotwierdzony niezależnie; przy zbiorniku toczonym staje się parametrem projektowym); masa sucha ±1 kg (apogeum ±0,8–1 km; budżet ≤9 kg wymaga zamknięcia bilansu mas przed zamrożeniem architektury); spadek EI na złączach (przyjęto 50% — do weryfikacji testem giętnym lub modelem); I_pitch i C_Nα w analizie roll-pitch (przyjęte 5,2 kg·m² i 11/rad — doprecyzować po zamknięciu bilansu mas); daty wszystkich edycji 2027 (ekstrapolacje, potwierdzić jesienią 2026); czy „6800 N" kadłuba obejmuje szok otwarcia spadochronu i połączenia wręga–laminat.

---

## 12. Plan najbliższych kroków inżynierskich (kolejność i zależności)

**Krok 0 (natychmiast, blokuje wszystko): decyzje systemowe właściciela** — (a) architektura ciśnieniowa: doładowanie He do 65 bar (rekomendowane; podnosi też średni ciąg → TWR) czy blowdown; (b) cel ciągu 600–650 N start z profilem malejącym, 490 N jako dolna obwiednia wymiarująca wyrzutnię i TWR; (c) geometria ziarna ID 30–32 + N2O 1,7–1,9 kg (rekomendowane) czy obsłużony ogon; (d) **architektura zbiornika i kadłuba: aluminiowy zbiornik-korpus OD64×2,0 + ~350–400 mm wydłużenia (rekomendowane; L_tot ≈ 2,9 m, L/D ≈ 45, f1 ≈ 24 Hz) vs COPV-w-rurze + 600 mm**; (e) cel zawodów; (f) **budżet masy startowej ≤9 kg albo rewizja celu >5 km**. Bez (a)–(d) nie da się zamknąć specyfikacji zbiornika, linii ani wtryskiwacza.

**Krok 1 (VIII–IX 2026): zbiornik po odmowie SpaceForest — dwie ścieżki równolegle** — (a) zapytania do Techplast/SAFER i Łukasiewicz-ILOT o custom COPV burst ≥255 bar z pełną skorygowaną specyfikacją (dolny port SAE-8, przeloty, manifold górny fill/vent/relief/płytka/przetwornik, masa własna, proof 127,5 bar w zakresie dostawy, tolerancje OD); (b) **równoległy projekt wykonawczy zbiornika Al 6061-T6 OD64×2,0 jako korpusu** (burst 200 bar, ~2,0 kg, dennice gwintowane z o-ringami, bez spawania, punkt siłowy odzysku w dennicy/kołnierzu) + wycena w 2–3 zakładach CNC z atestem 3.1. Decyzja po 2–3 tygodniach — ścieżka Al nie ma pojedynczego punktu zależności od jednego dostawcy. Blokuje: zamówienie zbiornika, bilans mas, symulację lotu.

**Krok 2 (IX 2026): rejestracje i rezerwacje terminów** — Race 2 Space (okno ~IX–X 2026); zapytanie do PTR o LRE **wraz z długością dostępnej szyny (potrzeba 9–12 m)**; decyzja budżetowa IREC do XI 2026 (entry ~15 XII); subskrypcja newslettera EuRoC (okno aplikacji V 2027 bywa 2-tygodniowe).

**Krok 3 (równolegle): obliczenia domykające** — przebieg CEA dla parafina/N2O (c*, γ, optimum przy Pc 30–40 bar, ε 6,05, punkt projektowy O/F 4,0–4,5); projekt wtryskiwacza Dyer/NHNE na minimalne ciśnienie zbiornika; symulacja lotu po domknięciu bilansu mas (w tym drogue/main vs finalna masa sucha; kontrola TWR ze średniego ciągu i prędkości zejścia z szyny); model roll-pitch po zamknięciu I_pitch.

**Krok 4: specyfikacja i zakup linii** — armatura krytyczna u Swagelok Polska/Parker PL (czystość tlenowa z certyfikatem), węże/produkcja na wymiar u JTW po pozytywnych odpowiedziach z listy w sekcji 4; butle Intergases/Linde; następnie zimne przepływy wodą/CO2 i pomiar rzeczywistej straty linii. Blokuje: próbę statyczną.

**Krok 5: ziarna** — zakup 25 kg parafiny (Biomus/TopWosk/Polwax) + sadza; forma (po wyjaśnieniu wymiaru linera); 3 odlewy z pełnym QC; ziarno nr 1 przecięte.

**Krok 6: kampania naziemna (do ~IV 2027, warunek zawodów)** — proof test zbiornika 127,5 bar (hydrauliczny) z protokołem ≥3 podpisów — przy ścieżce Al wykonywany z zakładem CNC lub we własnym zakresie; test tankowania/roztankowania w konfiguracji startowej (≤90 min wg EuRoC RQT-0150); instrumentowana próba statyczna pełnej skali (RQT-0230) z pomiarem regresji (kalibracja a, n); testy naziemne ładunków odzysku (RQT-0520).

**Krok 7: odzysk, awionika i konstrukcja** — zamówienie czasz (Iris 60" Compact + 15" drogue), 2 altimetrów, CATS Vega (jeśli EuRoC), Tender Descender/cutterów (cła i czas dostawy do UE!); nosek z oknem RF (obowiązkowy także przy kadłubie-zbiorniku Al); test wyrywania wręgi/punktu kotwicznego; **przyrząd montażowy stateczników z kontrolą zbieżności <0,1° + żyroskop w telemetrii (limit rolki jako kryterium analizy — wymóg z sekcji 9)**.

**Krok 8: loty** — Meteora IX 2026/2027 (lot niskoenergetyczny odzysku, jeśli konstrukcja gotowa), LRE 2027 (lot >5 km), zawody wg decyzji z kroku 2.

Ścieżka krytyczna: **decyzje (0) → zbiornik ścieżką dwutorową z rekomendacją Al/CNC (1) → linia (4) → próba statyczna (6) → zawody** — dziś nie kupiono ani jednego elementu linii N2O, a kampania statyczna musi być zamknięta do ~IV 2027, by zdążyć na IREC 2027; na EuRoC 2027 zapas jest większy, ale aplikacja (V 2027) wymaga gotowej dokumentacji technicznej wcześniej. Odmowa SpaceForest nie wydłuża ścieżki krytycznej, o ile ścieżka Al/CNC ruszy natychmiast — jej największą zaletą jest brak pojedynczego punktu zależności od jednego dostawcy.