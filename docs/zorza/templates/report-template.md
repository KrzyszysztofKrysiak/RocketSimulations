# Raport inżynierski — szablon

Wzorzec: dossiery RocketSimulations, z dwiema poprawkami systemowymi z audytu
2026-08-08: (1) sekcja „Założenia i ograniczenia" jest OBOWIĄZKOWA — każda
liczba ma pochodzenie (plik modułu / log próby / publikacja z URL); etykiety
typu „VERIFIED/confirmed" bez źródła są zakazane; (2) **flooding-check
obowiązkowy** przy każdej zmianie mdot/geometrii portu: Gox w całym przebiegu
poniżej granicy zalewania z cytowanym źródłem — raport bez tego nie przechodzi
recenzji.

## 1. Cel i zakres
## 2. Konfiguracja (rewizja `params/`, commit, pakiet release)
## 3. Wyniki (każda tabela z jednostkami; wykresy z podpisanymi osiami)
## 4. Założenia i ograniczenia (OBOWIĄZKOWE)
| Założenie | Wpływ | Źródło / status w `verify/assumptions.yaml` |
|---|---|---|
## 5. Flooding-check (OBOWIĄZKOWY dla napędu)
Gox(t) max = … kg/(m²·s) vs granica … (źródło: …) → OK / PRZEKROCZONE
## 6. Porównanie z modelem/poprzednią próbą
## 7. Wnioski i kalibracje (co wraca do `params/`, commit)
