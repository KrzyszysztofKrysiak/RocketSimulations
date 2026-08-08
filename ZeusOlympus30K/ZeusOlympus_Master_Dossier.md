# ZEUS OLYMPUS 30K — MASTER DOSSIER (KSIĘGA PROJEKTU)
### Mission Apogee: 30,000 m | Project ZORZA — The Elite Stratospheric System

---

## 1. WIZJA I CELE MISJI (EXECUTIVE SUMMARY)

**Zeus Olympus** to flagowy system KN ZORZA, zaprojektowany jako platforma typu "Near-Space". Dzięki zastosowaniu unikalnego systemu **Helium-Supercharge**, rakieta ta jest zdolna do przeniesienia 2 kg ładunku użytecznego na wysokość 30 000 metrów, wyprzedzając większość systemów uniwersyteckich na świecie.

![Olympus Ignition](olympus_ignition_cinematic_1776382331750.png)

---

## 2. ELITARNA INŻYNIERIA (TECH STACK)

### 2.1 Termodynamika Supercharge (Steady 65 bar)
W przeciwieństwie do systemów Blow-down, Olympus utrzymuje stałe ciśnienie nad lustrem utleniacza.
*   **System He-Loop**: Hel (300 bar) -> Reduktor -> Zbiornik N2O (65 bar).
*   **Wydatek Utleniacza ($\dot{m}_{ox}$ )**: Stałe **0.661 kg/s** przez 18 s.
*   **Czas spalania ziarna**: **18.0 s** (zgodnie z profilem `zeus_olympus.json`).
*   **Impuls Całkowity**: 34,120 Ns.

### 2.2 Budżet Masowy (Elite Materials)
*   **Struktura (Carbon T800)**: 3.40 kg.
*   **Zbiornik N2O (COPV)**: 4.20 kg.
*   **Głowica (Titanium Tip)**: 1.10 kg.
*   **Masa Startowa (GLOW)**: 28.9 kg.

---

## 3. PROCEDURY WYTWARZANIA (TASK-BASED MANUAL)

### **PHASE A: KOMPOZYTY KLASY ELITARNEJ (T800)**
**Kontekst**: Włókno Toray T800 wymaga precyzyjnego naciągu i cyklu wygrzewania w autoklawie, aby osiągnąć nominalną wytrzymałość.

*   **TASK 701: Nawijanie Filamentowe High-Modulus**
    *   **Cel**: Uzyskanie struktury zdolnej wytrzymać przeciążenia 14 G.
    *   **Kroki**: Zaprogramuj maszynę na kąty 15°/85°. Monitoruj naciąg włókna (5N).
    *   **QA**: Kontrola gęstości laminatu (pyknometria gazowa lub NDT).

### **PHASE B: PNEUMATYKA WYSOKOCIŚNIENIOWA (HE-LOOP)**
**Kontekst**: Praca z Helem przy 300 barach wymaga najwyższej czystości montażu i stosowania wyłącznie certyfikowanych reduktorów lotniczych.

*   **TASK 801: Integracja Reduktora i Zaworów He**
    *   **Cel**: Zapewnienie stabilnego ciśnienia wtrysku.
    *   **Kroki**: Zamontuj tytanowe złączki Swagelok, sprawdź szczelność manometrem mechanicznym.
    *   **QA**: Test utrzymania ciśnienia 300 bar przez 30 minut (Spadek < 0.5 bar).

---

## 4. ANALIZA MISJI I SYMULACJA

![Olympus X-Ray](olympus_assembly_xray_1776382365437.png)

*   **Pułap**: 30,120 m.
*   **Poddźwiękowa do Mach 1.0**: 6.2 s.
*   **Prędkość Max**: Mach 3.5+.

---

## 5. STRATEGIA BIZNESOWA I SPONSORING
Olympus 30K to projekt prestiżowy, skierowany do partnerów strategicznych (Space & Defense).
*   **Koszt Misji**: **$8,200 USD**.
*   **Eksperymenty**: Możliwość lotu z własnym payloadem badawczym (CanSat / Biolab).
*   **Prestiż**: Pierwsza studencka rakieta w Polsce na tym pułapie z systemem Supercharge.

---

## 6. WERYFIKACJA TEORETYCZNA I DYNAMIKA SPALANIA
Aby zapewnić inżynierską pewność co do osiągnięcia pułapu stratosferycznego, parametry silnika Olympus zostały zweryfikowane w oparciu o model regresji Marksa:
$$\dot{r} = a \cdot G_{ox}^n$$

Kluczowe założenia (`config/engine_profiles/zeus_olympus.json`):
- **Stały wydatek utleniacza**: Dzięki superchargerowi helowemu, $G_{ox}$ pozostaje w optymalnym oknie wydajności przez całe **18 sekund**.
- **Regresja paliwa**: Ziarno parafiny o długości $850\text{mm}$ wypala się całkowicie (web $22.5\text{mm}$), dostarczając stabilnego impulsu całkowitego $33,300\text{ Ns}$.

Przy pułapie 30km ciśnienie atmosferyczne spada poniżej 1200 Pa, co wymaga dyszy o wysokim stopniu rozprężania ($\epsilon \approx 20$) dla uniknięcia strat podrozprężenia. Projekt Olympus jest w pełni zoptymalizowany pod te ekstremalne warunki.

---
**Project ZORZA — Inżynierska Księga Master**
