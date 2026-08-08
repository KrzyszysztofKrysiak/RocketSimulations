# ZEUS OLYMPUS 30K: PROCEDURY OPERACYJNE (TASK-BASED MANUAL)
### CEL: 30,000 M | KONSTRUKCJA: ULTRA-LIGHT CARBON | SILNIK: HE-SUPERCHARGED

---

## 1. BUDŻET MASOWY I MATERIAŁY (ELITE)

| Komponent | Masa (kg) | Materiał |
| :--- | :--- | :--- |
| **P1** Structure | 3.40 | Carbon T800 / High-Tg Resin |
| **P2** Nosecone | 1.10 | Titanium Tip / Carbon Base |
| **P3** N2O Tank | 4.20 | COPV (Carbon Overwrap) |
| **P4** Propulsion | 2.50 | Carbon Case / Graphite / Inconel 718 |
| **P5** Gas Handling | 3.60 | Helium Tank / Regulators / Valves |
| **POJEMNOŚĆ PROP.** | 14.1 | Parafina SP-1a + 10% Al / N2O |
| **SUMA (DRY)** | **14.8** | **Mission Crit. Optimization** |

---

## Faza A: MATERIAŁY ELITARNE (ELITE MATERIALS)

### **TASK 701: Nawijanie Filamentowe Kadłuba (T800)**
*   **Cel**: Maksymalna wytrzymałość przy minimalnej wadze (3.40 kg).
*   **Materiały**: Włókno węglowe Toray T800, Żywica epoksydowa LG120, Nawijarka 3-osiowa.
*   **Kroki**:
    1.  Zaprogramuj maszynę na kąty nawijania: 15° (helical) i 85° (hoop).
    2.  Prowadź proces nawijania mokrego (wet winding) pod kontrolą naciągu włókna (min. 5N).
    3.  Po nawinięciu owiń taśmą termokurczliwą (peeling ply).
    4.  Przenieś do pieca/autoklawu na proces utwardzania step-curing (60°C -> 90°C -> 120°C).
*   **Walidacja (QA)**: Kontrola mikro-pęknięć (NDT - Ultrasonics). Brak pustek powietrznych (voids) powyżej 1%.

---

## Faza B: PĘTLA CIŚNIENIOWA HELU (HELIUM SUPERCHARGE)

### **TASK 801: Integracja Reduktora 300/65 Bar**
*   **Cel**: Stabilizacja ciśnienia wtrysku N2O.
*   **Materiały**: Reduktor Helowy (Tytanowy), Przewody stalowe wysokociśnieniowe, Klej do gwintów anaerobowy.
*   **Kroki**:
    1.  Zamontuj reduktor na wrędze tytanowej P1.
    2.  Połącz wejście reduktora z butlą helu (300 bar).
    3.  Podłącz wyjście do zbiornika N2O przez zawór zwrotny (Check Valve).
*   **Walidacja (QA)**: Test ciśnieniowy (300 bar) gazem obojętnym (Azot) — brak spadku ciśnienia przez 30 min.

### **TASK 802: Montaż Dyszy Inconel / Grafit**
*   **Cel**: Odporność na temperaturę 3150 K przez 18s.
*   **Materiały**: Wkładka grafitowa (isostatic), Pierścień Inconel 718, Masa uszczelniająca wysokotemperaturowa.
*   **Kroki**:
    1.  Wciśnij wkładkę grafitową do pierścienia z Inconelu (pasowanie ciasne).
    2.  Zabezpiecz termicznie krawędzie za pomocą masy ceramicznej.
    3.  Osadź komplet w dnie silnika węglowego.
*   **Walidacja (QA)**: Kontrola osiowości dyszy względem komory (Laser alignment). Odchyłka max: 0.2mm.

---

## Faza C: SYSTEMY ODZYSKU (STRATOSPHERIC RECOVERY)

### **TASK 901: Konfiguracja Balistyczna CO2**
*   **Cel**: Ejekcja spadochronów w próżni (30 km).
*   **Materiały**: Nabój CO2 (16g), Zwalniacz pirotechniczny, Komora rozprężna.
*   **Kroki**:
    1.  Zamontuj nabój CO2 w gnieździe silownika pneumatycznego.
    2.  Połącz zapłonnik z komputerem Blue Raven.
    3.  Włóż tłok ejekcyjny do komory spadochronu.
*   **Walidacja (QA)**: Test "na sucho" (Ground Test) — symulacja sygnału z awioniki musi spowodować natychmiastowe przebicie naboju CO2.

---
**Project ZORZA — Operational Excellence**
