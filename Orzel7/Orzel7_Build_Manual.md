# ORZEŁ 7: PROCEDURY OPERACYJNE (TASK-BASED MANUAL)
### CEL: 7,000 M | KOMORA: DURALUMINIUM PA6/PA9 | KADŁUB: ALUMINIUM 6061

---

## 1. BUDŻET MASOWY I MATERIAŁY (FINAL — DURAL EDITION)

| Komponent | Masa (kg) | Materiał |
| :--- | :--- | :--- |
| **P1** Motor Case (Komora Spalania) | 1.50 | **Duraluminium PA6/PA9** (Rura 50x3mm) |
| **P2** Caps / Nozzle Holder | 1.20 | Duraluminium PA6 / Grafit gęsty |
| **P3** Airframe / Fins | 2.50 | Aluminium 6061 / Nakładki z blachy Al |
| **P4** Recovery / Avionics | 1.10 | Spadochron 1-stopniowy / EasyMini |
| **P5** Liner termiczny | 0.15 | Fenol / Gruba tuba papierowa |
| **POJEMNOŚĆ PROP.** | 2.67 | Parafina SP-1a (0.304 kg) + N2O (2.366 kg) |
| **SUMA (DRY)** | **6.45** | **FOS 2.8 (Dural 60 bar verified)** |

> **Uwaga termiczna**: Duraluminium PA6/PA9 ma temperaturę topnienia ~580°C — znacznie poniżej temperatury gazów spalinowych (~3100 K). **Liner fenolowy (min. 3mm)** jest absolutnie konieczny, aby chronić ścianki komory przed ablacją.

---

## Faza A: PRODUKCJA SILNIKA (MOTOR MANUFACTURING — DURAL)

### **Kontekst Inżynierski**
Komora spalania z duraluminium PA6/PA9 oferuje masę ok. **3× mniejszą niż stal** przy porównywalnej wytrzymałości mechanicznej (Rm ~500 MPa dla PA9). Kluczowym wyzwaniem jest precyzyjna obróbka — duraluminium wymaga ostrych narzędzi i chłodzenia cieczą, aby uniknąć zadziorów w rowkach O-ringów, które zniszczyłyby uszczelnienie.

### **TASK 101: Obróbka Korpusu Silnika (Dural)**
*   **Cel**: Przygotowanie lekkiego, precyzyjnie wytoczonego korpusu komory spalania.
*   **Materiały**: Rura duralowa PA6/PA9 Ø50x3mm, Tokarka CNC, Chłodziwo do aluminium, Noże do rowków.
*   **Kroki**:
    1.  Odetnij rurę na długość **L=260mm**. Używaj piły z drobnymi zębami (drobny skok, zakaz piły tarczowej bez chłodzenia).
    2.  Wytocz czoła rury z prostopadłością **±0.05mm** (ważniejsze niż przy stali — aluminium nie wybacza).
    3.  Wywiercaj 12 otworów co 30° pod **śruby M4** (stal nierdzewna, klasa 8.8 — nie stalowe metryczne, bo galwaniczna korozja!).
    4.  Przetocz rowki pod O-ringi w denku (głębokość rowka: 1.8mm dla O-ring Ø3mm, tolerancja ±0.05mm).
*   **Walidacja (QA)**: Rowki muszą być gładkie, bez zadziorów. Sprawdź wziernikiem lub palcem. Śruby M4 SS muszą wchodzić z umiarkowanym oporem.

### **TASK 102: Montaż Linera Termicznego**
*   **Cel**: Izolacja cieplna ścianki duralowej przed gazami spalinowymi (T_gas ~3100 K).
*   **Materiały**: Rura fenolowa lub gruba rura papierowa (wall ~3mm), Klej do wysokich temperatur (Araldite 2011 lub ceramiczny).
*   **Kroki**:
    1.  Przytnij liner na długość **L=200mm** (tyle co ziarno parafiny).
    2.  Naklej liner wewnątrz duralowej rury — równomiernie, bez powietrznych pęcherzy.
    3.  Pozostaw do polimeryzacji 24h w temperaturze pokojowej.
*   **Walidacja (QA)**: Liner musi siedzieć pewnie — próba wyciągnięcia ręcznie musi zakończyć się niepowodzeniem.

### **TASK 103: Wykonanie Denek i Gniazd O-Ring**
*   **Cel**: Stalowe denka (zamek) do lekkiej, duralowej rury — montaż hybrydowy.
*   **Materiały**: Wałek ze stali nierdzewnej A2-70 lub wałek duralowy PA9, Tokarka, Nóż do rowków.
*   **Kroki**:
    1.  Wytocz **denko górne** z kanałem wlotowym N2O (otwór Ø3.5mm — dysza wtryskiwacza).
    2.  Wytocz **denko dolne** z gniazdem pod dyszę grafitową.
    3.  Na każdym denku wykonaj 2 rowki pod O-ringi Viton (90 ShA).
    4.  Pasowanie denka do rury: **H7/g6** (suwliwe — wchodzi ręcznie, bez luzu).
*   **Walidacja (QA)**: Zero luzu bocznego po wsunięciu denka. TASK 302 (test szczelności) jest ostatecznym testem.

---

## Faza B: PALIWO I CHEMIA (GRAIN & CHEMISTRY)

### **Kontekst Inżynierski**
Parafina SP-1a to paliwo kriotermiczne — podczas odlewania kurczy się o **5 do 15%** objętościowo. Jeśli pęcherzyki powietrza zostaną uwięzione w ziarnie, spalanie stanie się nieregularne i może spowodować skokowy wzrost ciśnienia w duralowej komorze powyżej progu FOS.

### **TASK 201: Odlewanie Ziarna Parafiny (L-200)**
*   **Cel**: Uzyskanie monolitycznego, bezkraterowego ziarna paliwa o wadze **304g ±10g**.
*   **Materiały**: Parafina SP-1a, Łaźnia wodna (garnek z wodą, max 80°C), Trzpień ze stali Ø20mm, Liner papierowy.
*   **Kroki**:
    1.  Rozpuść parafinę w łaźni wodnej — **nie stosuj otwartego ognia** (palność!). Temperatura masy: 70-80°C.
    2.  Ustaw liner pionowo i wycentruj trzpień Ø20mm przy użyciu centratora z drutu.
    3.  Wlej parafinę powoli, unikając turbulentatcji (pęcherze!). Wypełniaj do samej góry — skurcz spowoduje wklęśnięcie.
    4.  Po 2h dolej parafinę uzupełniającą. Chłodź powoli (min. 12h), **nie przyspieszaj wody lodowej** — gradientowe chłodzenie powoduje pęknięcia.
*   **Walidacja (QA)**: Ziarno musi mieć gładką, cylindryczną powierzchnię kanału wewnętrznego i spójne, błyszczące czoła. Waga: **304g ±10g**. Brak żadnych widocznych pęknięć lub kawern.

---

## Faza C: MONTAŻ I WERYFIKACJA (ASSEMBLY & TEST)

### **TASK 301: Montaż Uszczelnień i Denek**
*   **Cel**: Finalne zamknięcie komory spalania z zachowaniem szczelności 60 bar.
*   **Materiały**: O-ringi Viton 90 ShA (2 sztuki/denko), Smar silikonowy bez mineralnych olejów, Klucz imbusowy, Smar Molykote 111.
*   **Kroki**:
    1.  Oczyść rowki O-ringów acetonem i osusz przed montażem.
    2.  Nałóż cienką, równą warstwę smaru Molykote 111. Nie stosuj smarów naftowych — reaktywność z N2O!
    3.  Osadź O-ringi w rowkach bez skrętów (skręcony O-ring jest przyczyną numer 1 nieszczelności).
    4.  Wsuń denko ruchem obrotowym (½ obrotu) i zabezpiecz **12 śrubami M4 SS** momentem **5 Nm**.
*   **Walidacja (QA)**: Brak widocznych uszkodzeń ani wycisków na O-ringach po montażu.

### **TASK 302: Test Szczelności (Pneumatyczny)**
*   **Cel**: Certyfikacja wytrzymałości układu bez ryzyka explosion testu na N2O.
*   **Materiały**: Butla z azotem (N2) lub kompresor CO2, Reduktor do 15 bar, Woda mydlana / Snoop Leak Detector.
*   **Kroki**:
    1.  Podaj ciśnienie **10 bar** azotu (azot jest bezpieczny — N2O nie!).
    2.  Spryskaj wszystkie złącza, śruby i powierzchnie denek płynem do wykrywania przecieków.
    3.  Obserwuj **min. 60 sekund** — zero bąbelków = certyfikat szczelności.
*   **Walidacja (QA)**: **ZERO BĄBELKÓW** przez 60s przy 10 bar. Każdy wyciek oznacza powrót do Task 301 i wymianę O-ringów.

---
**Project ZORZA — Duraluminium Motor Edition**
