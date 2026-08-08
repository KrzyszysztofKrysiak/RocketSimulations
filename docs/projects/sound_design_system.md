# ZORZA Mission Control: Opracowanie Architektury Rozproszonego Audium (Sound Design)

## 1. SUCCESS / NOMINAL STATE
*Sygnały czyste, upewniające, nieabsorbujące percepcji operacyjnej.*

*   **Telemetry Lock / Data Sync**
    *   **Purpose:** Potwierdzenie spięcia systemu ze sprzętem na hamowni lub poprawne załadowanie pliku konfiguracji.
    *   **Waveform:** Czysta fala sinusoidalna (Sine) z bardzo delikatnym nasyceniem harmonicznym (Triangle).
    *   **Pitch Range:** Wysoki rejestr (C6, 1046 Hz).
    *   **Duration:** 150 ms.
    *   **Behavior:** Pojedynczy "ping" z krótkim atakiem i płynnym, szybkim wygaszeniem (Fast Decay).

## 2. WARNING (NON-CRITICAL)
*Subtelny dysonans przykuwający uwagę podprogowo, bez wywoływania szoku.*

*   **O/F Ratio Drift / Pressure Margins (Drift proporcji gazów)**
    *   **Purpose:** Wskazówka o dryfie ciśnieniowym zaworu (Active Control), wchodzącym w górne rejony limitu, ale nienaruszającym kadłuba.
    *   **Waveform:** Piła (Sawtooth) przepuszczona przez agresywny Low-Pass Filter.
    *   **Pitch Range:** Średni dół (G3 + G#3 - lekki dysonans obok siebie, ok. 196 Hz / 207 Hz).
    *   **Duration:** 400 ms.
    *   **Behavior:** Podwójny impuls (Pulsing, dwa uderzenia oddzielone 50ms ciszy).

## 3. CRITICAL ALERT
*Zmusza mózg inżyniera do przerwania pracy wzrokowej natychmiastowo.*

*   **Overpressure CATO / GPS Signal Lost**
    *   **Purpose:** Zbliżające się rozerwanie komory (Choked Flow nie wytrzymuje), awaria spadochronu.
    *   **Waveform:** Ostra fala prostokątna (Square) zmiksowana z szybkim LFO (efekt trąbki/szumu cyfrowego).
    *   **Pitch Range:** Bardzo dysonansowy akord trytonowy niziutkich częstotliwości (F2 - B2).
    *   **Duration:** 250 ms.
    *   **Behavior:** Nieustannie zapętlający się uderzeniowo (Repeating 4 Hz) dopóki status "IGNITION ABORT" nie zostanie wprowadzony ręcznie.

## 4. USER ACTIONS (UI)
*Fizyka szkiełkowa i odczucie przesuwania masywnych modułów cyfrowo.*

*   **Add Component / Configure Node**
    *   **Purpose:** Zatwierdzenie modyfikacji parametru (np. Dry Mass).
    *   **Waveform:** Króciutka sinusoida o wysokiej częstotliwości (Sine).
    *   **Pitch Range:** G5 (783 Hz).
    *   **Duration:** 50 ms.
    *   **Behavior:** Pojedyncze, "suche", precyzyjne kliknięcie perkusyjne bez dłuższego wybrzmienia.
*   **Remove Component / Clear Input**
    *   **Purpose:** Skasowanie wartości, obniżenie cyfry.
    *   **Waveform:** Zgaszony szum biały (White Noise plucks).
    *   **Pitch Range:** Niskie tony ścinane przez filtr (Cutoff sweep down).
    *   **Duration:** 80 ms.
    *   **Behavior:** Zjeżdżający w doł ton – odczucie dezaktywacji ujemnej.

## 5. ENGINE / PHYSICS EVENTS
*Fizyka przekalkulowana w oscylatory syntezatora. Wyróżnia fazy lotu.*

*   **Ignition Sequence (Inicjalizacja Zapalnika)**
    *   **Purpose:** Rozpoczęcie podawania N₂O i wzrost energii.
    *   **Waveform:** Szum narastający z dolnego pasma + Sawtooth Sweep Up.
    *   **Pitch Range:** Rosnąca po oktawach od C2 do C5 w czasie trwania (Pitch envelopment).
    *   **Duration:** 700 ms.
    *   **Behavior:** Narastający w głośności i częstotliwości, ucinający się perfekcyjnie w momencie generacji 1 Newtona ciągu.
*   **Parachute Deployment (Apogee Drogue & 400m Main)**
    *   **Purpose:** Detekcja odzysku mechanicznego i rozdzielenie rakiety.
    *   **Waveform:** Uderzenie kwadratowe wymieszane z szumem zniekształceń fali (Noise Burst + Square).
    *   **Pitch Range:** Niemelodyjne "uderzenie" uderzające w 500-1000 Hz.
    *   **Duration:** 120 ms.
    *   **Behavior:** Ostry "snap" o twardym brzmieniu przerwanej liny stalowej (krotki atak, zero wybrzmienia).
*   **Burnout (Depletion)**
    *   **Purpose:** Silnik zrzucił masę zaplanowaną, wchodzi w lot ślizgowy, faza Coast.
    *   **Waveform:** Pusta fala trójkątna i sinus (Triangle + Sine).
    *   **Pitch Range:** Sub-bass gwałtownie spadający w przepaść (C3 malejące do poniżej słyszalności).
    *   **Duration:** 400 ms.
    *   **Behavior:** Uczucie ssania lub dławienia komory na pustym zbiorniku (Fading, hollow ressonance).

## 6. SIMULATION EVENTS
*Globalne stany serwera i wirtualnego silnika w tle.*

*   **Simulation Start (Kalkulator)**
    *   **Purpose:** Rozpoczęcie renderowania trajektorii `run_aurora_flight`.
    *   **Waveform:** Błyszcząca sinusoida o wielu powielonych oktawach (Additive Sine).
    *   **Duration:** 200 ms.
    *   **Behavior:** Subtelny efekt powitalnego nagrzewania elektroniki analogowej, cichnący.
*   **Math Error / Logic Glitch**
    *   **Purpose:** Niewłaściwy format (NaN) z matematycznego integratora albo niedozwolony wektor (Apogee poniżej gleby).
    *   **Waveform:** Bitcrushed (przesterowana próbka niszcząca gładkość fali).
    *   **Behavior:** Ucinający uszy "cyfrowy robal", glitch asymetryczny w stereo obrazie (np. kanał L milczy, prawy trzeszczy 150 ms) – natychmiast dekoncentrujący ubytek ciągłości.

### System Wyciszania i Priorytetów (Audio Logistics)
1. **Critical Alerts un-duck all layers**: Alarm CATO (przepalenie komory) ma hard-limit na kompresji. Jeśli symulator gra cokolwiek, Critical Alert ma tzw. *Sidechain ducking* – wycisza wszystkie inne warstwy tła telemetrii o 80%, dając pełen przekaz do operatora.
2. **Channel Output Routing**: Eventy użytkownika (kliki) odtwarzane w kanale centralnym. Wypadnięcie rakiety powyżej 20km odtwarzane w szerokim polu stereo, potęgując iluzję oddalającego się horyzontu wektorowego. 
3. **Mute Control**: Przełącznik "STRICT MODE" wyłącza całe estetyczne tło i dźwięk UI (kliki na inputach), zostawiając odsłonięte tylko grupy "Warnings" i "Physics Events". Zapewnia to maksymalne skupienie inżynieryjne przy ostrych testach statycznych na poligonie.
