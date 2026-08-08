# Podsumowanie Fazy 5: Frontend (Engine Designer)

Moduł graficznego interfejsu **Engine Designer** został powołany do życia. Mamy teraz w pełni reaktywne narzędzie inżynierskie, w którym wszystkie wyliczenia realizowane na backendzie są odzwierciedlane w ułamku sekundy w oknie przeglądarki.

## 1. Architektura Połączeń

*   **API Client (Axios):** W `api/client.js` utworzyłem instancję klienta wycelowanego w nasz serwer FastAPI (`localhost:8000`). Moduł ten pozwala na wstrzykiwanie requestów symulacyjnych oraz w locie pobiera z `propellant_db.py` listę autoryzowanych paliw.
*   **Zarządzanie Stanem (Zustand):** Ze względu na mnogość parametrów, logikę wydzieliłem do `store/engineStore.js`. Dzięki temu nasza przeglądarka "pamięta" ustawioną średnicę gardzieli czy objętość zbiornika niezależnie od przełączania zakładek w lewym menu. Posiada on również metodę `runSimulation`, która jest całkowicie asynchroniczna.

## 2. Główny Moduł — Engine Designer

Plik `EngineDesigner.jsx` nie jest już pustą skorupą!
*   Zbudowałem w nim panele dla: **Geometrii Dyszy**, **Geometrii Ziarna** oraz **Systemu Ciśnieniowego**. Każda wartość wpisana przez użytkownika ląduje z ułamkiem sekundy w naszym centralnym storze.
*   Zaimplementowałem listę wyboru (Select Dropdown) wpiętą bezpośrednio do FastAPI (które zwraca z backendu opcje: "SP-1a", "HTPB", "ABS" itd.).

## 3. Wykresy (Recharts) i KPI

Panel główny (prawa i górna sekcja ekranu) dzieli się na warstwę wskaźników cyfrowych oraz graficzną wizualizację danych zebranych podczas symulacji (`SimulationReport`):
*   **Kluczowe Wskaźniki Wizerunkowe (KPI):** Czas spalania (`t_burn`), Średni Ciąg (`F_mean`), Impuls Właściwy (`Isp`) czy klasyfikacja silnika (np. kategoria *1/8A* - *M+*) pojawiają się natychmiast na pasku z wykorzystaniem customowych fontów (JetBrains Mono).
*   **Interaktywne Wykresy:** Biblioteka `Recharts` wyrysowuje dynamicznie dwie osie dla *Profilu Ciągu* i *Ciśnienia* na jednym wykresie, a następnie na osobnym panelu wykreśla zjawisko zmian *Stosunku O/F* wraz ze *Specyficznym Impulsem* w czasie. Dzięki komponentowi `Tooltip`, po najechaniu myszką inżynier widzi surowe dane w dowolnej ms symulacji.

> [!TIP]
> Aplikacja jest gotowa do startu. Możesz to zweryfikować odpalając:
> - w jednym terminalu serwer API: `python -m uvicorn api.main:app --reload --port 8000`
> - w drugim terminalu aplikację: `npm run dev` (z folderu `/frontend`).

## Kolejne kroki
Główny silnik aplikacji działa i wizualizuje profil pracy silnika rakietowego! Zgodnie ze specyfikacją Fazy 5, pozostało uzbrojenie reszty modułów: `Flight Simulator` (integracja 1DOF), `Rocket Builder` (wizualizacja stateczności i CP/CG) i `CAD Exporter`.
Oto co możemy wybrać jako kolejne uderzenie!
