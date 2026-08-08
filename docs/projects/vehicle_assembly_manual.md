# ZORZA Vehicle Assembly — Instrukcja Operacyjna Węzła Projektowego

> [!IMPORTANT]
> Masz przed sobą oprogramowanie typu *Mission-Critical*. Interfejs zaprojektowano w celu minimalizacji obciążenia kognitywnego i błyskawicznej translacji wyboru na parametry lotu. Ufaj danym, reaguj na sygnały ostrzegawcze.

Węzeł `DESIGN` służy do wirtualnego zestrajania struktury nośnej i balistycznej pod wektor misji (np. Orzeł 7 lub Aurora 1). Każdy błąd w masie suchiej rezonuje w zakładce `SIMULATION` jako utrata parametrów granicznych.

---

## 1. STRUKTURA INTERFEJSU

Platforma robocza ściśle dzieli się na trzy izolowane panele. Zapamiętaj ten przepływ wzroku: **LEWO (Wybór) ➔ ŚRODEK (Integracja) ➔ PRAWO (Kalibracja).**

1.  **Component Library (Baza Modułów - Lewy Panel):** Magazyn zatwierdzonych systemów z podziałem na role na statku. Stąd pobierasz części.
2.  **Vehicle Assembly (CAD Canvas - Centrum):** Wirtualna hala montażowa. Tu układane są warstwy struktury statku wertykalnie na osi Y.
3.  **Properties Inspector (Wektor Kalibracji - Prawy Panel):** Tablica kontrolna ożywiająca się wyłącznie po wskazaniu elementu na środkowym CAD Canvas.

---

## 2. OPERACJE NA SYSTEMIE (Procedury)

### A. Wprowadzanie komponentu (Drag & Drop)
Polega na pamięci mięśniowej.
1.  Najedź myszą na pożądany element w bloku **Component Library** (np. `[+] Hybrid Motor`). Kursor zasygnalizuje fizyczną gotowość do chwytu (`grab`).
2.  Złap element (przytrzymaj LPM) i przeciągnij nad główny, jarzący się siatką ekran roboczy. Miejsce zrzutu podświetla tekst **DROP COMPONENT HERE**.
3.  Zwolnij przycisk. System automatycznie dotnie wymiary i wklei komponent wg zasady nakładania stosu na węzeł rakiety.
    > [!TIP]
    > Pamiętaj, aby zawsze osadzać moduł *Nosecone / Avionics* jako pierwszy, a  *Hybrid Engine* jako zamykający. Wyznacza to odruchową grawitację wizualną dla inżynierów aerodynamicznych.

### B. Kalibracja Elementu (Properties)
Aby dokonać inżynieryjnego dostrojenia wektora:
1.  Kliknij osadzony już na środku stacji element statku.
2.  Element wygeneruje ostre, niebieskie pulsowanie wokół krawędzi oparte o neonowy znacznik `← SELECT`. Gwarantuje to zerową dwuznaczność (Zero Ambiguity) wyboru.
3.  Zwróć wzrok na prawo (**Properties Inspector**), gdzie podświetlą się precyzyjne miary.
4.  Wpisz wartości bezpośrednio w twardo określone pola Monospace: **Mass (kg)** oraz **Length (m)**. Widok CAD w centrum zareaguje fizycznym przeskalowaniem w czasie rzeczywistym z opóźnieniem do 150 ms (Real-Time Feedback).

---

## 3. IDENTYFIKACJA SYGNAŁÓW I ZAGROŻEŃ

Interfejs zoptymalizowano tak, by eliminować szum wizualny. Kolor rzuca natychmiastowe komendy podprogowe.

*   **Wskaźnik Środka Ciężkości (CG Vector):**
    Na panelu z lewej strony rakiety znajduje się znacznik tarczy Secchiego, oznaczający matematyczny środek nacisku masy. Jeśli wymiary rakiety rosną lub zmieniają się masy, znacznik powinien być przez inżyniera optycznie kontrolowany względem dołu rakiety (gdzie osadza się środek pędu).
*   **Margines Krytyczności Rozpadu (Structural Warning Level):**
    Ulokowany na samym dole w prawym oknie właściwości (Properties). Bada stosunek wytrzymałości masy komponentu do reszty struktury. 
    > [!WARNING]
    > Nigdy nie dopuszczaj do wypełnienia tego suwaka pulsującym pomarańczowym kolorem ponad barierę 85%. Pasek zaprojektowano tak, by przykuwał wzrok mrugając, zanim w ogóle na niego spojrzysz na wprost.
*   **Alert Kasowania Modułu (Red Danger Button):**
    Guzik "REMOVE COMPONENT" celowo odseparowany i nałożony kolorem `accent-red`. Stanowi jedyny skokowy element rozładowania kompozycji w celu zabezpieczenia Cię przed przypadkowym skasowaniem sekcji.

---
> *Aplikuj procedury automatycznie by ratować czas i zrzucać Load Kognitywny po kilkugodzinnej sesji prac nad Aurorą. Po skończonym montażu statku użyj nawigacji by bezboleśnie wskoczyć do sekcji `SIMULATION`, gdzie zmienne masy wpłyną na balistykę przeliczoną według gęstości.*
