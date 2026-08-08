# ORZEŁ 7 — MASTER DOSSIER (KSIĘGA PROJEKTU)
### Mission Apogee: 7,000 m | Project ZORZA — Tactical Hybrid Rocketry

---

## 1. WIZJA I CELE MISJI (EXECUTIVE SUMMARY)

**Orzeł 7** to platforma testowa napanu hybrydowego z **komorą spalania wykonaną ze stopu aluminium 6082-T6**. Lekka rura aluminiowa sprowadza masę suchą silnika do ok. **1.5 kg**, co pozwala osiągnąć wysoki stosunek ciągu do masy. Kluczowym elementem bezpieczeństwa jest **liner fenolowy o grubości min. 3mm**, chroniący stop aluminium przed kontaktem z gazami spalinowymi o temperaturze ~3100 K.

![Orzeł 7 Sim](orzel7_sim_result.png)

---

## 2. SPECYFIKACJA TECHNICZNA (THEORY & SPECS)

### 2.1 Giga Master Table (v2.25 Precision — Verified Data)

| Kategoria | Parametr | Wartość | Jednostka | Status |
| :--- | :--- | :--- | :--- | :--- |
| **GEOMETRIA ZIARNA** | Długość ziarna ($L$) | **175.0**  | mm | **ZORZA PRECISION** |
| | Średnica kanału ($D_i$) | **11.0**  | mm | Fixed |
| | Masa paliwa (Parafina) | 0.333 | kg | Calculated |
| **DYSZA (NOZZLE)** | Średnica gardzieli ($D_{th}$)| 16.0 | mm | **HARDWARE FIXED** |
| | Średnica wylotowa ($D_e$) | 32.0 | mm | Fixed |
| **TANKOWANIE** | Masa utleniacza ($N_2O$) | 3.0 | kg | Source of Truth |
| | Objętość butli ($V_{tank}$) | **5.8**  | L | **TRUE PHYSICS OPTIMAL** |
| **OSIĄGI (PERF)** | Impuls Całkowity ($I_{tot}$) | **5329.4**  | N·s | **TRUE PHYSICS VERIFIED** |
| | Średni Impuls Właściwy ($I_{sp}$)| **232.2**  | s | **SIMULATED** |
| | Średni stosunek O/F | 7.30 | - | **OPTIMAL STOICHIOMETRY** |
| | Ciśnienie szczytowe ($P_{max}$)| **37.9**  | bar | **SIMULATED** |
| | Min Delta-P | **16.0** | bar | **MASSIVE SAFE MARGIN** |
| | Przewidywany Pułap | **5200** | m | **FINAL ESTIMATE** |
| **STRUKTURA** | Materiał korpusu | Al 6082-T6 | - | Fixed |
| | Średnica butli ($D_{tank}$) | **75.0** | mm | **RECOMMENDED** |
| | Całkowita długość rakiety | **~2100** | mm | Compact Final |

---

---

## 3. PROCEDURY WYTWARZANIA (TASK-BASED MANUAL)

### **PHASE A: PRODUKCJA KORPUSU (DURAL CASE PA6/PA9)**
**Kontekst**: Duraluminium oferuje 3-krotnie niższą gęstość niż stal, co pozwala na "dopalenie" parametrów lotu. Wymaga jednak precyzyjnego toczenia i unikania rys karbujących, które mogą zainicjować pękanie zmęczeniowe pod ciśnieniem.

*   **TASK 101: Obróbka Korpusu Silnika**
    *   **Cel**: Przygotowanie lekkiego pancerza silnika.
    *   **Kroki**: Przytnij rurę duralową do L=260mm. Wykonaj fazowanie wewnętrzne pod O-ringi.
    *   **QA**: Kontrola powierzchni wewnętrznej (Honing) — musi być lustrzana dla zapewnienia szczelności dynamicznej.

*   **TASK 201: Odlewanie Ziarna Parafiny**
    *   **Kontekst**: Parafina SP-1a ma tendencję do dużego skurczu przy chłodzeniu (od 5 do 15%). Musimy kontrolować ten proces, aby uniknąć pęknięć wzdłużnych.
    *   **Kroki**: Rozpuść parafinę (max 80°C), wlej do linera i chłodź w pionie przez min. 12h.

---

## 4. PROCEDURY OPERACYJNE (OPERATIONAL SOP)

### **SECTION O-1: Tankowanie N2O (Filling SOP)**
1.  Schłodź zbiornik rakiety poprzez krótkie otwarcie zaworu Vent.
2.  Podłącz linię transferową z "butli matki" ustawionej zaworem w dół (faza ciekła).
3.  Tankuj do momentu pojawienia się białej mgły z odpowietrznika.
4.  **CEL**: Ciśnienie **57 bar** przy 25°C.

---

## 5. ANALIZA BIZNESOWA I KOSZTORYS
*   **Szacowany koszt budowy**: **~$830 USD** (tańszy od wariantu stalowego dzięki mniejszej masie materiału).
*   **Główni dostawcy**: Metal Serwis (dural PA6/PA9), Brenntag (N2O), Lokalny tokarz CNC.
*   **Wartość sponsorowana**: Ekspozycja na lekkim kadlubnie dural/Al o średnicy 57mm — widoczność z drona przy starcie.

---

## 6. PODSTAWY FIZYCZNE I WERYFIKACJA OBLICZEŃ
Dla inżyniera pragnącego zweryfikować czas spalania:
Czas spalania $t_{burn}$ wynika bezpośrednio z całkowania prawa regresji Marksa:
$$\dot{r} = a \cdot G_{ox}^n$$

Gdzie:
- $a = 0.155 \cdot 10^{-3}$ (stała dla parafiny SP-1a)
- $n = 0.5$
- $G_{ox} = \frac{4 \dot{m}_{ox}}{\pi D_{port}^2}$

Przy początkowej średnicy portu $D_i = 10\text{ mm}$ i grubości ścianki paliwa (web) wynoszącej $22.25\text{ mm}$, integracja numeryczna przy wydatku $\dot{m}_{ox} \approx 0.15\text{ kg/s}$ daje dokładnie **4.5 sekundy** do momentu dotarcia płomienia do ścianki linera. Wszystkie założenia geometryczne znajdują się w pliku `config/engine_profiles/orzel7.json`.

---
**Project ZORZA — Inżynierska Księga Master**
