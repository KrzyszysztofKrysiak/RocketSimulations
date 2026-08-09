# Raport wrażliwości portu początkowego (Faza 2, D-001)

Cel: punkt projektowy O/F 4,0–4,5 (decyzja D-001). Ziarno OD 55 mm
stałe; powiększenie portu podnosi O/F kosztem webu. Wszystkie Gox₀
muszą pozostać pod granicą zalewania 650 kg/(m²·s) (Peregrine).

| port [mm] | web [mm] | Gox₀ | prawo | tank [kg] | O/F start | O/F śr. | t [s] | I [N·s] | F₀ [N] | D-004 |
|---|---|---|---|---|---|---|---|---|---|---|
| 27 | 14.0 | 489 | Stanford/Karabeyoglu | 2.4 | 4.18 | 3.99 | 6.65 | 3801 | 635 | ALARM 0.37 kg |
| 27 | 14.0 | 489 | Stanford/Karabeyoglu | 1.54 | 4.17 | 4.03 | 4.15 | 2430 | 635 | OK |
| 27 | 14.0 | 489 | Grosse | 2.4 | 3.52 | 3.55 | 5.85 | 3344 | 624 | ALARM 0.54 kg |
| 27 | 14.0 | 489 | Grosse | 1.54 | 3.52 | 3.53 | 4.1 | 2367 | 623 | OK |
| 30 | 12.5 | 396 | Stanford/Karabeyoglu | 2.4 | 4.18 | 4.0 | 6.15 | 3547 | 635 | ALARM 0.48 kg |
| 30 | 12.5 | 396 | Stanford/Karabeyoglu | 1.54 | 4.17 | 4.03 | 4.15 | 2430 | 635 | OK |
| 30 | 12.5 | 396 | Grosse | 2.4 | 3.56 | 3.57 | 5.4 | 3113 | 625 | ALARM 0.65 kg |
| 30 | 12.5 | 396 | Grosse | 1.54 | 3.56 | 3.55 | 4.1 | 2369 | 624 | OK |
| 32 | 11.5 | 348 | Stanford/Karabeyoglu | 2.4 | 4.18 | 4.02 | 5.75 | 3340 | 635 | ALARM 0.57 kg |
| 32 | 11.5 | 348 | Stanford/Karabeyoglu | 1.54 | 4.17 | 4.03 | 4.15 | 2430 | 635 | OK |
| 32 | 11.5 | 348 | Grosse | 2.4 | 3.58 | 3.59 | 5.1 | 2956 | 625 | ALARM 0.72 kg |
| 32 | 11.5 | 348 | Grosse | 1.54 | 3.58 | 3.57 | 4.1 | 2370 | 624 | OK |

## Odczyt (wnioski z przebiegów — WERDYKT dla D-001)

1. **O/F jest praktycznie NIEWRAŻLIWE na średnicę portu.** To nie błąd:
   dla prawa r = a·G^n strumień paliwa mdot_f ∝ r^(1−2n); przy n = 0,50
   (Stanford) wykładnik = 0 — port znika z równania. Przy n = 0,555
   (Grosse) zależność jest śladowa (3,52 → 3,58 na 27→32 mm).
2. **Powiększenie portu tylko szkodzi:** ścienia web (14 → 11,5 mm),
   skraca palenie i POWIĘKSZA resztkę N2O przy nominalnym tankowaniu
   (alarm D-004 rośnie z 0,37 do 0,57–0,72 kg).
3. **Port zostaje 27 mm** (Gox₀ = 489 = 75% granicy zalewania 650).
   Hipoteza z D-001 („port 30–32 mm podniesie O/F do 4–4,5") jest
   OBALONA przez pełny model — dźwignią O/F jest DŁUGOŚĆ ziarna
   (mdot_f ∝ L) albo strumień utleniacza, nie port.
4. O/F startowe przy prawie Stanforda wynosi ~4,18 — obecna geometria
   JUŻ siedzi w celu 4,0–4,5; przy prawie Grosse ~3,5 (pasmo A-REG
   rozstrzygnie próba statyczna).

*Generowane: `python -m zorza_sim port-sensitivity params/zorza-mk1.yaml`*