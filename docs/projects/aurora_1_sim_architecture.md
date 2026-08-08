# Architektura Symulacji i Modelowania Lotu: Aurora 1
Ten dokument nakreśla strukturę nowego silnika lotu 1D stworzonego dla osiągnięcia wektora 20 kilometrów nad Ziemią i połączenia go z wiodącym systemem spalania.

## 1. Topologia Symulatora (Moduły)
Symulator rakiety suborbitalnej został oparty na strukturach trójskładnikowych:
- **`hybrid_engine.py` / `active_control.py`:** Znana logika i profil O/F układająca ciąg na osi w czasie wprost z zaimplementowanego układu "CEA Engine".
- **`flight_dynamics.py` [NOWE]:** Maszyna całkująca na w przestrzeni 1D (Pion) rozwiązująca siły działające na kadłub i porywająca wyjście F(t).
- **`aerodynamics.py` [NOWE]:** Przeliczniki środowiskowe odnajdujące lokalną szybkość Mach i gęstość ISA powietrza w wektorze $h$.

## 2. Pętle Zależności Lotu
System będzie wykonywał operację w dwóch fazach "Krótkiej" i "Długiej" (Powered / Coast Phase). We wczesnym interwale ułamkowym ($dt \approx 0.01\text{s}$) obciążona zostaje komora ciągu. W każdej tury wypluta masa Delta obniża $M_{total}$ rakiety i odrzuca popęd. Resztę równania bilansuje grawitacja i $Drag$ przy bardzo dużej szybkości wczesnego wzniosu.
W rejonie uciszenia (Burnout/Coast Phase - ok. >10 sekundy w zależności od profilu $n$), modelowanie matematyczne dyszy jest odcinane (zostaje opór tarcia na wietrze i odciąg do zera balistycznego).

## 3. Zmienne Wejściowe (Target Profile Inputs)
*   **Waga Sucha ($M_{dry}$):** Suma wagi kadłuba COPV, elektroniki, złączy i silnika. Obliczana przez zważenie gotowego pojazdu na szalkach.
*   **Waga Mokra ($M_{wet}$):** Masa startowa z zatankowaną burtą (N2O/Parafina).
*   **Wsp. Opór Czołowy $C_d(M)$ i Średnica:** Powierzchnia czołowa ($A_{ref}$) od frontu nosa oraz zgrubny estymator sił szkodliwych ze skokiem podczas przekraczania prędkości Transsonicznych w przedziale Mach 0.8-1.2.
*   **Krzywa $F(t)$ (Dynamic Data):** Dostarczana klatka po klatce przez `ActiveControlEngine`, na którą w Aurora jest uwarunkowane ciśnienie rozprężania zewnętrznego w rosnącym pułapie $P_{amb}(h)$.

## 4. Architektura ANSYS w tle dla optymalizującego CFD
Wyniki odlotu stanowią dane wejściowe dla złącza napisanego w pakiecie PyAnsys, symulującego opory powietrza na bryle stałej i sprawdzającego czy założenia $C_d$ narzucone do całkującego symulatora były optymalnie blisko wartości ze zmodyfikowanego Navier–Stokes'a wokół nosa z Mach 2.0.
