# ZORZA Engineering: UI Design System Specification

Niniejszy dokument architektoniczny (Design System) ustanawia jednorodne prawo kodowania interfejsów ZORZA dla obecnego oprogramowania i wszystkich przyszłych misji kosmicznych. Zapewnia on spójność tzw. **Cinematic Aerospace Standard**, zmuszając interfejs kosmiczny do maksymalnej funkcjonalności odrzucającej efekciarstwo.

---

## 1. COLOR TOKENS (Paleta Barw)
Interfejs musi funkcjonować wyłącznie w trybie **Dark Mode**, zapobiegającym naświetlaniu wzroku inżynierów w kokpitach kontroli.

| Token Name | Hex Value | Zastosowanie |
| :--- | :--- | :--- |
| `bg-deep-space` | `#05070A` | Globalne tło, pustka okna. Najciemniejszy punkt w ekranie. |
| `surface-primary` | `#0E1116` | Wypełnienie paneli operacyjnych, główne tło sekcji (Solid). |
| `surface-secondary` | `#141A22` | Zagnieżdżone elementy w panelach, tabele, kontenery suwaków. |
| `accent-blue` | `#00D4FF` | Główne akcje, telemetryczne wykresy nominalne, odznaczenia focusu. |
| `accent-orange`| `#FF6B00` | Stany OSTRZEGAWCZE, siła ciągu silnika (Thrust), granice piku termicznego. |
| `accent-green` | `#00FF9C` | Statusy OK (Nominal), parametry stabilne, przepływy mas. |
| `accent-red` | `#FF2A2A` | Awarie krytyczne, Manual Abort, uśpienie obwodów (Discharge). |
| `text-main` | `#E0E6ED` | Domyślny tekst dokumentu i czcionek body. |
| `text-muted` | `#8B949E` | Opisy pól, etykiety jednostek, elementy małoistotne. |

---

## 2. TYPOGRAPHY SCALE
*   **Wizytówka / Heading:** `Orbitron` (lub `Inter`) — Waga: `900 Black` i `700 Bold`. Wyłącznie do tytułów sekcji i wielkich przycisków ewakuacyjnych. Odstęp literowy (Tracking) minimum `1.5px`.
*   **Body (Tekst Ogólny):** `Inter` — Waga: `400 Regular`. Tylko dla tekstów płynnych (np. menu, nazwy materiałów w dropdown selectorze).
*   **Data (Cyfry Telemetryczne):** `JetBrains Mono` — Waga: `700 Bold`. Wszystkie odczyty z sensorów, zegar bazy i cyfry wykresów muszą być renderowane Monospace, tak by odczyty na żywo były stałej szerokości i nie powodowały migotania ramki (jitter).

### Skala Fontów (H)
*   **H1 (Tytuły Aplikacji):** `1.5rem` (`24px`) 
*   **H2 (Tytuły Paneli):** `0.85rem` (`13.6px`), Uppercase.
*   **Odczyty Ekranowe (Telemetry):** Opcjonalne do `1.8rem` (`28px`), kolorowanie dynamiczne zgodne z limitami operacyjnymi.

---

## 3. SPACING SYSTEM (Siatka 8-Point)
Zachowujemy bezwzględny ład w architekturze układu poprzez siatkę matematyczną wielokrotności 8px, optymalną dla nowoczesnego software'u CAD/CAM.

*   `4px / 8px` — Odstępy pomiędzy elementami w środku komponentu (np. Odstęp od etykiety do rzędu z cyfrą).
*   `16px` — Globalna Gutter-Margin (szpara) pomiędzy wierszami Gridu oraz margines wewnętrzny dla Panelu.
*   `24px` — Odległość między większymi sekcjami strukturalnymi (Moduł silnika a Moduł O/F w panelu bocznym).
*   **Border-Radius:** Ostry jak brzytwa. Zezwala się na maksymalnie `3px - 4px` ścięcia. Brak miękkich wyobleń – oprogramowanie jest obiektywem inżynierii, a nie zabawkową aplikacją.

---

## 4. COMPONENT LIBRARY

### A. Buttons (Przyciski)
*   **Primary Action (np. INITIATE IGNITION):**
    *   Tło transparentne. Obramowanie: `1px solid var(--accent-blue)`. Tekst na niebiesko.
    *   *Hover:* Wypełnienie tła kanałem alpha `rgba(0, 212, 255, 0.1)`, plus poświata Drop-Shadow dla wyodrębnienia klikalności.
*   **Danger Action (np. REMOVE COMPONENT):** To samo założenie z `accent-red`. Zmiana koloru musi informować o trwałej modyfikacji na statku.

### B. Panels (Moduły / Panele)
*   Posiadają wyraźną krawędź. Tło zawsze w topografii `surface-primary`.
*   Krawędź obrysu to zaledwie rozjaśniona na 10% do 15% poświata Electric Blue: `border: 1px solid rgba(0, 212, 255, 0.15)`.

### C. Zegary Progresu (Progress Bars)
*   Cieniutki ślad na wysokości `6px`. Tło paska ciemne, wypełnienie liniowe podążające gładkim przejściem (150ms transform) o barwach systemowych (np. pasek temperatury startuje z niebieskiego do pomarańczowego za punktem 68%).

### D. Inputs (Pola Wpisów CAD)
*   Twardo ucięte, surowe pola wpisywania bez krągłości.
*   Background uciekający w głęboką czerń `#000`. Kursor Monospace na niebiesko.
*   Brak widocznych "outlines" standardowych przeglądarek – nadpisujemy je obwódką na `accent-blue`.

---

## 5. STATES (Zasady Interakcji)
Reaktywność buduje iluzję złącz sprzętowych (Hardware-in-the-loop). Opóźnienia powinny opierać się na `150ms ease-in-out`.
*   **Hover:** Każdy zagnieżdżony podział powinien bardzo lekko rzucać podświetloną flarę pod spód (od 0.05 z alpha `rgba(255,255,255,0.05)`).
*   **Active (Klik):** Krótki "flash" zmiany obramowania, np. komponent rakiety staje się zmatowiony przyciągając Box Shadow jako obrys wybranej sekwencji. Kursor typu `grabbing` na obiektach D&D.
*   **Disabled:** Opacity 40%, usunięte reakcje Hover, kursor `not-allowed`.
*   **Error / Critical:** Obwódki paneli i sam tekst pulsują w kolorze z sekwencją na ok. 2 Hz. Komunikat wpisany pogrubioym Monospace. 

---

## 6. DATA VISUALIZATION RULES
*   Krzywe wykresów lotu lub temperatury to surowe polilinie SVG (bez "wygładzająco-okłamujących" algorytmów bezier interpolation). Pokazujemy twarde cyfry jak wypada węzeł z JSON-a.
*   Grubość linii telemetrii (Thrust/Alt): `2px` dla paneli bocznych; W kinowym Odtwarzaczu Trajektorii (Trajectory Tab): Mocne `6px` do nakreślania "path-line" w czasie rzeczywistym.
*   Środek Ciężkości rakiety i punkty oporu wyrażone minimalistycznymi ikonografikami technicznymi (czarno-narożne kółka geometryczne Secchiego do opisu punktu zero).

---

## 7. LAYOUT PRINCIPLES
1.  **Lewo-prawo priorytet czytania:** Nawigacja po lewej (menu). Status operacyjny na samym środku, powiększony jako serce symulatora (Wizualny render statku, CAD Canvas). Parametry zrzutowe po prawej (Properties).
2.  **Dense Information (Gęstość pakująca):** Zero zbędnego "powietrza" miedzy polami, minimalizujemy wymóg scrollowania wewnątrz panelu (co zabija czas operacji myszką w razie awarii). Używaj "collapsible paneli" tylko, gdy głębokość zapadnięcia się struktury (np Avionics node) przekracza logiczne sekwencje ekranu.
3.  **No Skeuomorphism:** Unikaj odzwierciedlania śrub i fizycznych obramowań rodem z aplikacji sprzed kilkunastu lat. Używamy wektorowości płaskiej jako hybrydy Glass i Metalu w odczuciu kodu (Cienkie 1 px świecenia).
