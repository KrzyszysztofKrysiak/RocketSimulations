# Orzeł 7: Platforma Walidacyjna Napędu Hybrydowego

## Skrót Projektu: /orzel

## 1. Cel Nadrzędny
Orzeł 7 nie jest rakietą docelową lotową, lecz w pełni funkcjonalną, naziemną (lub niskiego pułapu) platformą testową (Testbed). Wykorzystujemy w nim odzyskaną ze spuścizny koła inżynieryjnego komorę spalania (zazwyczaj aluminium/stal) z grafenową/stalową dyszą. 
Cel to zbadanie i ustabilizowanie krzywej balistycznej nowej mieszanki Parafiny i N2O poprzez odnalezienie odpowiedniego współczynnika $n$ i walidację układów aktywnego sterowania.

## 2. Podstawa Teoretyczna prac
W silnikach hybrydowych tempo cofania się powierzchni paliwa (Regression Rate) wynosi:
$\dot{r} = a \cdot G_{ox}^n$

Poszukujemy "Świętego Graala" inżynierii hybrydowej: zachowania $n \approx 0.5$ ("Neutral Regression Shift"). Wszelkie odchylenia powodują krzywe spadające lub rosnące (regresywne/progresywne), pociągając za sobą O/F shift.
Zadaniem badawczym jest sprawdzanie jak dodawanie różnych domieszek (takich jak węgiel aktywny, grafit czy proszki aluminiowe) wpływa na zjawisko Entrainment Rate w parafinie (oderwania kropelek warstwy stopionej). 

## 3. Parametry Odzyskanej Geometrii (Zmienne Zależne)
- Wymiary rdzenia paliwa do kalibracji
- Zoptymalizowana w starszych projektach dysza, która służy nam za wymierny punkt odniesienia do analiz gazodynamicznych ($Cf$, Isp).

## 4. Główne Testy na Platformie Orzeł 7
1. **Cold Flow Test:** W pierwszej konfiguracji dysza i komora podłączane są do stanowiska Telemetry DAQ – wtrysk wody lub gazów inertnych pod ciśnieniem, kalibracja wag oraz przetworników ciśnień w zamkniętym środowisku bez zapłonu (Badanie $kv$ wtryskiwacza).
2. **Standard O/F shift track:** Wykonanie pełnego "Hot Fire" (Zapłonu), zmierzenie spadku ciągu i obliczenie profilu rzeczywistego współczynnika "a" i "n" za pomocą utraty masy po pracy i historii krzywej na tensometrach (Baza kalibracyjna).
3. **Active Control Integration:** Uzbrojenie silnika na hamowni w zintegrowany sterownik programowalny uwalniania N2O (zob. `avionics_logic`).
