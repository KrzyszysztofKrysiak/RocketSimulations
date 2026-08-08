# AURORA 20K — MASTER DOSSIER (KSIĘGA PROJEKTU)
### Mission Apogee: 22,000 m | Mach 3.3 | Project ZORZA — The Supersonic Workhorse

---

## 1. WIZJA I CELE MISJI (EXECUTIVE SUMMARY)

**Aurora 20K** to najbardziej zaawansowany system w klasie "amatorskiej", osiągający pułapy zarezerwowane dla samolotów szpiegowskich SR-71. Została zaprojektowana tak, aby przy masie startowej mniejszej niż 20 kg dostarczyć precyzyjny ładunek naukowy do górnych warstw stratosfery.

![Aurora Hero](aurora_hero_cinematic_1776383720680.png)

---

## 2. INŻYNIERIA I DYNAMIKA FLOTU

### 2.1 Aerodynamika Naddźwiękowa (Supersonic Transition)
Przy prędkości Mach 3.3, Aurora napotyka ogromne siły oporu falowego i nagrzewanie aerodynamiczne.
*   **Geometria Noska**: Haack O'give (C=0) dla minimalnego dragu przy Mach 1.5 - 3.5.
*   **Szybkość Max**: **1138 m/s**.
*   **Wydatek Utleniacza**: Dynamiczny Blow-down (**0.84 -> 0.63 kg/s**), co pozwala na płynne odejście od wyrzutni i utrzymanie ciągu w rzadkim powietrzu.
*   **Czas spalania ziarna**: **12.0 s** (zgodnie z profilem `aurora20k.json`).

### 2.2 Budżet Masowy (Optimized Carbon)
Stosujemy wyłącznie wysokomodulowy węgiel T700, aby utrzymać masę suchą na poziomie **7.5 kg**.
*   **Kadłub**: Carbon Fiber / Epoxy (1.85 kg).
*   **Zbiornik N2O**: Aluminiowy, optymalizowany (2.45 kg).
*   **Paliwo**: Parafina SP-1a (1.63 kg) + N2O (10.07 kg).

---

## 3. PROCEDURY WYTWARZANIA (TASK-BASED MANUAL)

### **PHASE A: KADŁUB WĘGLOWY (CARBON AIRFRAME)**
**Kontekst**: Przy prędkościach Mach 3+, sztywność skrętna rury jest krytyczna, aby uniknąć flatteru (drgań destrukcyjnych) płetw.

*   **TASK 401: Laminowanie Kadłuba (Vacuum Infusion)**
    *   **Cel**: Minimalizacja ilości żywicy przy zachowaniu wytrzymałości.
    *   **Kroki**: Ułóż warstwy włókna pod kątami +/- 45° dla sztywności, odessaj nadmiar żywicy pompą próżniową.
    *   **QA**: Kontrola masy rury po utwardzeniu — nie może przekroczyć 1.90 kg.

### **PHASE B: CZYSTOŚĆ TLENOWA (OXYGEN SERVICE)**
**Kontekst**: Podtlenek azotu (N2O) przy wysokich ciśnieniach zachowuje się jak silny utleniacz. Każdy ślad oleju w zbiorniku aluminiowym może spowodować samoistny zapłon w trakcie tankowania.

*   **TASK 501: Degreasing (Odtłuszczanie Systemu)**
    *   **Cel**: Bezpieczeństwo chemiczne misji.
    *   **Kroki**: Przepłucz wszystkie aluminiowe rury acetonem o czystości technicznej.
    *   **QA**: Test czystej szmatki — brak jakichkolwiek smug.

---

## 4. ANALIZA PERFORMANSU

![Aurora Sim](aurora_sim_result.png)

*   **Apogeum**: 22,130 m.
*   **Czas Lotu do Apogeum**: 58 s.
*   **Przeciążenie Max**: 11.2 G.

---

## 5. STRATEGIA BIZNESOWA (SPONSORING)
Aurora to idealny projekt pod kątem marketingu "Speed & Altitude". 
*   **Koszt misji**: **$3,000 USD**.
*   **Partnerzy**: Poszukiwani producenci kompozytów oraz firmy z sektora Hi-Tech. Logo na kadłubie 100mm będzie doskonale widoczne na filmach z kamery on-board na granicy atmosfery.

---

## 6. DOWÓD MATEMATYCZNY I DYNAMIKA SPALANIA
Dla weryfikacji inżynierskiej pułapu 22km, kluczowe jest wykazanie stabilności spalania przez założone **12 sekund**.
Wykorzystujemy prawo regresji dla parafiny SP-1a:
$$\dot{r} = a \cdot G_{ox}^n$$

Parametry przyjęte w symulacji (`config/engine_profiles/aurora20k.json`):
- $a = 9.39 \cdot 10^{-5}$
- $n = 0.5$
- Masa paliwa: $1.63\text{ kg}$ (przy $L=600\text{mm}$)

Dzięki dużej gęstości strumienia utleniacza ($G_{ox}$) na starcie, rakieta szybko opuszcza wyrzutnię, a malejący wydatek w fazie blow-down jest kompensowany przez rosnącą powierzchnię portu spalania, co stabilizuje ciśnienie w komorze i pozwala na precyzyjne osiągnięcie pułapu operacyjnego.

---
**Project ZORZA — Inżynierska Księga Master**
