# ZORZA System — Log Technologii i Założeń Fizycznych
Ten plik opisuje "dlaczego" stosujemy konkretne rozwiązania techniczne, które są danymi wejściowymi dla modeli matematycznych.

---

## 1. TERMODYNAMIKA TANKOWANIA (N2O)

### 1.1 Koc Grzewczy (Heating Blanket)
*   **Technologia:** Elektryczny koc grzewczy owinięty wokół butli utleniacza na wyrzutni.
*   **Uzasadnienie:** Podniesienie temperatury $N_2O$ do **30°C** (303.15 K).
*   **Fizyka:** Zgodnie z prawem par nasyconych (Vapor Pressure Curve), podniesienie temperatury pozwala kontrolować ciśnienie początkowe w butli (ok. 63 bar dla 30°C).
*   **Cel:** Stabilny i powtarzalny przepływ masowy ($\dot{m}_{ox}$) niezależnie od temperatury otoczenia. Bez koca, w zimny dzień (np. 10°C), ciśnienie spadłoby do ~40 bar, co uniemożliwiłoby start naddźwiękowy.

---

## 2. INŻYNIERIA MATERIAŁOWA

### 2.1 Stop Aluminium 6082-T6 (Anticorodal)
*   **Wybór:** Zastąpienie ogólnego "duralu" precyzyjnym stopem 6082-T6.
*   **Uzasadnienie:** Najlepszy stosunek wytrzymałości do masy przy zachowaniu dobrej skrawalności i odporności korozyjnej na produkty spalania.
*   **Granica Plastyczności ($\sigma_y$):** Przyjęto 270-290 MPa dla obliczeń Safety Factor (SF).

### 2.2 Liner Fenolowy (Izolacja Termiczna)
*   **Technologia:** Rura z laminatu papierowo-fenolowego o grubości **2.0 mm**.
*   **Fizyka:** $N_2O$ i parafina palą się w temp. ok. 3100 K. Aluminium traci właściwości strukturalne powyżej 200°C (473 K). 
*   **Zasada:** Liner działa jako izolator ablacyjny. Dzięki grubości 2.0 mm średnica zewnętrzna ziarna wynosi **53.0 mm** (przy ID komory 57.0 mm).
*   **Cel Stoichiometryczny:** Projekt celuje w **O/F = 6.5 - 7.0**. Zapewnia to całkowite spalanie parafiny (brak czarnego dymu) i maksymalną temperaturę gazów. Uzyskano to poprzez optymalizację długości ziarna do **175 mm**.

---

## 3. GEOMETRIA I AERODYNAMIKA

### 3.1 Średnica 60mm (Standard ZORZA)
*   **Uzasadnienie:** Przyjęto średnicę rury 60mm (ścianka 1.5mm) jako standard, aby umożliwić stosowanie seryjnych pierścieni prowadzących i stateczników.
*   **Coupling:** Średnica butli powinna być identyczna ze średnicą silnika, aby stworzyć gładki kadłub (Ogive-to-Cylinder transition) i zminimalizować opór falowy ($C_d$ naddźwiękowy).

---

## 4. BEZPIECZEŃSTWO I STABILNOŚĆ (Safety)

### 4.1 Poduszka Gazowa (Ullage)
*   **Zasada:** Objętość zbiornika (7.5 L) jest znacznie większa niż objętość cieczy (3.9 L).
*   **Uzasadnienie:** Większy zapas fazy gazowej działa jak "akumulator ciśnienia". Sprawia to, że ciśnienie wtrysku spada powoli.
*   **Zapobieganie:** Chroni to przed zjawiskiem *Combustion Instability* (chugging), które występuje, gdy różnica ciśnień ($\Delta P$) między butlą a komorą spadnie poniżej 15-20%. Stabilne $\Delta P$ to najlepsza bariera przeciwko cofnięciu się płomienia do butli.

### 4.2 Impuls Całkowity i Stoichiometria
*   **Fizyka:** Impuls całkowity ($I_{tot} \approx 4200\text{ Ns}$) jest determinowany przez masę propelentów (3.35 kg).
*   **Zbalansowanie:** Wybrano czas pracy ok. **5.0 s** i ciąg rzędu **850-1000 N**. Jest to optymalny balans dla dyszy 16 mm, który pozwala utrzymać bezpieczną różnicę ciśnień (Delta-P > 6 bar) przy butli 8 L, jednocześnie gwarantując całkowite spalanie paliwa.
