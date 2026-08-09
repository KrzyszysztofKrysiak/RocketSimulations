# ENG-A — kampania prób układu napędowego: zasady

1. **Numeracja:** logi `001.md`, `002.md`… wg szablonu `template.md`; log powstaje
   ZAWSZE, także dla prób nieudanych i przerwanych.
2. **Kolejność kampanii (ścieżka krytyczna planu):** aktuacja zaworu pod
   ciśnieniem (dowód `valve-actuation-XXX.md` — wymagany przez asercję 5.2) →
   zimny przepływ wodą (kalibracja Cd) → zimny przepływ N2O → próba statyczna.
3. **Każda próba ma przewidywanie PRZED:** symulacja z zamrożonym commitem
   wygenerowana przed wyjazdem; porównanie model–pomiar jest częścią logu.
4. **Pomiar gardzieli przed/po każdej próbie gorącej** (dysza zamrożona —
   erozja zmienia punkt pracy; A-EROZJA).
5. **Bezpieczeństwo N2O:** czystość tlenowa armatury, zero smarów
   węglowodorowych, powolne otwieranie zaworów (sprężanie adiabatyczne),
   strefa bezpieczeństwa, zdalne sterowanie napełnianiem/zrzutem, limit
   temperatury zbiornika 30 °C (D-003), procedura z analizy §5 (checklista
   napełniania) jako dokument operacyjny w docs/Operations/.
6. **Kalibracje wracają do `params/`** osobnym commitem z odwołaniem do logu.
