# Aurora 1: Suborbitalny Pojazd Celowy (Apogeum 20 km)

## Skrót Projektu: /aurora

## 1. Wstęp
Model Aurora 1 to dedykowana inżynieryjnie konstrukcja celująca w lot na krawędzi atmosfery (20km pułapu = ok. 65 tys. stóp). Wymaga porzucenia jakichkolwiek konstrukcji dziedziczonych z niższych lotów, skupiając się na absolutnej redukcji oporu czołowego oraz skali wagowej ("Sterylne optymalizacje").

## 2. Podział architektoniczny narzucony przez pułap 
1. **Minimum Diameter Architecture:**
   Ze względów na wykładniczy przyrost oporu (Drag Force, skalujący się z kwadratem prędkości $v^2$) w trakcie przebywania i opuszczania tropsfery (gęstej warstwy do ok. 10km), rakieta ma być wybudowana w oparciu o profil Minimum Diameter (średnica mierzona jest wyłącznie na najgrubszym elemencie niezbędnym do działania - zewnętrznej ściance silnika z włókna węglowego). Ciasne dopasowanie niweluje frontalną płytę uderzeniową (Frontal Area). Awionika zintegrowana kaskadowo nad zespołem napędowym.
2. **COPV (Composite Overwrapped Pressure Vessel):**
   Wykorzystanie ubrań z włókien węglowych dla zbiornika operacyjnego utleniacza oraz układów komory kompresyjnej. Podbija to niesamowicie "Mass Fraction" (iloraz wagi masy gotowej do wagi pustej ramy po zrzucie), niezbędny do pokonania ogromnego dystansu ze stałą opornością balistyczną i pokonania gravity drag.
3. **Dysza "Altitude Compensated" (zwiększony $\epsilon$):**
   Praca silnika kończy się w znacznie rzadszych warstwach atmosfery, tym samym optymalny Area Ratio $\epsilon = A_{exit} / A_{throat}$  będzie radykalnie większy ze względu na drastyczne załamanie backpressure w wyższych pułapach.
4. **Target Thrust-to-Weight (TWR):**
   Około 5-7 przy wyrzucie ze statywu launchera. Wymagane ze względu na stabilność lotu w locie niekierowanym nad ziemią oraz jak największej minimalizacji Gravity Losses. Rakieta spędza dużo mniej czasu tracąc delta V powolnym uniesieniem się (niski stosunek T/W = dużo energii stracone tylko dla zawiśnięcia z wektorem 1 G na dole).

## 3. Przeznaczenie Systemów Pokładowych 
W projekcie zaaplilkowano systemy podwójnych zrzutów drogowych (*Dual Deployment* - pierwszy przy detekcji pułapu / apogeum dla minimalizacji promienia zejścia rakiety) oraz wyrzutu spadochronu ostatecznego bazującego na masie pustej układu z symulatora wyliczonego do siły na linkach nośnych. Do pokładów awioniki zintegrowane jest też serwo utleniacza w algorytmie **Active Control**. 

Do obliczeń przewidywania obciążenia Max-Q niezbędny jest `AuroraFlightSim` do wirtualnego profilowania wektora ciągu z obciążeniem powietrznym.
