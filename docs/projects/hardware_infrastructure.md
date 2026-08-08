# Wektor Sprzętowo-Programowy: Infrastruktura

## 1. Zarys Główny
Dział badawczo-rozwojowy zakłada transfer platform programistycznych testowanych w mniejszej skali (/orzel) bezpośrednio na platformy orbitalne (/aurora). Minimalizuje to margines błędu elektroniki przy krytycznym wystrzale. 

## 2. Stanowiska Rozwojowo-Rozruchowe
**1. Platforma do Badań Przepływu Zimnego (Cold Flow Test Stand):**
Infrastruktura ze stacjami butli kalibracyjnej sprawdzająca profile opływowe ciekłego azotu podciśnieniowanego przed ostateczną budową sterylnego toru zapłonu komory w modelu lotowym na hamowniach. Sprawdzenie jak realny upust gazu z zaworów zbliża kwadratowy wymiar teoretycznego przelotu do parametru rzeczywistego w ułamkach sekundy.

**2. Odsłuch Telemetryczny na Hamowni (Telemetry DAQ):**
Scentralizowana skrzynia podglądu z uziomowymi serwerami zbierającymi sygnał ze wszystkich wejściowych protokołów analogowych. Odbiera wektory siły popychającej tensometrów pod platformą z siłą oporną od silnika i zrzuca prosto do silnika DataStore po formacie MQTT, budując chmurę historii wyników dla obydwu projektów (byle wektory w Orle 7 to na przykład kilkadziesiąt kilogramów na tensometrze w porównaniu do kilkuset kg z Aurora).

## 3. Elektronika "Avionics i Active Control" - Standard Wymiany Płytek
Podstawa komputerowa oparta w obydwu wektorach na solidnych sterownikach odpornych na G (przykładowo uC M4/M7 Cortex):
*   **Dual Deployment Module:** Układ na stację Orła jako i model docelowy odpowiada za opadanie bezkolizyjne. Po utracie ciągu rakieta z mniejszą siłą ciążenia dolatuje do punku wyhamowania "Apogee". Żyroskop wysterowuje zrzucenie "Drogue" dla zapobieżenia uderzenia, a układ po wykryciu wyliczonego progu ($h=X$, dopasowanego ze zmian obciążeń m_wet na m_dry z pliku konfiguracyjnego) i zminimalizowania G odpala czaszę główną Main Chute.
*   **The Brain (Podawanie Utleniacza):** Posiadająca twardy model wbudowany silnika z logiką ActiveControl regulacja odchylenia podawania N2O, dążącej w iteracji testowej /orzel 7 na optymalne wejście krzywej $n$ a dla /aurora do idealnego wyrównania TWR z ciągiem i redukcji błędnego dryfu O/F obciążającego bilans masy i zrzucania go z osi ramy wejściowej $M=const$.
